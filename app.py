#!/usr/bin/env python3
"""Sweatr - the ugliest sweater stylist agent. Fly.io Hack-mas entry.

Runs on a Fly.io Sprite. Uses the Sprites Gemini connector gateway
for model-generated rhymes; the model key never lives on this machine.
If the connector isnt configured yet, falls back to a local verse that
still mentions the users input.
"""
import html
import json
import os
import random
import re
import subprocess
import sys
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

MODELS = ["gemini-flash-lite-latest", "gemini-flash-latest", "gemini-2.5-flash-lite"]

SYSTEM = (
    "You are Sweatr, a deliberately tacky ugly-Christmas-sweater stylist agent. "
    "The user tells you one line about their day. Reply with a 4-line cheesy "
    "rhyming verse (AABB) about their day, themed like an ugly Christmas sweater: "
    "pun-heavy, wholesome, maximum kitsch. Each line under 70 characters. "
    "Output ONLY the four lines, no title, no commentary."
)


def log(msg):
    print(f"[sweatr] {msg}", file=sys.stderr, flush=True)


def find_gateway():
    """Return the Sprites Gemini connector gateway URL. No API key lives here."""
    url = os.environ.get("GEMINI_GATEWAY_URL")
    if url:
        return url.rstrip("/")
    try:
        out = subprocess.run(
            ["sprite-env", "connectors", "find", "gemini"],
            capture_output=True, text=True, timeout=20,
        ).stdout
        m = re.search(r"http://sprite\.internal/v1/gateway/gemini/[A-Za-z0-9_-]+", out)
        if m:
            log(f"gateway from sprite-env: {m.group(0)}")
            return m.group(0)
        log("sprite-env connectors find gemini: no match")
    except Exception as e:
        log(f"sprite-env connectors find gemini failed: {e}")
    return None


GATEWAY = find_gateway()


def knit_rhyme_via_connector(day_line):
    """Ask Gemini through the Fly.io Sprites connector. Returns 4 lines or None."""
    if not GATEWAY:
        log("no gateway configured; skipping connector")
        return None
    payload = json.dumps({
        "systemInstruction": {"parts": [{"text": SYSTEM}]},
        "contents": [{"role": "user", "parts": [{"text": day_line[:300]}]}],
        "generationConfig": {"temperature": 1.1, "maxOutputTokens": 200},
    }).encode()
    for model in MODELS:
        req = urllib.request.Request(
            f"{GATEWAY}/v1beta/models/{model}:generateContent",
            data=payload, headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read())
            parts = data["candidates"][0]["content"]["parts"]
            text = "".join(p.get("text", "") for p in parts).strip()
            lines = [l.strip(" *-") for l in text.splitlines() if l.strip()]
            if len(lines) >= 4:
                log(f"connector rhyme OK via {model}")
                return lines[:4]
        except Exception as e:
            log(f"connector call failed for {model}: {e}")
    return None

def local_rhyme(day_line):
    """Generate a cheesy 4-line verse that mentions the users input."""
    echo = (day_line or "nothing much").strip()
    if len(echo) > 60:
        echo = echo[:57] + "..."
    return [
        f"You told Sweatr: {echo}",
        "A verse gets knitted, tacky and true,",
        "with blinking lights just for you,",
        "Wear it proud — ugliest sweater award, here you come!",
    ]


def knit_rhyme(day_line):
    verse = knit_rhyme_via_connector(day_line)
    if verse:
        return verse
    log("falling back to local input-specific rhyme")
    return local_rhyme(day_line)


PALETTES = [
    ("#ff00ff", "#00ff00"), ("#ff2d00", "#ffff00"), ("#00ffff", "#ff00aa"),
    ("#ffe100", "#00ff66"), ("#ff6600", "#66ffcc"),
]
BG = "🦌,❄,🎄,⭐,🎁,🔔".split(",")


def page(verse=None, day_line=""):
    fg, bg2 = random.choice(PALETTES)
    tile = random.choice(BG)
    v = verse or ["Click the button and tell Sweatr about your day!",
                  "A rhyme gets knitted, tacky and true,",
                  "then this sweater gets uglier for you,",
                  "blinking Comic Sans and all that's wrong."]
    rhyme_html = "".join(
        f'<div class="line">{html.escape(l)}</div>' for l in v)
    stitch = "".join(
        f'<span style="color:{random.choice([fg, bg2, "#ffffff"])}">'
        f'{html.escape(c if c != " " else "&nbsp;")}</span>'
        for c in "SWEATR")
    return f"""<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Sweatr - the ugly sweater stylist</title>
<style>
body{{margin:0;font-family:'Comic Sans MS','Comic Sans',cursive;
background-image:repeating-linear-gradient(45deg,{fg}22 0 20px,{bg2}22 20px 40px),
url("data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' width='96' height='96'><text x='8' y='64' font-size='56'>{tile}</text></svg>");}}
.sweater{{max-width:720px;margin:24px auto;padding:28px;border:12px ridge {bg2};
border-radius:40px 40px 8px 8px;background:
repeating-linear-gradient(90deg,{fg} 0 14px,#fff 14px 22px,{bg2} 22px 36px,#fff 36px 44px);}}
h1{{animation:blink 1s steps(1) infinite;text-align:center;font-size:44px;
color:#fff;text-shadow:3px 3px 0 {fg},-3px -3px 0 {bg2};margin:4px;}}
@keyframes blink{{50%{{opacity:.15}}}}
.marquee{{overflow:hidden;white-space:nowrap;background:{bg2};color:{fg};
font-weight:bold;font-size:20px;border:4px dashed #fff;}}
.marquee span{{display:inline-block;padding-left:100%;animation:scroll 9s linear infinite;}}
@keyframes scroll{{to{{transform:translateX(-100%)}}}}
.knit{{text-align:center;background:#ffffffcc;padding:16px;border:6px double {fg};margin-top:14px;}}
textarea{{width:95%;font-family:inherit;font-size:18px;border:4px dotted {bg2};}}
button{{font-family:inherit;font-size:22px;background:{fg};color:#fff;cursor:pointer;
border:5px outset {bg2};animation:pulse 1.2s ease-in-out infinite;}}
@keyframes pulse{{50%{{transform:scale(1.06)}}}}
.front{{background:#2e004f;border:8px solid {fg};padding:16px;margin-top:14px;
text-align:center;}}
.stitch{{letter-spacing:10px;font-size:30px;font-weight:bold;}}
.line{{font-size:26px;color:#ffe600;margin:8px 0;text-shadow:2px 2px 0 #f0f;
animation:wobble 2s ease-in-out infinite;}}
@keyframes wobble{{25%{{transform:rotate(-1.2deg)}}75%{{transform:rotate(1.2deg)}}}}
footer{{text-align:center;color:#fff;font-size:13px;margin:14px;
text-shadow:1px 1px 2px #000;}}
</style></head><body>
<div class="sweater">
<h1>🎄 SWEATR 🎄</h1>
<div class="marquee"><span>🦌 ❄ UGLY SWEATER STYLIST AGENT ⭐ 100% HAND-KNITTED HTML 🎁 ❄ RUNS ON A FLY.IO SPRITE 🔔 {stitch} 🎅 MERRY KITSCH-MAS 🦌 ❄</span></div>
<div class="front"><div class="stitch">{" ".join(v[:1]) and ""}{rhyme_html}</div>
<p><button id="hear" type="button" onclick="speak()">🔊 HEAR THE RHYME</button></p></div>
<div class="knit">
<p><b>Tell Sweatr about your day. It knits you a sweater-worthy rhyme.</b></p>
<form method="POST" action="/knit">
<textarea name="day" rows="3" placeholder="e.g. I debugged a printer for six hours and it won">{html.escape(day_line)}</textarea>
<p><button type="submit">🧶 KNIT MY SWEATER</button></p>
</form></div>
<footer>Sweatr · a Hack-mas agent on a Fly.io Sprite · rhymes by Gemini via the Fly.io Sprites connector (key never on the Sprite)</footer>
</div>
<script>
function speak(){{var t={json.dumps(" ".join(v))};var u=new SpeechSynthesisUtterance(t);
u.rate=.95;u.pitch=1.4;u.lang="en-US";
var b=document.getElementById("hear");
if(!window.speechSynthesis){{alert("Your browser can't read aloud. Try Chrome or Edge.");return;}}
var vs=speechSynthesis.getVoices();
var pick=vs.find(function(x){{return x.localService&&/^en/i.test(x.lang);}})||vs.find(function(x){{return /^en/i.test(x.lang);}});
if(pick)u.voice=pick;
u.onstart=function(){{b.textContent="🔊 SINGING...";}};
u.onend=function(){{b.textContent="🔊 HEAR THE RHYME";}};
u.onerror=function(e){{b.textContent="🔊 HEAR THE RHYME";if(e.error!=="interrupted"&&e.error!=="canceled")alert("Could not play audio ("+e.error+"). Check your volume or try Chrome.");}};
window._sweatrU=u;speechSynthesis.cancel();speechSynthesis.resume();
setTimeout(function(){{speechSynthesis.speak(u);}},60);}}
if(window.speechSynthesis){{speechSynthesis.getVoices();speechSynthesis.onvoiceschanged=function(){{speechSynthesis.getVoices();}};}}
</script></body></html>"""


class Handler(BaseHTTPRequestHandler):
    def _send(self, body, code=200):
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(body.encode())

    def do_GET(self):
        self._send(page())

    def do_POST(self):
        if self.path != "/knit":
            self._send(page(), 404)
            return
        n = int(self.headers.get("Content-Length", 0) or 0)
        form = self.rfile.read(n).decode()
        m = re.search(r"day=([^&]*)", form)
        from urllib.parse import unquote_plus
        day_line = unquote_plus(m.group(1)) if m else ""
        verse = knit_rhyme(day_line or "nothing much happened today")
        self._send(page(verse, day_line))

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    print("Sweatr up. gateway:", GATEWAY, flush=True)
    ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
