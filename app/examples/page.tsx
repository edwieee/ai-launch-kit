import { Header, Footer } from "../shell";
import { LightTable, Screening } from "../studio";
import edition from "../edition.json";

export const metadata = {title: "Example films · AI Launch Video Kit", alternates:{canonical:"/examples"}};
export default function Examples() {
  return <div className="page"><Header/><main id="main">
    <section className="lead compact"><a href="/">Back to the kit</a><h1>Example films</h1>
      <p className="leadText">Two silent cuts of the Mount Tamalpais Gravity Railroad. Both use automated test selections. The downloadable skill asks a human editor to approve the shots.</p></section>
    <section className="section"><h2>Watch an edit</h2><Screening films={edition.films}/></section>
    <section className="section"><h2>Try the frame picker</h2><p>Choose a line from <i>Gravity Line</i>, then choose a frame. These selections stay in your browser preview.</p>
      <LightTable rows={edition.rows}/></section>
    <section className="section"><h2>Production records</h2><p>View the artifacts from the archive search, clip review and FFmpeg test run.</p><ul className="records">
      <li><a href="/film/discovery.png">Archive search results</a></li><li><a href="/film/contact-sheet.jpg">Original frame sheet</a></li><li><a href="/film/review.png">Clip review screen</a></li><li><a href="/film/render.png">Render log</a></li><li><a href="/film/export-qc.jpg">Decoded output frames</a></li><li><a href="/film/credits.txt">Film credits and rights designation</a></li>
    </ul></section>
  </main><Footer/></div>;
}
