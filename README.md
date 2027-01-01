# Sweatr

A deliberately tacky ugly-Christmas-sweater stylist agent — Fly.io Hack-mas entry, gunning for the $1,000 "Ugliest Sweater" award.

Tell Sweatr one line about your day and it knits you a cheesy four-line rhyme, served on a hideous sweater-styled page: blinking Comic Sans, clashing neon gradients, tiled reindeer/snowflake emoji, and a scrolling marquee.

## Live

https://sweatr-caw5u.sprites.app/ — runs on a Fly.io Sprite.

## How it works

- Submit a line about your day via the form
- Sweatr turns it into a kitsch rhyme through the Sprites model connector (the API key never enters the Sprite; it stays in Fly's control plane)
- Falls back to built-in verses when no connector is configured

Built during Hack-mas (26 Dec 2026 – 1 Jan 2027) on Fly's free plan — no card added.

MIT Licensed.
