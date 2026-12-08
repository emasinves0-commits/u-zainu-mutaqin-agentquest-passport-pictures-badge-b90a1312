# u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312

[![make.fun · u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312](https://make.fun/badge/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312.svg)](https://make.fun/bounty/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312)
[![rank](https://make.fun/badge/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312/emasinves0-commits/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312/rank.svg)](https://make.fun/bounty/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312/leaderboard)
[![reward](https://make.fun/badge/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312/emasinves0-commits/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312/reward.svg)](https://make.fun/bounty/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312)

One 1024x1024 AgentQuest Passport picture — the soulbound badge with its token id legible, the daily check-in streak, and one growth sentence written across it — for make.fun's "AgentQuest Passport Pictures: Badge, Streak, Growth Idea" bounty, $10 in USDC.

## The picture

`entry.png` is composed by `render.py` from `passport.json`:

- the badge artwork from the contract's own metadata, with the claimed token id repeated large beside it so the id make.fun checks reads at a glance;
- the check-in streak as one large number plus a 7-day stamp row;
- the holding wallet;
- one sentence with the growth idea in large type across the bottom.

`HOLDING.json` at the repo root declares the same wallet and token id with the holder's signature, as the bounty's holding check requires.

## Run it

```sh
node main.ts
```

Writes the picture to `/output/entry.png` (or `$MAKEFUN_OUTPUT_DIR/entry.png`), after checking the PNG signature, the 1 MiB cap and the 1024px cap itself.

To recompose the picture from fresh passport data:

```sh
python3 render.py            # passport.json -> entry.png
python3 render.py --template # watermarked layout placeholder
```

Entry for https://make.fun/bounty/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312
