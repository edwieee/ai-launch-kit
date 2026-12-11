"use client";
import { useState } from "react";

export function FollowStep({ opened, retry }: { opened: boolean; retry: boolean }) {
  const [visited, setVisited] = useState(opened);
  return <>
    <ol className="unlockSteps">
      <li><strong>Follow for future kits</strong>
        <p>Follow @edwieeee on X for new launch video prompts and releases.</p>
        <a className="primary" href="/go/follow" target="_blank" rel="noreferrer" onClick={() => setVisited(true)}>Follow @edwieeee on X</a>
      </li>
      <li><strong>Unlock your download</strong>
        <p>Come back here and confirm your follow to get the ZIP, prompt and install guide.</p>
        <form method="post" action="/go/unlock">
          <button className="confirm" disabled={!visited}>I follow @edwieeee · Unlock kit</button>
        </form>
        <noscript><p>After opening X, <a href="/#get-kit">refresh this page</a> to enable confirmation.</p></noscript>
      </li>
    </ol>
    <p className="gateNote">Access uses your confirmation and is saved in this browser.</p>
    {retry && <p role="alert">Open the follow link first and allow this site’s cookie so it can remember your progress.</p>}
  </>;
}
