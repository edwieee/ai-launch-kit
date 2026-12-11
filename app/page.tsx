import { readFileSync, statSync } from "node:fs";
import path from "node:path";
import { cookies } from "next/headers";
import { CopyText } from "./studio";
import { Header, Footer } from "./shell";
import { FollowStep } from "./follow-step";
import edition from "./edition.json";
import { followCookie, kitFile, unlockedState, visitState } from "./kit-access";

function PromptBlock({text, label}: {text: string; label: string}) {
  return <div className="content"><pre tabIndex={0} className="prompt">{text}</pre><CopyText text={text} label={label}/></div>;
}

function KitResources() {
  const folder = path.join(process.cwd(), "distribution");
  const size = Math.ceil(statSync(path.join(folder, kitFile)).size / 1024);
  const repo = process.env.GITHUB_REPOSITORY || [process.env.VERCEL_GIT_REPO_OWNER, process.env.VERCEL_GIT_REPO_SLUG].filter(Boolean).join("/");
  const published = /^[\w.-]+\/[\w.-]+$/.test(repo);
  const command = `npx skills add ${published ? repo : "./ai-launch-video-kit"} --skill ai-launch-video-kit`;
  return <>
    <h2>Your kit is unlocked</h2>
    <p>Download the complete kit or jump to the copyable prompt.</p>
    <div className="actionRow downloadRow"><a className="primary" href="/go/download" download={kitFile}>Download the kit</a><span className="fileMeta">ZIP · {size} KB</span></div>
    <p><a href="#guide">Open the launch video prompt</a></p>
    <details className="disclosure"><summary>Install the agent skill</summary><div className="content">
      <p>{published ? "Run this command from your project directory." : "Extract the ZIP and open a terminal in the folder containing the ai-launch-video-kit directory."}</p>
      <pre><code>{command}</code></pre><CopyText text={command} label="Copy command"/>
      <p>Follow the Python setup in the README, then ask your agent to use AI Launch Video Kit with your brief.</p>
    </div></details>
  </>;
}

export default async function Home({searchParams}: {searchParams: Promise<{step?: string}>}) {
  const state = (await cookies()).get(followCookie)?.value;
  const { step } = await searchParams;
  return <div className="page"><Header/><main id="main">
    <section className="lead">
      <p className="kicker">Free prompt + agent skill</p>
      <h1>AI Launch Video Kit</h1>
      <p className="leadText">Make a cinematic video for your next launch. Give your AI agent a product brief, pick the shots, and cut a widescreen trailer and a vertical teaser.</p>
    </section>
    <section className="section" id="get-kit">
      {state === unlockedState ? <KitResources/> : <>
        <h2>Get the free kit</h2><FollowStep opened={state === visitState} retry={step === "follow"}/>
      </>}
    </section>
    <section className="section" id="guide"><h2>Launch video prompt</h2>
      {state === unlockedState ? <>
        <p>Copy the main prompt, then append one line of narration per shot or describe the product, audience and action you want viewers to take.</p>
        <PromptBlock text={readFileSync(path.join(process.cwd(), "distribution", "prompt.txt"), "utf8")} label="Copy main prompt"/>
        <a href="/go/prompt" download>Save prompt as text</a>
      </> : <p><a href="#get-kit">Unlock the main prompt</a> to get the complete instructions for scouting footage, reviewing rights, choosing frames and cutting both formats.</p>}
      <p>Using the installed skill? Give it your script and say, “Use ai-launch-video-kit. Show me the frame sheet and wait for my selections.”</p>
    </section>
    <section className="section" id="frame-selection">
      <h2>What the chat returns</h2>
      <p>Choose one frame for each line of your script. Each option starts a four-second clip.</p>
      <p className="caption">Source: <a href="https://archive.org/details/MountTam1917">Mount Tamalpais Gravity Railroad (1917)</a>. The archive lists a public-domain designation.</p>
      {edition.rows.map((row, index) => <figure className="exampleBeat" key={row[0].beat}>
        <figcaption>{index + 1}. {row[0].line}</figcaption>
        <div className="exampleFrames">{row.map(shot =>
          <div key={shot.label}><img src={shot.image} alt={shot.description} loading="lazy"/><span>{shot.label} · {shot.start}s</span></div>
        )}</div>
      </figure>)}
      <p>Which three shots should I cut? Reply with one label per line, in script order, and confirm that you reviewed the source rights for your use.</p>
    </section>
  </main><Footer/></div>;
}
