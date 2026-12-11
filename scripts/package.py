"""Produce the public kit from its installable source tree."""
from pathlib import Path
import shutil
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "ai-launch-video-kit"
OUT = ROOT / "distribution"
OUT.mkdir(parents=True, exist_ok=True)
with ZipFile(OUT / "ai-launch-video-kit.zip", "w") as bundle:
    for file in sorted(SKILL.rglob("*")):
        if file.is_file() and "__pycache__" not in file.parts:
            entry = ZipInfo(("ai-launch-video-kit" / file.relative_to(SKILL)).as_posix(), (2026, 1, 1, 0, 0, 0))
            entry.compress_type = ZIP_DEFLATED
            bundle.writestr(entry, file.read_bytes())
shutil.copyfile(SKILL / "PROMPT.txt", OUT / "prompt.txt")
print(f"Packaged {OUT / 'ai-launch-video-kit.zip'}")

