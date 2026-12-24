"""Draws the activity card (light and dark) from the GitHub API. Standard library only."""
import datetime as dt, json, os, pathlib, urllib.request
USER = os.environ.get("PROFILE_USER", "rumeysabasaran")
QUERY = """query($u:String!){user(login:$u){
 contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount weekday}}}}}}"""
req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": QUERY, "variables": {"u": USER}}).encode(),
    {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"], "User-Agent": "profile-readme"})
with urllib.request.urlopen(req, timeout=30) as r:
    body = json.load(r)
if body.get("errors"):
    raise SystemExit(body["errors"])
user = body["data"]["user"]
cal = user["contributionsCollection"]["contributionCalendar"]
weeks = [w["contributionDays"] for w in cal["weeks"]]
days = [d for w in weeks for d in w]
active = sum(d["contributionCount"] > 0 for d in days)
best = run = 0
for d in days:
    run = run + 1 if d["contributionCount"] else 0
    best = max(best, run)
THEMES = {"light": ("#ffffff", "#d0d7de", "#1f2328", "#59636e", "#ebeef1", ["#b5e3dc", "#63c2b5", "#1f9488", "#0b5f58"]),
          "dark": ("#0d1117", "#30363d", "#e6edf3", "#9198a1", "#1b222b", ["#12423f", "#17706a", "#23a598", "#5eead4"])}
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
def card(bg, border, ink, muted, empty, ramp):
    o = ""
    def t(x, y, s, size=13, fill=ink, weight=400, anchor="start"):
        return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}">{s}</text>'
    for i, (n, label) in enumerate([(cal["totalContributions"], "contributions in the last year"), (active, "active days"), (best, "days, longest streak")]):
        x = [28, 330, 520][i]
        o += t(x, 54, n, 32, ink, 600) + t(x, 76, label, 13, muted)
    step, x0, y0, month, last = 15.1, 28, 122, None, -9
    for i, w in enumerate(weeks):
        m = w[0]["date"][5:7]
        if m != month and i - last > 2 and i < len(weeks) - 1:
            o += t(round(x0 + i * step, 1), 112, dt.date.fromisoformat(w[0]["date"]).strftime("%b"), 11, muted); last = i
        month = m
        for d in w:
            c = d["contributionCount"]
            col = empty if not c else ramp[0 if c < 2 else 1 if c < 4 else 2 if c < 8 else 3]
            o += f'<rect x="{x0 + i * step:.1f}" y="{y0 + d["weekday"] * step:.1f}" width="12" height="12" rx="2.5" fill="{col}"/>'
    label = f'{cal["totalContributions"]} contributions in the last year, {active} active days, longest streak {best} days'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 856 248" role="img" aria-label="{label}"><rect x=".5" y=".5" width="855" height="247" rx="10" fill="{bg}" stroke="{border}"/><g font-family="{FONT}">{o}</g></svg>'
out = pathlib.Path(__file__).resolve().parent.parent / "assets"
for name, theme in THEMES.items():
    (out / f"activity-{name}.svg").write_text(card(*theme), encoding="utf-8")
print(cal["totalContributions"], active, best)
