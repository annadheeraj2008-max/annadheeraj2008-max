import os, json, math, datetime, urllib.request

USER = "annadheeraj2008-max"
DAYS = 30

now = datetime.datetime.now(datetime.timezone.utc)
start = now - datetime.timedelta(days=DAYS - 1)

query = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar { weeks { contributionDays { date contributionCount } } }
    }
  }
}"""
payload = json.dumps({"query": query, "variables": {
    "login": USER,
    "from": start.strftime("%Y-%m-%dT00:00:00Z"),
    "to": now.strftime("%Y-%m-%dT%H:%M:%SZ")}}).encode()
req = urllib.request.Request(
    "https://api.github.com/graphql", data=payload,
    headers={"Authorization": "bearer " + os.environ["GH_TOKEN"],
             "Content-Type": "application/json"})
data = json.load(urllib.request.urlopen(req))
weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
days = sorted([d for w in weeks for d in w["contributionDays"]],
              key=lambda d: d["date"])[-DAYS:]

W, H = 800, 320
L, R, T, B = 60, 30, 75, 50
base, top = H - B, T
n = len(days)
mx = max(max(d["contributionCount"] for d in days), 4)
ymax = ((mx + 3) // 4) * 4

def X(i): return L + i * (W - L - R) / (n - 1)
def Y(v): return base - v / ymax * (base - top)

pts = [(X(i), Y(d["contributionCount"])) for i, d in enumerate(days)]

line = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
for i in range(1, n - 1):
    mxp = (pts[i][0] + pts[i + 1][0]) / 2
    myp = (pts[i][1] + pts[i + 1][1]) / 2
    line += f" Q{pts[i][0]:.1f},{pts[i][1]:.1f} {mxp:.1f},{myp:.1f}"
line += f" L{pts[-1][0]:.1f},{pts[-1][1]:.1f}"
area = line + f" L{pts[-1][0]:.1f},{base} L{pts[0][0]:.1f},{base} Z"

grid = ""
for k in range(5):
    v = ymax * k / 4
    y = Y(v)
    grid += f'<line x1="{L}" y1="{y:.1f}" x2="{W-R}" y2="{y:.1f}" stroke="#1E90FF" stroke-opacity="0.15"/>'
    grid += f'<text x="{L-12}" y="{y+4:.1f}" text-anchor="end" fill="#8FA8C8" font-size="12" font-family="Segoe UI,Arial,sans-serif">{v:g}</text>'

dots = ""
for i, d in enumerate(days):
    x, y = pts[i]
    delay = 0.3 + i * (2.7 / (n - 1))
    if d["contributionCount"] > 0:
        dots += f'<circle class="dt" style="animation-delay:{delay:.2f}s" cx="{x:.1f}" cy="{y:.1f}" r="5" fill="#FFFFFF" stroke="#00BFFF" stroke-width="2"/>'
    else:
        dots += f'<circle class="dt" style="animation-delay:{delay:.2f}s" cx="{x:.1f}" cy="{y:.1f}" r="2.5" fill="#1E90FF" fill-opacity="0.7"/>'
    if i % 3 == 0 or i == n - 1:
        day = int(d["date"][-2:])
        dots += f'<text x="{x:.1f}" y="{base+24}" text-anchor="middle" fill="#8FA8C8" font-size="12" font-family="Segoe UI,Arial,sans-serif">{day}</text>'

style = """<style>
.ln{stroke-dasharray:1;stroke-dashoffset:1;animation:draw 3s ease-out forwards}
.ar{opacity:0;animation:fade 1.5s ease-out 1.5s forwards}
.dt{opacity:0;animation:fade .4s ease-out forwards}
@keyframes draw{to{stroke-dashoffset:0}}
@keyframes fade{to{opacity:1}}
</style>"""

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
{style}
<defs>
<linearGradient id="fill" x1="0" y1="0" x2="0" y2="1">
<stop offset="0%" stop-color="#1E90FF" stop-opacity="0.55"/>
<stop offset="100%" stop-color="#1E90FF" stop-opacity="0.02"/>
</linearGradient>
<filter id="glow" x="-10%" y="-10%" width="120%" height="120%">
<feGaussianBlur stdDeviation="4" result="b"/>
<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
</defs>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="#0A0F1F" stroke="#1E90FF" stroke-opacity="0.6" stroke-width="1.5"/>
<text x="{W/2}" y="42" text-anchor="middle" fill="#00BFFF" font-size="22" font-weight="bold" font-family="Segoe UI,Arial,sans-serif">Contribution Graph</text>
{grid}
<path class="ar" d="{area}" fill="url(#fill)"/>
<path class="ln" pathLength="1" d="{line}" fill="none" stroke="#00BFFF" stroke-width="3" stroke-linejoin="round" filter="url(#glow)"/>
{dots}
</svg>'''

with open("contribution-graph.svg", "w", encoding="utf-8") as f:
    f.write(svg)
