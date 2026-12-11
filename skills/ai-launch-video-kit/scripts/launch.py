"""AI Launch Video Kit. Run a command in a separate project directory for each film."""
import argparse
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode, urlsplit
from urllib.request import Request, urlopen

from PIL import Image, ImageDraw

BOARD = Path("storyboard.json")
CATALOG = Path("discovery.json")
CUTS = Path("frames.json")
LIMIT = 80 * 1024 * 1024
UA = "AILaunchVideoKit/1.0 (archive-film-editing-kit)"


def save(path, value):
    path = Path(path)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf8", dir=path.parent, delete=False) as tmp:
        json.dump(value, tmp, indent=2, ensure_ascii=False)
        tmp.write("\n")
    os.replace(tmp.name, path)


def read(path):
    return json.loads(Path(path).read_text(encoding="utf8"))


def key(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def fetch(url, ceiling=4 * 1024 * 1024):
    for attempt in range(3):
        try:
            with urlopen(Request(url, headers={"User-Agent": UA}), timeout=60) as response:
                data = response.read(ceiling + 1)
                if len(data) > ceiling:
                    raise ValueError("Response exceeds configured size cap")
                return data
        except HTTPError as exc:
            if attempt == 2 or exc.code not in (429, 500, 502, 503, 504):
                raise
            delay = exc.headers.get("Retry-After", "")
            if delay.isdigit() and int(delay) > 60:
                raise ValueError("Archive requests a longer pause. Try again later.") from exc
            time.sleep(int(delay) if delay.isdigit() else 2 ** (attempt + 1))
        except (TimeoutError, URLError):
            if attempt == 2:
                raise
            time.sleep(2 ** (attempt + 1))


def ffmpeg(*args):
    binary = shutil.which("ffmpeg")
    if not binary:
        import imageio_ffmpeg
        binary = imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run([binary, "-hide_banner", "-loglevel", "error", "-nostdin", "-y", *map(str, args)], check=True)


def storyboard(args):
    lines = [line.strip() for line in Path(args.script).read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    if not lines or BOARD.exists():
        raise ValueError("Use a nonempty script in a new project directory.")
    beats = []
    for n, line in enumerate(lines, 1):
        words = re.findall(r"[^\W_]+", line)
        query = " ".join(w for w in words if len(w) > 3) or line
        beats.append(dict(beat=n, line=line, query=query, seconds=max(3, round(len(words) / 2.6))))
    save(BOARD, beats)
    print("Wrote storyboard.json. Refine each query to concrete filmable subjects before discovery.")


def discover(args):
    board = read(BOARD)
    results = {}
    cached = {}
    for beat in board:
        terms = re.findall(r"[^\W_]+", beat["query"])
        if not terms:
            raise ValueError("A beat needs at least one search term.")
        words = " AND ".join(quote_term(w) for w in terms)
        q = f'mediatype:movies AND ({words})'
        if args.collection:
            q += " AND collection:" + quote_term(args.collection)
        query = urlencode({"q": q, "output": "json", "fl[]": "identifier,title,date,creator,licenseurl", "rows": args.rows, "sort[]": "downloads desc"})
        url = "https://archive.org/advancedsearch.php?" + query
        if url not in cached:
            cached[url] = json.loads(fetch(url))["response"]["docs"]
        items = cached[url]
        results[str(beat["beat"])] = {"query": beat["query"], "search": url, "items": items}
        print(beat["beat"], beat["query"], [(i["identifier"], i.get("title")) for i in items])
    save(CATALOG, {"storyboard": key(board), "beats": results})


def quote_term(word):
    return '"' + re.sub(r'[^\w -]', '', word) + '"'


def rights(url):
    if not isinstance(url, str):
        return None
    u = urlsplit(url)
    if u.scheme not in ("http", "https") or u.hostname not in ("creativecommons.org", "www.creativecommons.org"):
        return None
    path = u.path.rstrip("/")
    if path in ("/publicdomain/zero/1.0", "/publicdomain/mark/1.0", "/licenses/publicdomain"):
        return "Public-domain designation"
    if re.fullmatch(r"/licenses/by/(1\.0|2\.0|2\.5|3\.0|4\.0)", path):
        return "Attribution required"
    return None


def source(identifier):
    if not re.fullmatch(r"[\w.-]+", identifier) or identifier in (".", ".."):
        raise ValueError("Invalid item identifier")
    meta = json.loads(fetch("https://archive.org/metadata/" + quote(identifier)))
    fields = meta["metadata"]
    lic = fields.get("licenseurl")
    if not rights(lic):
        raise ValueError(f"Unresolved or unsupported rights for {identifier}: {lic!r}")
    files = [f for f in meta["files"] if f["name"].lower().endswith(".mp4") and re.fullmatch(r"[a-f0-9]{40}", f.get("sha1", "")) and
             0 < int(f.get("size") or 0) <= LIMIT and float(f.get("length") or 0) > 0 and not f.get("private")]
    if not files:
        raise ValueError("No public, timed MP4 within the 80 MiB download limit. Choose a different item.")
    f = min(files, key=lambda x: (x["name"] != identifier + ".mp4", int(x["size"])))
    url = "https://archive.org/download/" + quote(identifier) + "/" + quote(f["name"])
    path = Path("media") / (f["sha1"] + ".mp4")
    path.parent.mkdir(exist_ok=True)
    if not path.exists() or hashlib.sha1(path.read_bytes()).hexdigest() != f["sha1"]:
        data = fetch(url, LIMIT)
        if hashlib.sha1(data).hexdigest() != f["sha1"]:
            raise ValueError("Derivative checksum differs from archive metadata")
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
            tmp.write(data)
        os.replace(tmp.name, path)
    return dict(id=identifier, title=fields["title"], creator=fields.get("creator", "Unlisted"),
                date=fields.get("date", ""), description=fields.get("description",""), rights=fields.get("rights",""),
                license=lic, designation=rights(lic), item="https://archive.org/details/" + quote(identifier),
                derivative=url, sha1=f["sha1"], file=path.as_posix(), length=float(f["length"]),
                checked=datetime.now(timezone.utc).isoformat())


def frames(args):
    board, catalog = read(BOARD), read(CATALOG)
    if catalog["storyboard"] != key(board):
        raise ValueError("Storyboard changed. Repeat discovery.")
    plan = read(args.plan)
    sources, rows = {}, []
    for beat in board:
        n = str(beat["beat"])
        valid = {i["identifier"] for i in catalog["beats"][n]["items"]}
        choices = plan[n]
        if not choices or not 0 < beat["seconds"] <= 120:
            raise ValueError("Each beat needs candidate shots and a duration within 120 seconds")
        for j, choice in enumerate(choices, 1):
            ident = choice["item"]
            if ident not in valid:
                raise ValueError("Select an item returned by discovery for this beat.")
            if ident not in sources:
                sources[ident] = source(ident)
            src = sources[ident]
            at, sec = float(choice["start"]), beat["seconds"]
            focus = float(choice.get("focus", 0.5))
            sec = max(1, round(sec * 24)) / 24
            if not (0 <= at <= src["length"] - sec and 0 <= focus <= 1):
                raise ValueError("Clip exceeds source bounds or horizontal focus is outside 0–1")
            label = f"B{n}-{j}"
            frame_key = key([src["sha1"], at])[:12]
            path = Path("frames") / f"{label}-{frame_key}.jpg"
            path.parent.mkdir(exist_ok=True)
            ffmpeg("-ss", at, "-i", src["file"], "-frames:v", 1, "-vf", "scale=640:trunc(640/dar/2)*2,setsar=1", path)
            rows.append(dict(label=label, beat=beat["beat"], line=beat["line"], item=ident,
                             start=at, seconds=sec, focus=focus, image=path.as_posix()))
    manifest = dict(storyboard=key(board), sources=sources, frames=rows)
    save(CUTS, manifest)
    review(manifest)
    print("Open review.html, inspect the rights and moving excerpts, then save decisions.json.")


def review(manifest):
    esc = lambda x: html.escape(str(x), quote=True)
    rows = manifest["frames"]
    groups = list(dict.fromkeys(r["beat"] for r in rows))
    margin, tile = 14, 245
    columns = max(sum(r["beat"] == n for r in rows) for n in groups)
    sheet = Image.new("RGB", (columns * tile + 2*margin, len(groups)*205 + margin), "#0d181c")
    pen = ImageDraw.Draw(sheet)
    sections = []
    for y,n in enumerate(groups):
        cards = []
        shots = [r for r in rows if r["beat"] == n]
        pen.text((margin, y*205+8), shots[0]["line"], fill="#d7e1e0")
        for x,r in enumerate(shots):
            with Image.open(r["image"]) as frame:
                frame.thumbnail((tile-8,145))
                sheet.paste(frame,(margin+x*tile,y*205+30))
            pen.text((margin+x*tile,y*205+178), f'{r["label"]}   {r["start"]:.1f}s',fill="#d7e1e0")
            s=manifest["sources"][r["item"]]
            cards.append(f'<label><video controls preload="none" poster="{esc(r["image"])}" src="{esc(s["file"])}#t={r["start"]},{r["start"]+r["seconds"]}"></video><input required type="radio" name="b{n}" value="{r["label"]}"> {r["label"]} · {r["start"]}s · {esc(s["title"])}</label>')
        sections.append(f'<fieldset><legend>{n}. {esc(shots[0]["line"])}</legend>{"".join(cards)}</fieldset>')
    sheet.save("contact-sheet.jpg",quality=91)
    credits = []
    for s in manifest["sources"].values():
        credits.append(f'<li><a href="{esc(s["item"])}">{esc(s["title"])}</a> · {esc(s["creator"])} · {esc(s["date"])} · <a href="{esc(s["license"])}">{esc(s["designation"])}</a>. Item rights notes: {esc(s["rights"] or "None supplied")}</li>')
    template = Path(__file__).with_name("review.html").read_text(encoding="utf8")
    Path("review.html").write_text(template.replace("{{KEY}}",key(manifest)).replace("{{SOURCES}}","".join(credits)).replace("{{SHOTS}}","".join(sections)),encoding="utf8")


def render(args):
    m, d = read(CUTS), read(args.decisions)
    if key(m) != d.get("manifest") or m["storyboard"] != key(read(BOARD)):
        raise ValueError("Stale frame selections. Open the current review sheet.")
    if d.get("rightsReviewed") is not True or not d.get("reviewer","").strip():
        raise ValueError("A named reviewer and recorded rights review are required.")
    lookup = {r["label"]: r for r in m["frames"]}
    picks = [lookup[label] for label in d["picks"]]
    if [r["beat"] for r in picks] != [b["beat"] for b in read(BOARD)]:
        raise ValueError("Select exactly one shot for each beat in storyboard order.")
    for s in (m["sources"][r["item"]] for r in picks):
        if not rights(s["license"]) or hashlib.sha1(Path(s["file"]).read_bytes()).hexdigest() != s["sha1"]:
            raise ValueError("Source or rights changed. Regenerate the frame sheet.")
    out = Path(args.output)
    out.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        stage = Path(tmp)
        for name,w,h in (("landscape",1280,720),("vertical",720,1280)):
            segments=[]
            for i,r in enumerate(picks):
                src=m["sources"][r["item"]]
                dest=stage/f"{i}.mp4"
                vf=f"setpts=PTS-STARTPTS,scale=iw*sar:ih,setsar=1,scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}:(iw-ow)*{r['focus']}:(ih-oh)/2,setsar=1,fps=24"
                ffmpeg("-ss",r["start"],"-i",src["file"],"-t",r["seconds"],"-map","0:v:0","-an","-vf",vf,"-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",dest)
                segments.append("file '"+dest.name+"'")
                print(f"{name} | {r['label']} | {r['start']}s + {r['seconds']}s | {src['id']}",flush=True)
            listing=stage/"clips.txt"
            listing.write_text("\n".join(segments),encoding="utf8")
            ffmpeg("-f","concat","-safe","1","-i",listing,"-c","copy","-movflags","+faststart",stage/f"{name}.mp4")
        elapsed=0
        vtt=["WEBVTT",""]
        for r in picks:
            vtt += [f"{stamp(elapsed)} --> {stamp(elapsed+r['seconds'])}",r["line"],""]
            elapsed+=r["seconds"]
        (stage/"script.vtt").write_text("\n".join(vtt),encoding="utf8")
        used = list(dict.fromkeys(r["item"] for r in picks))
        save(stage/"edit.json",dict(selections=d,shots=picks,sources=[m["sources"][i] for i in used],duration=elapsed))
        credit=["Archival footage supplied by Internet Archive.", "Original excerpts trimmed, reframed and sequenced for this film.", ""]
        for i in used:
            s=m["sources"][i]
            credit += [f'{s["title"]} · {s["creator"]} · {s["date"]}',s["item"],s["license"],""]
        (stage/"credits.txt").write_text("\n".join(credit),encoding="utf8")
        for name in ("landscape.mp4","vertical.mp4","script.vtt","credits.txt","edit.json"):
            os.replace(stage/name,out/name)


def stamp(t):
    ms=round(t*1000)
    return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02}.{ms%1000:03}"


def main():
    p=argparse.ArgumentParser(description=__doc__)
    cmds=p.add_subparsers(dest="command",required=True)
    cmds.add_parser("board").add_argument("script")
    search=cmds.add_parser("discover")
    search.add_argument("--collection",default="prelinger")
    search.add_argument("--rows",type=int,choices=range(1,51),default=12,metavar="1..50")
    cmds.add_parser("frames").add_argument("plan")
    cut=cmds.add_parser("render")
    cut.add_argument("decisions")
    cut.add_argument("--output",default="exports")
    args=p.parse_args()
    {"board":storyboard,"discover":discover,"frames":frames,"render":render}[args.command](args)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        sys.exit(f"AI Launch Video Kit: {exc}")

