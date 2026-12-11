# AI Launch Video Kit

Make a cinematic launch video in a terminal-capable agent. Start with a product brief to draft a hook, reveal and closing line, or bring your own launch script. Python 3.10+ and network access to archive.org and its media hosts are needed for discovery and preview. Exports run locally. Install the dependencies into your chosen Python environment with `python -m pip install -r requirements.txt`. FFmpeg on PATH takes priority over the bundled imageio-ffmpeg binary. It needs the H.264 encoder. Pillow builds the sheets.

## Install

Extract the ZIP. From the directory containing the extracted ai-launch-video-kit folder run `npx skills add ./ai-launch-video-kit --skill ai-launch-video-kit`. Alternatively copy that folder into an Agent Skills directory supported by your agent. Ask the agent to use ai-launch-video-kit with your script. PROMPT.txt is an independent copy-paste version.

## A first cut

Make a new empty work directory and copy examples/gravity-line/script.txt and plan.json into it. In the commands below replace LAUNCH_CLI with the absolute path to scripts/launch.py, quoted when necessary. Keep the working directory constant.

1. `python LAUNCH_CLI board script.txt` makes one storyboard beat per nonempty line. Edit query and seconds in storyboard.json. For the included example set each query to **Mount Tamalpais Gravity Railroad**. Different search words can produce different items. The agent supplies editorial interpretation and shot design.
2. `python LAUNCH_CLI discover` searches Prelinger by default. Use `--collection fedflix` for a different collection or an empty string to search all movies. Inspect discovery.json and the item pages. Duplicate searches per beat are allowed.
3. Write plan.json with one array per beat number. Each option contains item, start (source seconds), and optional focus (0 for left, 1 for right). The supplied example uses the 1917 film's historical catalog identifier. For a different script make a new plan from the actual results.
4. `python LAUNCH_CLI frames plan.json` saves checksummed derivatives, source metadata, contact-sheet.jpg and review.html. Open the HTML locally and watch the options. Review the item record and embedded material. Mark one option per beat, sign the review and download decisions.json into the project. To adjust framing, change focus and generate a fresh sheet.
5. `python LAUNCH_CLI render decisions.json` writes exports/landscape.mp4 (1280×720), vertical.mp4 (720×1280), script.vtt, credits.txt and edit.json. Import the VTT as a subtitle track or enable it in a compatible player. Keep credits with the film. To revisit a different sequence retain its outputs with `--output another-directory`.

The current profile supports exact CC0, Public Domain Mark, legacy CC public-domain designations and standard CC BY URLs. Read usage notes on each item and select another source if there is a conflict. NC, ND, SA, absent and unfamiliar designations require a different workflow. The checker is a metadata filter, not a legal determination.

Cached public MP4s are limited to 80 MiB each and require catalog duration and SHA-1. Timing is chosen by the editor or agent. The filename is never used to guess a preview time. Edits are silent hard cuts. Centered vertical framing is the default and each shot can override it. Render each film in a separate work directory and run one command there at a time. If FFmpeg fails, fix the reported error and repeat the stage. Changes to the storyboard require rediscovery and a fresh review.

