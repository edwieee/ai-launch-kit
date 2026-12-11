# AI Launch Video Kit

A free cinematic launch video kit and a text-first Next.js site. Visitors open the creator’s X follow intent, return and confirm their follow to unlock the ZIP, prompt and install guide. Examples are publicly viewable.

## Run the site

Use Node.js 22 or newer. From this directory run `npm ci`, then `npm run dev`. For production use `npm run build` followed by `npm start`. The checked-in demo assets and server-served ZIP allow a production build without contacting Internet Archive or running Python.

## Deploy to Vercel and GitHub

Import the edwieee/ai-launch-kit repository into Vercel using the Next.js preset. Use the platform’s standard Node build and server runtime. The follow and download routes require that runtime. Set `SITE_URL` to the public HTTPS origin for canonical links and share previews, then rebuild. Vercel’s production host is the fallback. When using a public repository, set `GITHUB_REPOSITORY` to its owner/name to show a remote install command. Vercel Git integration can also supply owner and repo. Outside that environment the site shows the working ZIP installation path.

The skill lives at `skills/ai-launch-video-kit/SKILL.md`. Install from GitHub with `npx skills add edwieee/ai-launch-kit --skill ai-launch-video-kit`. Locally, extract distribution/ai-launch-video-kit.zip and run `npx skills add ./ai-launch-video-kit --skill ai-launch-video-kit` from its parent directory. The editor setup and Python requirements are in the skill’s README.

## Releases and analytics

Edit the skill source, then run `python scripts/package.py` and commit the refreshed distribution folder. The archive contains the skill, scripts, local review UI, original prompt, license, example script and frame plan. The site serves the same prompt.

The server logs follow-intent opens, self-confirmations, download requests, prompt downloads and share-intent opens. Count the matching event names in runtime logs or a configured log drain. These are request counts, which may include repeats and bots. The application event contains an event name. Log retention depends on the hosting plan. A first-party HTTP-only cookie remembers the follow step and subsequent self-confirmation for 30 days. The site does not query X follower status. Public GitHub installation is a separate distribution channel. The site collects no emails.

## Example assets

Gravity Line (12 seconds) and The Bend (7 seconds) use independent scripts and real FFmpeg exports from the 1917 Mount Tamalpais Gravity Railroad reel. Both are clearly labeled automated test edits. Primary picks are B1-1, B2-3, B3-2. Review the supplied item record, license designation and changes in public/film/credits.txt and each film’s edit.json. The normal skill pauses for human selection and rights review. Exports are silent, with separate WebVTT captions.

The local acquisition and editing records are under .work/gravity and .work/trial, excluded from Git. To rebuild the edition from those completed runs, use `python scripts/edition.py .work/gravity .work/trial` in the media environment. Frame sheets and process evidence are accessible via text links on /examples. See docs/validation.md for tested release behavior.

Original kit code and documentation use the MIT terms in skills/ai-launch-video-kit/LICENSE. Archive excerpts and stills retain the source terms. Public marketing uses the AI Launch Video Kit identity.
