#!/usr/bin/env python3
"""Builds animated 'contribution-square' SVGs for a GitHub profile README.
Usage:  GH_USER=you GH_TOKEN=xxx python generate.py        (live data)
        python generate.py --demo                          (fake data, offline)
"""
import io, json, math, os, random, sys, urllib.request
from datetime import date, timedelta

# ---------- EDIT THESE ----------
NAME     = os.environ.get("DISPLAY_NAME", "Vedant Sakpal")          # blank = use GitHub name/login
TAGLINE  = "Full stack & AI/ML developer · Mumbai, India"   # shown under the pixel name
# --------------------------------
PROJECTS = [
    dict(name="MemoryMind-AI", desc="RAG-based system with multiple features that help individuals remember", tech="Python · RAG · React", link="github.com/VedantaSakpal/Memorymind-Ai"),
    dict(name="Food Delivery Time Prediction", desc="Predicts delivery time from factors like distance, traffic and weather", tech="FastAPI · ML · React · Supabase", link="github.com/VedantaSakpal/Delivery-Time-Prediction"),
]

TIMELINE = [
    ("2024", "I have successfully completed the Generative AI Training Program conducted by KonectU"),
    ("2025", "Participate in Agentic AI VIT Campus "),
    ("2026", "Certified: Machine Learning Specialization (Simplilearn)"),
    ("2027", "B.Tech in Computer Engineering, VIT , Mumbai"),
]

STACK = {
    "languages":   ["Python", "JavaScript", "TypeScript", "C++", "SQL"],
    "frontend":    ["React", "Next.js", "Tailwind CSS", "Three.js", "HTML/CSS"],
    "backend":     ["Node.js", "Express", "FastAPI", "REST APIs"],
    "ai / ml":     ["PyTorch", "TensorFlow", "scikit-learn", "OpenCV", "LLMs","RAG","Numpy","Pandas"],
    "database":    ["PostgreSQL", "MongoDB", "Redis","Supabase"],
    "tools & ide": ["Git", "GitHub", "VS Code", "Docker", "Postman", "Linux"],
}
_raw = """A 0E 11 11 1F 11 11 11|B 1E 11 11 1E 11 11 1E|C 0E 11 10 10 10 11 0E|D 1E 11 11 11 11 11 1E|E 1F 10 10 1E 10 10 1F|F 1F 10 10 1E 10 10 10|G 0E 11 10 17 11 11 0F|H 11 11 11 1F 11 11 11|I 0E 04 04 04 04 04 0E|J 07 02 02 02 02 12 0C|K 11 12 14 18 14 12 11|L 10 10 10 10 10 10 1F|M 11 1B 15 15 11 11 11|N 11 19 15 13 11 11 11|O 0E 11 11 11 11 11 0E|P 1E 11 11 1E 10 10 10|Q 0E 11 11 11 15 12 0D|R 1E 11 11 1E 14 12 11|S 0F 10 10 0E 01 01 1E|T 1F 04 04 04 04 04 04|U 11 11 11 11 11 11 0E|V 11 11 11 11 11 0A 04|W 11 11 11 15 15 1B 11|X 11 11 0A 04 0A 11 11|Y 11 11 0A 04 04 04 04|Z 1F 01 02 04 08 10 1F|0 0E 11 13 15 19 11 0E|1 04 0C 04 04 04 04 0E|2 0E 11 01 02 04 08 1F|3 1F 02 04 02 01 11 0E|4 02 06 0A 12 1F 02 02|5 1F 10 1E 01 01 11 0E|6 06 08 10 1E 11 11 0E|7 1F 01 02 04 08 08 08|8 0E 11 11 0E 11 11 0E|9 0E 11 11 0F 01 02 0C|_ 00 00 00 00 00 00 1F|- 00 00 00 0E 00 00 00"""
FONT = {e[0]: [int(h, 16) for h in e[2:].split()] for e in _raw.split("|")}
FONT[" "] = [0]*7

THEMES = {
 "dark":  dict(mode="dark", ramp=["#2a1214","#6b1519","#a31d22","#d9272e","#ff4d55"], empty="#161b22", text="#c9d1d9", dim="#8b949e", accent="#ff4d55"),
 "light": dict(mode="light", ramp=["#f6d5d6","#ec9ea1","#dc5a60","#c0272d","#8f161b"], empty="#ebedf0", text="#24292f", dim="#57606a", accent="#c0272d"),
}
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
CSS = ("<style>.p,.t{opacity:0;animation:cyc 14s infinite}"
       "@keyframes cyc{0%{opacity:0}6%{opacity:1}82%{opacity:1}92%{opacity:0}100%{opacity:0}}"
       f".t{{font-family:{MONO}}}</style>")

def sq(x, y, s, fill, d):
    return f'<rect class="p" x="{x:.1f}" y="{y:.1f}" width="{s}" height="{s}" rx="1" fill="{fill}" style="animation-delay:{d:.2f}s"/>'

def txt(x, y, s, fill, size, d=0.4, anchor="start", weight="normal"):
    s = s.replace("&", "&amp;").replace("<", "&lt;")
    return (f'<text class="t" x="{x}" y="{y}" fill="{fill}" font-size="{size}" text-anchor="{anchor}" '
            f'font-weight="{weight}" style="animation-delay:{d:.2f}s">{s}</text>')

def svg(w, h, body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{CSS}{body}</svg>'

# ---------------- data ----------------
def gql(user, token):
    q = """query($u:String!){user(login:$u){name avatarUrl
      repositories(ownerAffiliation:OWNER,isFork:false,first:100){totalCount nodes{stargazerCount
        languages(first:5,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}
      contributionsCollection{totalCommitContributions totalPullRequestContributions totalIssueContributions
        contributionCalendar{weeks{contributionDays{contributionCount date}}}}}}"""
    req = urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps({"query": q, "variables": {"u": user}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-gen"})
    res = json.load(urllib.request.urlopen(req))
    if not res.get("data") or not res["data"].get("user"):
        raise RuntimeError("GraphQL said: " + json.dumps(res.get("errors", res))[:400])
    return res["data"]["user"]

def live(user, token):
    u = gql(user, token)
    cc = u["contributionsCollection"]
    langs = {}
    for r in u["repositories"]["nodes"]:
        for e in r["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    days = [d for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    avatar = urllib.request.urlopen(urllib.request.Request(u["avatarUrl"] + "&s=200", headers={"User-Agent": "profile-gen"})).read()
    return dict(name=u["name"] or user, avatar=avatar, days=days, langs=langs,
        metrics=[("commits", cc["totalCommitContributions"]), ("PRs", cc["totalPullRequestContributions"]),
                 ("issues", cc["totalIssueContributions"]),
                 ("stars", sum(r["stargazerCount"] for r in u["repositories"]["nodes"])),
                 ("repos", u["repositories"]["totalCount"])])

import re
def _get(url, token=None, accept="application/vnd.github+json", raw=False):
    h = {"User-Agent": "profile-gen", "Accept": accept}
    if token: h["Authorization"] = f"Bearer {token}"
    r = urllib.request.urlopen(urllib.request.Request(url, headers=h)).read()
    return r.decode() if raw else json.loads(r)

def parse_calendar(html):
    tips = {m.group(1): m.group(2) for m in re.finditer(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>\s*([^<]*?)\s*</tool-tip>', html)}
    days = []
    for td in re.finditer(r'<td\b[^>]*data-date="[^"]*"[^>]*>', html):
        tag = td.group(0)
        d = re.search(r'data-date="([^"]+)"', tag).group(1)
        i = re.search(r'\bid="([^"]+)"', tag)
        m = re.match(r"(\d+) contribution", tips.get(i.group(1), "")) if i else None
        days.append(dict(date=d, contributionCount=int(m.group(1)) if m else 0))
    return sorted(days, key=lambda x: x["date"])

def live_rest(user, token):
    """Fallback that needs no special token permissions: REST API + the public contributions page."""
    u = _get(f"https://api.github.com/users/{user}", token)
    repos = [r for r in _get(f"https://api.github.com/users/{user}/repos?per_page=100&type=owner&sort=pushed", token) if not r["fork"]]
    langs = {}
    for r in repos[:40]:
        try:
            for k, v in _get(r["languages_url"], token).items(): langs[k] = langs.get(k, 0) + v
        except Exception: pass
    def count(path, q):
        try: return _get(f"https://api.github.com/search/{path}?q={q}&per_page=1", token)["total_count"]
        except Exception: return 0
    days = parse_calendar(_get(f"https://github.com/users/{user}/contributions", token, "text/html", raw=True))
    if not days: raise RuntimeError("could not read the contributions calendar")
    try: avatar = urllib.request.urlopen(urllib.request.Request(u["avatar_url"] + "&s=200", headers={"User-Agent": "profile-gen"})).read()
    except Exception: avatar = None
    return dict(name=u.get("name") or user, avatar=avatar, days=days, langs=langs,
        metrics=[("commits", count("commits", f"author:{user}")), ("PRs", count("issues", f"author:{user}+type:pr")),
                 ("issues", count("issues", f"author:{user}+type:issue")),
                 ("stars", sum(r["stargazers_count"] for r in repos)), ("repos", u["public_repos"])])

def get_data(user, token):
    try:
        return live(user, token)
    except Exception as e:
        print("GraphQL failed, using REST fallback ->", e)
        return live_rest(user, token)

def demo():
    random.seed(7)
    start = date.today() - timedelta(days=370)
    days = [dict(date=str(start + timedelta(i)), contributionCount=max(0, int(random.gauss(2, 3)))) for i in range(371)]
    return dict(name="Your Name", avatar=None, days=days,
        langs={"TypeScript": 520, "JavaScript": 380, "Python": 260, "CSS": 120, "HTML": 90, "Shell": 30},
        metrics=[("commits", 1870), ("PRs", 64), ("issues", 23), ("stars", 312), ("repos", 24)])

def streaks(days):
    cur = best = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0
        best = max(best, run)
    for d in reversed(days):
        if d["contributionCount"]: cur += 1
        elif d is days[-1]: continue          # today not over yet
        else: break
    return cur, best

# ---------------- renderers ----------------
def face_tones(avatar, n=64):
    """grid of brightness 0..1 per cell (0=dark, 1=light), None where it is plain background"""
    from PIL import Image, ImageFilter
    if avatar:
        im = Image.open(io.BytesIO(avatar)).convert("L")
    else:
        im = Image.new("L", (n, n))
        im.putdata([int(255 * max(0, 1 - math.hypot(x - n/2, y - n/2) / (n/2))) for y in range(n) for x in range(n)])
    w, h = im.size; m = min(w, h)
    im = im.crop(((w-m)//2, (h-m)//2, (w+m)//2, (h+m)//2)).resize((n, n), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=170, threshold=2))   # make eyes, brows, mouth pop
    px = [[im.getpixel((x, y)) for x in range(n)] for y in range(n)]
    corners = sorted(px[0][:4] + px[0][-4:] + px[1][:4] + px[1][-4:])
    bg = corners[len(corners)//2]
    light_bg = bg > 128
    keep = lambda v: (v < bg - 26) if light_bg else (v > bg + 26)   # drop the plain background
    # stretch contrast over the skin tones (not the hair), so eyes, brows and mouth stand out
    skin = sorted(v for r in px for v in r if keep(v) and (v > 70 if light_bg else v < 185))
    if len(skin) < 10: return [[None]*n for _ in range(n)]
    k = len(skin)
    lo, hi = skin[k//30], skin[-k//30 - 1]
    st = lambda v: min(1.0, max(0.0, (v - lo) / max(1, hi - lo)))
    return [[((0.7 * st(v) + 0.3 * min(1.0, v / 255)) if keep(v) else None) for v in r] for r in px]

def mix(ramp, pos):
    pos = max(0.0, min(4.0, pos)); i = min(3, int(pos)); f = pos - i
    a, b = ramp[i], ramp[i+1]
    c = lambda h, k: int(h[1+2*k:3+2*k], 16)
    return "#%02x%02x%02x" % tuple(round(c(a, k) + (c(b, k) - c(a, k)) * f) for k in range(3))

def header(data, t, name):
    c = 4; out = []
    for y, row in enumerate(face_tones(data["avatar"])):
        for x, f in enumerate(row):
            if f is None: continue
            # dark page: bright skin = bright red.  light page: dark features = dark red (like the photo)
            pos = 1 + (f ** 0.6) * 3 if t["mode"] == "dark" else 4 * (1 - f) ** 0.8
            out.append(sq(14 + x*c, 10 + y*c, c-1, mix(t["ramp"], pos), (x+y)*0.03))
    text = name.upper()[:16]
    cs = min(12, int(610 / (max(1, len(text)) * 6)))
    tx, ty = 250, 40
    for i, ch in enumerate(text):
        for r, bits in enumerate(FONT.get(ch, FONT[" "])):
            for b in range(5):
                if bits >> (4-b) & 1:
                    X = tx + (i*6 + b) * cs
                    out.append(sq(X, ty + r*cs, cs-2, t["accent"], 0.5 + (X-tx)/500))
    out.append(txt(250, ty + 7*cs + 36, TAGLINE, t["text"], 15, 1.6))
    out.append(txt(250, ty + 7*cs + 62, "$ git log --oneline --graph", t["dim"], 13, 2.0))
    return svg(900, 276, "".join(out))

def stats(data, t):
    out = []; ramp = t["ramp"]
    out.append(txt(14, 22, "## stats", t["accent"], 14, 0.2, weight="bold"))
    mx = max(v for _, v in data["metrics"]) or 1
    for i, (label, v) in enumerate(data["metrics"]):
        x = 20 + i*70
        n = max(1, round(14 * math.log1p(v) / math.log1p(mx))) if v else 0
        for k in range(n):
            out.append(sq(x, 205 - k*12, 11, ramp[min(4, 1 + k*4//14)], i*0.25 + k*0.04))
        out.append(txt(x, 205 - max(n-1,0)*12 - 8, f"{v:,}", t["text"], 13, i*0.25 + 0.6, weight="bold"))
        out.append(txt(x, 226, label, t["dim"], 11, i*0.25 + 0.3))
    # languages
    out.append(txt(470, 22, "## languages", t["accent"], 14, 0.2, weight="bold"))
    tot = sum(data["langs"].values()) or 1
    ranked = sorted(data["langs"].items(), key=lambda kv: -kv[1])
    cells, ranks = [], []
    for r, (nm, sz) in enumerate(ranked):
        cells += [r] * round(100 * sz / tot)
    cells = (cells + [len(ranked)] * 100)[:100]
    col = lambda r: ramp[max(0, 4 - r)] if r < 5 else ramp[0]
    for idx, r in enumerate(cells):
        cx, cy = idx // 10, idx % 10
        out.append(sq(470 + cx*17, 40 + cy*17, 15, col(r), cx*0.1 + cy*0.03))
    for r, (nm, sz) in enumerate(ranked[:6]):
        y = 56 + r*24
        out.append(sq(670, y-11, 11, col(r), 0.5 + r*0.15))
        out.append(txt(690, y, f"{nm}  {100*sz/tot:.1f}%", t["text"], 13, 0.6 + r*0.15))
    return svg(900, 250, "".join(out))

def calendar(data, t):
    days = data["days"][-371:]
    cur, best = streaks(days)
    total = sum(d["contributionCount"] for d in days)
    out = [txt(14, 22, "## streak", t["accent"], 14, 0.2, weight="bold"),
           txt(886, 22, f"current {cur}d   longest {best}d   {total:,} contributions / year", t["dim"], 13, 0.5, "end")]
    mx = max(d["contributionCount"] for d in days) or 1
    first = date.fromisoformat(days[0]["date"]).weekday()   # Mon=0
    off = (first + 1) % 7                                    # grid starts on Sunday
    for i, d in enumerate(days):
        wk, dow = (i + off) // 7, (i + off) % 7
        c = d["contributionCount"]
        fill = t["empty"] if not c else t["ramp"][min(4, 1 + int(3.99 * c / mx))]
        out.append(sq(14 + wk*16.5, 40 + dow*16.5, 13, fill, wk*0.06))
    return svg(900, 170, "".join(out))

def stack(data, t):
    out = [txt(14, 22, "## stack", t["accent"], 14, 0.2, weight="bold")]
    y, d = 44, 0.3
    for cat, items in STACK.items():
        out.append(txt(14, y + 17, cat, t["accent"], 13, d))
        x = 150
        for it in items:
            w = round(len(it) * 7.9 + 22)
            if x + w > 886: x, y = 150, y + 34
            out.append(f'<rect class="p" x="{x}" y="{y}" width="{w}" height="26" rx="5" fill="{t["empty"]}" '
                       f'stroke="{t["ramp"][3]}" stroke-width="1" style="animation-delay:{d:.2f}s"/>')
            out.append(txt(x + 11, y + 17, it, t["text"], 13, d + 0.1))
            x += w + 8; d += 0.08
        y += 42
    return svg(900, y + 4, "".join(out))

def projects(data, t):
    import textwrap
    out = [txt(14, 22, "## featured projects", t["accent"], 14, 0.2, weight="bold")]
    for i, pr in enumerate(PROJECTS[:4]):
        x, y = 14 + (i % 2) * 438, 38 + (i // 2) * 128
        d = 0.3 + i * 0.35
        out.append(f'<rect class="p" x="{x}" y="{y}" width="424" height="114" rx="8" fill="{t["empty"]}" '
                   f'stroke="{t["ramp"][3]}" stroke-width="1" style="animation-delay:{d:.2f}s"/>')
        out.append(sq(x + 14, y + 16, 9, t["accent"], d + 0.1))
        out.append(txt(x + 32, y + 26, pr.get("name", ""), t["accent"], 15, d + 0.15, weight="bold"))
        for k, line in enumerate(textwrap.wrap(pr.get("desc", ""), 50)[:2]):
            out.append(txt(x + 14, y + 52 + k * 18, line, t["text"], 13, d + 0.25))
        if pr.get("result"):
            out.append(txt(x + 14, y + 90, pr["result"], t["accent"], 13, d + 0.3))
        out.append(txt(x + 14, y + 104, pr.get("tech", ""), t["dim"], 12, d + 0.35))
    return svg(900, 38 + 128 * ((len(PROJECTS[:4]) + 1) // 2), "".join(out))
    
def timeline(data, t):
    out = [txt(14, 22, "## experience & education", t["accent"], 14, 0.2, weight="bold")]
    hashes = ["8c7cb47", "560c3c6", "d9ce4db", "52965e8", "a41f9d2", "7be30c1"]
    n = len(TIMELINE); top = 52
    out.append(f'<rect class="p" x="22" y="{top}" width="2" height="{(n-1)*34}" fill="{t["ramp"][2]}" style="animation-delay:0.3s"/>')
    for i, (yr, text) in enumerate(TIMELINE):
        y = top + i * 34; d = 0.4 + i * 0.3
        out.append(sq(18, y - 5, 10, t["accent"], d))
        out.append(txt(44, y + 4, hashes[i % len(hashes)], t["dim"], 13, d + 0.1))
        out.append(txt(126, y + 4, yr, t["accent"], 13, d + 0.15, weight="bold"))
        out.append(txt(176, y + 4, text, t["text"], 13, d + 0.2))
    return svg(900, top + (n - 1) * 34 + 24, "".join(out))    

if __name__ == "__main__":
    os.makedirs("assets", exist_ok=True)
    if "--demo" in sys.argv: data = demo()
    else: data = get_data(os.environ["GH_USER"], os.environ.get("GH_TOKEN"))
    if os.path.exists("avatar.jpg"): data["avatar"] = open("avatar.jpg", "rb").read()
    name = NAME or data["name"]
    for tn, t in THEMES.items():
     for fn, f in (("header", header), ("stack", stack), ("projects", projects), ("timeline", timeline), ("stats", stats), ("streak", calendar)):
            svg_text = f(data, t, name) if fn == "header" else f(data, t)
            open(f"assets/{fn}-{tn}.svg", "w").write(svg_text)
    print("wrote assets/*.svg")
