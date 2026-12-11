"""Assemble website assets from completed skill runs. See README for usage."""
import argparse
import json
import shutil
import subprocess
from pathlib import Path

import imageio_ffmpeg

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "public" / "film"
OUT.mkdir(parents=True, exist_ok=True)


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def still(movie, seconds, dest):
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-hide_banner","-loglevel","error","-ss",str(seconds),
                    "-i",str(movie),"-frames:v","1","-q:v","2","-y",str(dest)], check=True)


def film(run, slug, title, note):
    dest = OUT / slug
    dest.mkdir(exist_ok=True)
    edit = read(run / "exports/edit.json")
    for name in ("landscape", "vertical"):
        movie = dest / (name + ".mp4")
        shutil.copyfile(run / "exports" / movie.name, movie)
        still(movie, min(edit["duration"]-0.2, 1.1), dest / (name + ".jpg"))
    for name in ("edit.json","script.vtt","credits.txt"):
        shutil.copyfile(run / "exports" / name,dest / name)
    return dict(slug=slug,title=title,note=note,duration=edit["duration"],lines=[s["line"] for s in edit["shots"]])


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("board_run",type=Path)
    cli.add_argument("trial_run",type=Path)
    args=cli.parse_args()
    first,second=args.board_run,args.trial_run
    m=read(first/"frames.json")
    shots=OUT/"frames"
    shots.mkdir(exist_ok=True)
    descriptions=["The ridge of Mount Tamalpais seen across water.","The mountain in shadow.","A lookout crowded with visitors.","The octagonal lookout above the hillside.","Lettering on the front of the gravity car.","Passengers riding the open car.","The view downhill behind the passengers.","The car rounds a hillside bend.","Passengers gather at the station."]
    rows={}
    for r,desc in zip(m["frames"],descriptions,strict=True):
        dest=shots/(r["label"]+".jpg")
        shutil.copyfile(first/r["image"],dest)
        rows.setdefault(r["beat"],[]).append(dict(label=r["label"],beat=r["beat"],line=r["line"],start=r["start"],image="/film/frames/"+dest.name,description=desc))
    films=[]
    if (first/"exports/edit.json").exists():
        note = "Automated test edit · Three shots selected from the 1917 mountain railway reel."
        films.append(film(first,"gravity-line","Gravity Line",note))
    films.append(film(second,"the-bend","The Bend","A seven-second timing and portrait-framing study, rendered from an automated test selection."))
    shutil.copyfile(second/"exports/credits.txt",OUT/"credits.txt")
    shutil.copyfile(first/"contact-sheet.jpg",OUT/"contact-sheet.jpg")
    shutil.copyfile(second/"export-qc.jpg",OUT/"export-qc.jpg")
    (ROOT/"app/edition.json").write_text(json.dumps(dict(films=films,rows=list(rows.values())),indent=2),encoding="utf8")
    print([f["title"] for f in films])


if __name__=="__main__":
    main()

