# The World Today — 3 December 2026

One newspaper-style image summing up the world news of Thursday 3 December 2026, drawn from scratch by a Python program for the make.fun `news-image-20261203` competition.

[![make.fun](https://img.shields.io/badge/make.fun-news--image--20261203-blue)](https://make.fun/c/news-image-20261203)

## How to run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

This writes `out/entry.png` (1024×1024, under 1 MiB). The program uses only the Python 3.13 standard library, makes no network requests, reads no clock and uses no randomness, so it writes byte-identical output on every run.

## How the picture is made

`main.py` draws the whole front page itself: a pixel canvas, a hand-made 5×7 bitmap font, and six geometric scene panels (a Kyiv skyline at dusk, a boat on the sea, a ballot box under a parliament hemicycle, an armoured train, a satellite over the Earth, a parliament house). No photographs and no borrowed art.

## The day's news in the picture

- **Russian strikes kill 25 across Ukraine** — nine dead in Kyiv and six at a Kharkiv bus terminal; shrapnel damages Germany's embassy in the capital.
- **Boat toll climbs off Mauritania** — about 300 people were aboard the boat from Senegal; more than 100 are confirmed dead and the toll may reach 224.
- **Feijóo vows to govern after PP election win** — the People's Party won 132 seats and needs Vox's 52; Sánchez resigned as party leader.
- **Kim in Beijing for first state visit** — Kim Jong Un arrived by armoured train; Xi vowed "firm support".
- **Pentagon: China tested new space weapon** — China tried a new space weapon in orbit, the Pentagon confirmed.
- **India moves to expand parliament** — parliament is set to grow, with a third of seats reserved for women.

Footer notes: an EU force boarded a suspected Russian shadow-fleet ship, the US Supreme Court weighed assault-rifle bans, and 122 bodies were found at a Cape Town funeral parlour.
