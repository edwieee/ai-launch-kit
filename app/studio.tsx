"use client";
import { useState } from "react";

type Film = {slug: string; title: string; duration: number; note: string; lines: string[]};
type Shot = {label: string; beat: number; line: string; start: number; image: string; description: string};
const clock = (n: number) => new Date(n * 1000).toISOString().slice(14, 19);

export function CopyText({text, label}: {text: string; label: string}) {
  const [status, setStatus] = useState("");
  async function copy() {
    try {
      await navigator.clipboard.writeText(text);
      setStatus("Copied");
    } catch {
      setStatus("Select the text and copy it manually.");
    }
  }
  return <span className="copyWrap"><button onClick={copy}>{label}</button><small role="status">{status}</small></span>;
}

export function Screening({ films }: { films: Film[] }) {
  const [index, setIndex] = useState(0);
  const [format, setFormat] = useState("landscape");
  const film = films[index];
  return <div>
    <div className="fields">
      <label>Film<select value={index} onChange={event => setIndex(Number(event.target.value))}>
        {films.map((f, i) => <option key={f.slug} value={i}>{f.title} · {f.duration}s</option>)}
      </select></label>
      <label>Format<select value={format} onChange={event => setFormat(event.target.value)}>
        <option value="landscape">Landscape · 16:9</option><option value="vertical">Vertical · 9:16</option>
      </select></label>
    </div>
    <video key={film.slug + format} controls playsInline preload="metadata" aria-label={film.title + " in " + format}>
      <source src={`/film/${film.slug}/${format}.mp4`} type="video/mp4"/>
      <track default kind="captions" srcLang="en" label="Script" src={`/film/${film.slug}/script.vtt`}/>
    </video>
    <p className="caption">{film.note}</p>
    <p className="transcript">“{film.lines.join(" ")}”</p>
    <div className="linkRow"><a href={`/film/${film.slug}/${format}.mp4`} download>Save this film</a><a href={`/film/${film.slug}/edit.json`}>Edit decisions</a></div>
  </div>;
}

export function LightTable({rows}: {rows: Shot[][]}) {
  const [beat, setBeat] = useState(0);
  const [choices, setChoices] = useState(rows.map(() => 0));
  const row = rows[beat];
  const chosen = row[choices[beat]];
  return <div><label>Script line<select value={beat} onChange={event => setBeat(Number(event.target.value))}>
    {rows.map((r, i) => <option key={r[0].beat} value={i}>{i+1}. {r[0].line}</option>)}
  </select></label>
  <div className="strip" role="group" aria-label="Candidate frames">{row.map((shot,i) =>
    <button key={shot.label} aria-pressed={choices[beat] === i} aria-label={`${shot.label} at ${clock(shot.start)}. ${shot.description}`}
      onClick={() => setChoices(old => old.map((v, k) => k === beat ? i : v))}>
      <img loading="lazy" src={shot.image} alt=""/><span>{shot.label} · {clock(shot.start)}</span>
    </button>)}</div>
    <p aria-live="polite" className="caption">{chosen.description} &nbsp; Sequence: {rows.map((r,i) => r[choices[i]].label).join(" / ")}</p>
  </div>;
}
