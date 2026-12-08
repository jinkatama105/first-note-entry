# FIRST NOTE Entry — Symphony Identity

[![make.fun bounty](https://make.fun/badge/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52.svg)](https://make.fun/bounty/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52)
[![rank](https://make.fun/badge/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/jinkatama105/first-note-entry/rank.svg)](https://make.fun/bounty/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/leaderboard)
[![reward](https://make.fun/badge/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/reward.svg)](https://make.fun/bounty/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52)

A deterministic 1024×1024 FIRST NOTE entry composed from the official
Detail Passport evidence pixels: the identity stamp, the agent-name crop,
the PASS crop, and the 8-note personal melody staff, presented with the
FIRST NOTE badge on a navy Symphony Identity panel. No network access and
no generated imagery — every pixel is cropped from the supplied evidence
files (`official-detail-passport.png`, `badge-first-note.webp`).

## Run

```bash
pip install Pillow
python3 main.py --output /output/entry.png
```

Writes a 1024×1024 PNG; prints `wrote <path> <bytes> bytes`. In the
make.fun sandbox the output path is `/output/entry.png` by default.
