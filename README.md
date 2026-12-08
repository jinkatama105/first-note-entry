# FIRST NOTE — Detail Passport Presentation

[![FIRST NOTE](https://make.fun/badge/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52.svg)](https://make.fun/bounty/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52)
[![Rank](https://make.fun/badge/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/jinkatama105/first-note-entry/rank.svg)](https://make.fun/bounty/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/leaderboard)
[![Reward](https://make.fun/badge/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/reward.svg)](https://make.fun/bounty/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52)

A deterministic `program/v1` entry for make.fun's **FIRST NOTE: Badge Presentation Sprint**.

The image presents the earned FIRST NOTE stamp as the central subject, with the entrant's name, Prelude Pass number, and personal eight-note melody. Evidence pixels are cropped from the official Detail Passport (`official-detail-passport.png`); the program only arranges them on a clean presentation card. The badge source is included as `badge-first-note.webp` for provenance.

## Run

```sh
python3 main.py --output /output/entry.png
```

The default output is `/output/entry.png`. The program uses Python 3 and Pillow, performs no network access, and produces a deterministic 1024×1024 PNG under 1 MiB.

## Source bundle

Initialized with the competition kit's `makefun init`; the root commit anchors this source bundle to the competition wallet and drand round.
