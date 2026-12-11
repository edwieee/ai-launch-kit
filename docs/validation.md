# Release validation

The production Next.js build and TypeScript checks passed. The public download was retrieved through the website; its bytes matched the packaged ZIP and its integrity check passed. The official skills CLI installed the extracted skill into an isolated Codex project. Live archive discovery and contact-sheet generation ran from that installed copy.

## Film checks

| Film | Selection | Landscape | Vertical | Decoded duration |
| --- | --- | --- | --- | --- |
| Gravity Line | Automated test, B1-1 / B2-3 / B3-2 | 1280 × 720 | 720 × 1280 | 288 frames, 12.00 seconds |
| The Bend | Automated test, B1-3 / B2-2 | 1280 × 720 | 720 × 1280 | 168 frames, 7.00 seconds |

Both formats use H.264 and 24 fps. Review playback was exercised against a real source excerpt. The independent trial rejected missing decisions, a stale manifest and unchecked rights confirmation before exporting. It also exposed a one-frame timing error per clip. Resetting clip timestamps before frame-rate conversion corrected the issue. The derivative checksum is recorded in each edit manifest. The rights designation is an archive metadata statement. The demonstration selections were automated.

## Website checks

Edge exercised ZIP download, exact prompt copying, installation-command copying, X follow/share redirects, both film selectors, all four video streams, the frame selector and six production-record links. The runtime emitted independent download, follow-intent and share-intent request events. Both pages fit widths of 320, 390 and 768 pixels without horizontal overflow. Desktop and mobile captures were inspected. The homepage now includes the Gravity Line frame sheet and rough cut below the text guide.

[Desktop screenshot](checks/desktop.png) · [Mobile screenshot](checks/mobile.png) · [Frame-picker capture](checks/frame-picker.png) · [Measured results](checks/results.json)

## Launch status

Verified on a local production server. Public website hosting is pending. The local ZIP install is tested. The repository install command is in the root README. See the root README for Vercel setup. The current edition requires a follow-intent visit and a visitor confirmation to unlock the site download.
