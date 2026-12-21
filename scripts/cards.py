"""Draws the glass cards.
python3 scripts/cards.py        -> every card
python3 scripts/cards.py stats  -> only the GitHub stats card, with live numbers
"""
import base64, json, os, sys, urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets"
USER = "NonDarshan"
FONT = "ui-rounded,'SF Pro Rounded',Nunito,'Segoe UI',Helvetica,Arial,sans-serif"
YELLOW, PEACH, SKY, LILAC, MINT = "#ffe27a", "#ffbc8f", "#9ed4ff", "#c8b5ff", "#b4ebd3"
INK, SOFT = "#222b4d", "#48537c"


def text(x, y, s, size=21, weight=500, fill=SOFT, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}">{escape(s)}</text>')


def lines(x, y, rows, size=21, gap=32):
    return "".join(text(x, y + i * gap, r, size) for i, r in enumerate(rows))


def card(name, h, body, colors=(YELLOW, SKY, LILAC)):
    a, b, c = colors
    (OUT / f"{name}.svg").write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" width="640" height="{h}" viewBox="0 0 640 {h}" font-family="{FONT}">
<defs><clipPath id="c"><rect width="640" height="{h}" rx="30"/></clipPath>
<filter id="b" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="32"/></filter>
<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".8"/><stop offset="1" stop-color="#fff" stop-opacity=".46"/></linearGradient></defs>
<g clip-path="url(#c)"><rect width="640" height="{h}" fill="#edf1fd"/><g filter="url(#b)"><circle cx="50" cy="10" r="100" fill="{a}"/><circle cx="600" cy="{h}" r="120" fill="{b}"/><circle cx="480" cy="0" r="75" fill="{c}"/></g></g>
<rect x="10" y="10" width="620" height="{h - 20}" rx="22" fill="url(#g)" stroke="#fff" stroke-width="2"/>
{body}
</svg>''', encoding="utf-8")


def equalizer(x, y, n=7):
    style = ('<style>.q{animation:q 1.1s ease-in-out infinite alternate;transform-box:fill-box;transform-origin:bottom}'
             '@keyframes q{from{transform:scaleY(.25)}to{transform:scaleY(1)}}'
             '@media(prefers-reduced-motion:reduce){.q{animation:none}}</style>')
    return style + "".join(
        f'<rect class="q" x="{x + i * 13}" y="{y - 40 + (i % 3) * 7}" width="8" height="{40 - (i % 3) * 7}" rx="4" '
        f'fill="#6f74d8" style="animation-delay:-{i * .27:.2f}s"/>' for i in range(n))


def static_cards():
    card("header", 208,
         text(40, 84, "Darshan Vyas", 46, 800, INK)
         + text(40, 124, "AIML student, builder, gamer", 23, 600)
         + text(40, 170, "I have no enemies, only bugs to fix.", 20)
         + equalizer(502, 112))

    for name, title, colors in [
        ("h-now", "Now playing", (MINT, SKY, LILAC)), ("h-party", "My party", (YELLOW, PEACH, SKY)),
        ("h-profile", "Trainer profile", (SKY, LILAC, MINT)), ("h-tracks", "Project tracklist", (LILAC, PEACH, YELLOW)),
        ("h-moves", "Moves I know", (PEACH, YELLOW, MINT)), ("h-stats", "Trainer stats", (SKY, MINT, YELLOW)),
        ("h-trade", "Trade with me", (LILAC, SKY, PEACH))]:
        card(name, 76, text(320, 47, title, 26, 800, INK, "middle"), colors)

    card("about", 372,
         lines(40, 60, ["Hey, I'm Darshan. I'm in my third year of", "B.Tech CSE (AIML) at GHRCEM, Pune."])
         + lines(40, 140, ["Right now I'm learning AI/ML and SQL.", "Oracle DB is next on my list."])
         + lines(40, 220, ["I also mess around with Android GSIs, the", "Linux terminal, open source tools and games."])
         + lines(40, 300, ["Ask me about Python, C, Linux basics or", "computer vision."]), (SKY, LILAC, YELLOW))

    projects = [
        ("p-visionsign", "1. VisionSign", ["A sign language translator, built with", "Python and computer vision."], "Python, CV", "Lucario", (SKY, LILAC, MINT)),
        ("p-seaq", "2. SeaQ", ["My group project for the", "Smart India Hackathon (SIH)."], "JavaScript", "Greninja", (MINT, SKY, SKY)),
        ("p-fitsbit", "3. FitsBit", ["My first-year project. Book a local gym", "for the day and pay as you go."], "HTML, CSS", "Dragonite", (PEACH, YELLOW, SKY)),
        ("p-infinityx", "4. Project Infinity-X GSI", ["An unofficial Infinity-X GSI, so phones", "with Treble support can try the ROM."], "Android, GSI", "Hydreigon", (LILAC, SKY, PEACH))]
    for name, title, desc, stack, partner, colors in projects:
        card(name, 206, text(40, 58, title, 28, 800, INK) + lines(40, 98, desc, 21, 30)
             + text(40, 174, stack, 18, 700) + text(600, 174, f"Partner: {partner}", 18, 700, SOFT, "end"), colors)

    body = ""
    groups = [("Languages", [("Python", SKY), ("C", LILAC), ("HTML", PEACH), ("CSS", MINT)]),
              ("Tools and cloud", [("Git", PEACH), ("GitHub", LILAC), ("VS Code", SKY), ("Linux", YELLOW), ("AWS (basic)", MINT)]),
              ("Still levelling up", [("AI / ML", YELLOW), ("SQL", SKY), ("Oracle DB next", PEACH)])]
    for g, (label, chips) in enumerate(groups):
        y, x = 50 + g * 98, 40
        body += text(40, y, label, 20, 800, INK)
        for chip, color in chips:
            w = len(chip) * 11 + 30
            body += f'<rect x="{x}" y="{y + 16}" width="{w}" height="40" rx="20" fill="{color}" fill-opacity=".8" stroke="#fff" stroke-width="2"/>'
            body += text(x + w / 2, y + 42, chip, 18, 700, INK, "middle")
            x += w + 10
    card("moves", 328, body, (LILAC, YELLOW, SKY))

    for name, title, value, colors in [
        ("c-email", "Email", "vyasdarshan@icloud.com", (SKY, MINT, LILAC)),
        ("c-linkedin", "LinkedIn", "darshan-v-vyas", (LILAC, SKY, SKY)),
        ("c-github", "GitHub", "@NonDarshan", (YELLOW, PEACH, LILAC))]:
        card(name, 112, text(40, 52, title, 25, 800, INK) + text(40, 84, value, 20), colors)

    code = base64.b64encode((OUT / "code.png").read_bytes()).decode()
    card("spotify-code", 208, text(320, 50, "Scan to find me on Spotify", 21, 700, INK, "middle")
         + '<clipPath id="r"><rect x="32" y="68" width="576" height="117" rx="18"/></clipPath>'
         + f'<image x="32" y="68" width="576" height="117" clip-path="url(#r)" href="data:image/png;base64,{code}"/>', (MINT, LILAC, SKY))

    card("now-playing", 200, text(320, 92, "My current song will show up here", 24, 800, INK, "middle")
         + text(320, 130, "Tap to open my Spotify for now", 20, 500, SOFT, "middle"), (MINT, SKY, LILAC))
    card("footer", 100, text(320, 57, "Build clean, keep learning.", 22, 700, INK, "middle"), (PEACH, SKY, YELLOW))


def stats_card(numbers, langs):
    body = ""
    for x, value, label in zip((95, 245, 395, 545), numbers, ("followers", "contributions", "day streak", "best this year")):
        body += text(x, 74, str(value), 38, 800, INK, "middle") + text(x, 104, label, 17, 600, SOFT, "middle")
    if not langs:
        body += text(320, 230, "Run the stats action once to fill this in.", 21, 600, SOFT, "middle")
    for i, (name, pct) in enumerate(langs):
        y = 164 + i * 42
        body += text(40, y, name[:17], 18, 700, INK) + text(600, y, f"{pct:.1f}%", 17, 600, SOFT, "end")
        body += f'<rect x="220" y="{y - 13}" width="300" height="12" rx="6" fill="#fff"/>'
        body += f'<rect x="220" y="{y - 13}" width="{max(12, 3 * pct):.0f}" height="12" rx="6" fill="#6f74d8"/>'
    card("stats", 368, body, (SKY, MINT, LILAC))


def live_stats():
    query = """query($u:String!){user(login:$u){followers{totalCount}
      contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}
      repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){nodes{languages(first:10){edges{size node{name}}}}}}}}"""
    req = urllib.request.Request("https://api.github.com/graphql",
                                 json.dumps({"query": query, "variables": {"u": USER}}).encode(),
                                 {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"]})
    user = json.load(urllib.request.urlopen(req, timeout=30))["data"]["user"]
    cal = user["contributionsCollection"]["contributionCalendar"]
    days = [d["contributionCount"] for w in cal["weeks"] for d in w["contributionDays"]]
    best = run = 0
    for count in days:
        run = run + 1 if count else 0
        best = max(best, run)
    current = 0
    for count in reversed(days[:-1] if days and not days[-1] else days):  # today isn't over yet
        if not count:
            break
        current += 1
    sizes = {}
    for repo in user["repositories"]["nodes"]:
        for edge in repo["languages"]["edges"]:
            sizes[edge["node"]["name"]] = sizes.get(edge["node"]["name"], 0) + edge["size"]
    total = sum(sizes.values()) or 1
    top = sorted(sizes.items(), key=lambda kv: -kv[1])[:5]
    stats_card((user["followers"]["totalCount"], cal["totalContributions"], current, best),
               [(n, s * 100 / total) for n, s in top])


if __name__ == "__main__":
    if sys.argv[1:] == ["stats"]:
        live_stats()
    else:
        static_cards()
        stats_card(("-",) * 4, [])
