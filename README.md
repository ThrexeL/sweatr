# Sweatr

A deliberately tacky ugly-Christmas-sweater stylist agent. Fly.io Hack-mas entry, gunning for the $1,000 "Ugliest Sweater" award.

Tell Sweatr one line about your day and it knits you a cheesy four-line rhyme, served on a hideous sweater-styled page: blinking Comic Sans, clashing neon stripes, tiled reindeer and snowflake emoji, a scrolling marquee, and a button that reads the rhyme aloud.

![Sweatr demo](demo.png)

## Live

https://sweatr-caw5u.sprites.app/ (runs on a Fly.io Sprite)

## How it works

- `app.py` is a tiny Python web server running as a Sprite service on port 8080.
- On start it asks `sprite-env connectors find gemini` for the **Google Gemini connector** gateway URL.
- Each `/knit` request sends your line to Gemini (`gemini-flash-lite-latest`) through that gateway. The Gemini API key lives in Fly's connector, never on the Sprite.
- If the connector is unreachable, it falls back to a local verse so the page never breaks.

Built during Hack-mas (26 Dec 2026 to 1 Jan 2027) on Fly's free credit, with no card added.

MIT licensed.