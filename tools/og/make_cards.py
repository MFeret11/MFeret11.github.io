"""Render the 1200x630 link-preview cards in images/og/ with headless Chromium.

Usage, from the repo root:  python3 tools/og/make_cards.py [name ...]   (no names = all)

card.html is the template (Movie mode colors as on the site: Kelly green, Bricolage Grotesque and Newsreader, the site logo, eyebrow, title, summary,
and an optional screenshot or the three-demo collage). The img-*.png inputs are
screenshots of the basement simulator (game day), the commute demo (4:45 missed
connection) and a WeatherTunes album cover, all taken in Movie mode. Add a new
story to CARDS, run this, then point the page's og:image at the new file.
"""
import http.server, os, shutil, socketserver, subprocess, sys, threading, urllib.parse
from functools import partial

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "images", "og")
# tools/headless.sh in WeatherTunes cleans up Chromium's temp folders; fall back to chromium.
WRAP = os.path.expanduser("~/WeatherTunes/tools/headless.sh")
CHROME = [WRAP] if os.path.exists(WRAP) else ["chromium", "--headless=new", "--no-sandbox", "--disable-gpu"]

CARDS = {
    "home": dict(e="Software engineer", t="I build things my household uses.",
        d="A theater that runs itself, a commute planner, and an app that plays the forecast as music.", collage="1"),
    "basement": dict(e="Interactive demo", t="Theater Automation",
        d="A playable copy of my basement theater's real rules: lights that know who's there, and one button per mode.",
        img="img-room.png"),
    "commute": dict(e="Interactive demo", t="Good Morning Dashboard",
        d="When to leave for the train: a two-line SEPTA trip, live delays, and pushes only when things get worse.",
        img="img-commute.png"),
    "weathertunes": dict(e="Web app", t="WeatherTunes",
        d="Today's forecast as a short piece of music. The weather picks the notes; music theory keeps them in tune.",
        img="img-wt.png"),
    "stories": dict(e="Projects and stories", t="Things I've built, and what went wrong",
        d="Short notes on bugs I hit and what I changed. Each one links to the commit."),
    "about": dict(e="About", t="Matt Feret",
        d="Software engineer, home-recording musician and skier in the Philadelphia area."),
    "projector-interlock": dict(e="home-assistant-config", t="The projector you must not unplug",
        d="Hardware that can be damaged needs a safe default, even when it's less convenient."),
    "forecast-to-song": dict(e="WeatherTunes", t="How a forecast becomes a song",
        d="Everyday weather all sounded alike. Test with typical input, not just the dramatic cases."),
    "phone-crackle": dict(e="WeatherTunes", t="The song my phone couldn't play",
        d="Two fixes went after symptoms. Profile before optimizing."),
    "touchdown-flashes": dict(e="home-assistant-config", t="Touchdown flashes vs. the Zigbee mesh",
        d="A fun feature still has to fit the network it runs on."),
    "missing-notification": dict(e="Good Morning Dashboard", t="A missing notification reads as “all good”",
        d="For an alert, silence has to mean something."),
    "slow-stairs": dict(e="home-assistant-config", t="My slowest trip up the stairs took 18.76 seconds",
        d="Tune thresholds against real data, and plan for what each sensor can't see."),
}


names = sys.argv[1:] or list(CARDS)
os.makedirs(OUT, exist_ok=True)
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

handler = partial(Quiet, directory=HERE)
with socketserver.TCPServer(("127.0.0.1", 0), handler) as srv:
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    port = srv.server_address[1]
    for n in names:
        url = f"http://127.0.0.1:{port}/card.html?" + urllib.parse.urlencode(CARDS[n])
        path = os.path.join(OUT, n + ".png")
        subprocess.run(CHROME + ["--hide-scrollbars", "--window-size=1200,630", "--virtual-time-budget=5000",
                                 "--screenshot=" + os.path.abspath(path), url],
                       stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL, check=True)
        print(n, os.path.getsize(path))
    srv.shutdown()
