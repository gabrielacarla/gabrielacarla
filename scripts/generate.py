import json, os, random, sys, urllib.request
from collections import defaultdict
from pathlib import Path
from xml.sax.saxutils import escape

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
USER = ARGS[0] if ARGS else os.getenv("GITHUB_REPOSITORY_OWNER") or os.getenv("GITHUB_ACTOR") or "user"
TOKEN = os.getenv("GH_TOKEN") or os.getenv("GITHUB_TOKEN")
DEMO = "--demo" in sys.argv or not TOKEN
ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent / "assets"
ICONS = json.loads((ROOT / "icons.json").read_text()) if (ROOT / "icons.json").exists() else {}

FONT = "Arial,'Liberation Sans','Helvetica Neue',Helvetica,sans-serif"

ARIAL_W = {32:278,33:278,34:355,35:556,36:556,37:889,38:667,39:191,40:333,41:333,42:389,43:584,44:278,45:333,46:278,47:278,48:556,49:556,50:556,51:556,52:556,53:556,54:556,55:556,56:556,57:556,58:278,59:278,60:584,61:584,62:584,63:556,64:1015,65:667,66:667,67:722,68:722,69:667,70:611,71:778,72:722,73:278,74:500,75:667,76:556,77:833,78:722,79:778,80:667,81:778,82:722,83:667,84:611,85:722,86:667,87:944,88:667,89:667,90:611,91:278,92:278,93:278,94:469,95:556,96:333,97:556,98:556,99:500,100:556,101:556,102:278,103:556,104:556,105:222,106:222,107:500,108:222,109:833,110:556,111:556,112:556,113:556,114:333,115:500,116:278,117:556,118:500,119:722,120:500,121:500,122:500,123:334,124:260,125:334,126:584,183:333,199:722,224:556,225:556,226:556,227:556,231:500,233:556,234:556,237:278,243:556,244:556,245:556,250:556,252:556}

def tw(s, size):
    return sum(ARIAL_W.get(ord(c), 560) for c in s) * size / 1000

PALETTE = {
    "dark":  dict(c1="#1f2530", c2="#3b4454", c3="#7a869a", c4="#aab5c8", c5="#e9eef7"),
    "light": dict(c1="#e3e6ec", c2="#c3c9d4", c3="#6b7485", c4="#4d5565", c5="#1a1d24"),
}

STACKS = [
 ("Linguagens", [("JavaScript","javascript"),("TypeScript","typescript"),("Java","openjdk"),("Python","python"),("C","c"),("C#","csharp"),("PHP","php")]),
 ("Front-end", [("HTML","html5"),("CSS","css"),("SASS","sass"),("React","react"),("Next.js","nextdotjs"),("Vue.js","vuedotjs"),("AngularJS","angularjs"),("Tailwind CSS","tailwindcss"),("Bootstrap","bootstrap"),("jQuery","jquery")]),
 ("Back-end", [("Node.js","nodedotjs"),("NestJS","nestjs"),("Express","express"),("Spring Boot","springboot"),("Spring Data JPA","spring"),("Spring Security","spring"),("JDBC","lu:plug"),("Django","django"),("FastAPI","fastapi"),(".NET","dotnet")]),
 ("APIs, autenticação e mensageria", [("REST","lu:webhook"),("JWT","jsonwebtokens"),("Apache Kafka","apachekafka")]),
 ("Bancos de dados e BI", [("SQL","lu:database"),("PostgreSQL","postgresql"),("MySQL","mysql"),("SQL Server","microsoftsqlserver"),("MongoDB","mongodb"),("Redis","redis"),("Power BI","powerbi")]),
 ("Infra e deploy", [("Docker","docker"),("Kubernetes","kubernetes"),("CI/CD","lu:repeat"),("Linux","linux"),("Nginx","nginx"),("AWS","amazonaws"),("GCP","googlecloud"),("Vercel","vercel")]),
 ("Testes", [("Vitest","vitest"),("Playwright","playwright"),("Pytest","pytest"),("Postman","postman")]),
 ("Ferramentas", [("Git","git"),("GitHub","github"),("Maven","apachemaven"),("Webpack","webpack")]),
 ("Boas práticas", [("Clean Code","lu:sparkles"),("SOLID","lu:blocks")]),
 ("Metodologias e modelagem", [("Scrum","lu:refresh-cw"),("Kanban","lu:kanban"),("XP","lu:zap"),("UML","lu:boxes"),("BPMN","lu:workflow")]),
]

class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.layers = defaultdict(list)
        self.texts, self.blinks = [], []

    def px(self, x, y, cls, w, h=None):
        self.layers[cls].append(f"M{x:g} {y:g}h{w:g}v{(h or w):g}h-{w:g}z")

    def text(self, x, y, s, size, cls, anchor="start", weight=400, ls=0, tl=None):
        extra = f' textLength="{tl:g}" lengthAdjust="spacing"' if tl else ""
        self.texts.append(
            f'<text class="{cls}" x="{x:g}" y="{y:g}" font-size="{size}" font-weight="{weight}" '
            f'letter-spacing="{ls}" text-anchor="{anchor}"{extra}>{escape(s)}</text>')

    def dots(self, x, y, w, cls, step=8):
        for i in range(0, int(w), step):
            self.px(x + i, y, cls, 1)

    def star(self, cx, cy, u, kind, cls, center=None):
        pts = [(0, 0)]
        if kind in ("plus", "big"):
            pts += [(-1, 0), (1, 0), (0, -1), (0, 1)]
        if kind == "big":
            pts += [(-2, 0), (2, 0), (0, -2), (0, 2)]
        return "".join(f"M{cx+a*u:g} {cy+b*u:g}h{u:g}v{u:g}h-{u:g}z" for a, b in pts)

    def add_star(self, *a, **k):
        cls = a[4]
        self.layers[cls].append(self.star(*a, **k))

    def blink(self, cls, d, dur, delay):
        self.blinks.append(
            f'<path class="{cls}" style="animation:b {dur}s ease-in-out infinite;animation-delay:-{delay}s" d="{d}"/>')

    def wave(self, cls, d, col):
        self.blinks.append(
            f'<path class="{cls}" style="animation:w 8s ease-in-out infinite;animation-delay:-{col * 0.12:.2f}s" d="{d}"/>')

    def raw(self, s):
        self.texts.append(s)

    def render(self, theme):
        p = PALETTE[theme]
        css = "".join(f".{k}{{fill:{v}}}" for k, v in p.items())
        css += f"text{{font-family:{FONT}}}"
        css += f".st{{fill:none;stroke:{p['c4']};stroke-width:2;stroke-linecap:round;stroke-linejoin:round}}"
        css += "@keyframes w{0%,22%,100%{opacity:1}11%{opacity:.12}}"
        css += "@keyframes b{0%,100%{opacity:1}50%{opacity:.25}}"
        css += "@media (prefers-reduced-motion:reduce){path{animation:none!important}}"
        body = "".join(f'<path class="{c}" d="{"".join(ds)}"/>' for c, ds in sorted(self.layers.items()))
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}"><style>{css}</style>'
                f'<g>{body}{"".join(self.blinks)}</g>{"".join(self.texts)}</svg>')

def banner():
    W, H = 830, 180
    c = Canvas(W, H)
    rng = random.Random(USER)
    placed, mids = [], 0
    for _ in range(500):
        if len(placed) >= 44:
            break
        gx, gy = rng.randrange(8, W - 10, 2), rng.randrange(8, H - 10, 2)
        if any(abs(gx - x) < 40 and abs(gy - y) < 32 for x, y in placed):
            continue
        r = rng.random()
        if r < 0.60:   kind, u, cls = "dot", 2, rng.choice(["c1", "c2"])
        elif r < 0.86: kind, u, cls = "dot", 2, "c3"
        elif r < 0.97: kind, u, cls = "plus", 2, rng.choice(["c2", "c3"])
        elif mids < 2: kind, u, cls, mids = "plus", 3, "c4", mids + 1
        else: continue
        placed.append((gx, gy))
        d = c.star(gx, gy, u, kind, cls)
        if (kind == "plus" and rng.random() < 0.5) or rng.random() < 0.1:
            c.blink(cls, d, round(rng.uniform(3.5, 7), 1), round(rng.uniform(0, 7), 1))
        else:
            c.layers[cls].append(d)
    return c

QUERY = """query($login:String!){user(login:$login){
 followers{totalCount} pullRequests{totalCount} issues{totalCount}
 repositories(ownerAffiliations:OWNER,isFork:false,first:100,orderBy:{field:STARGAZERS,direction:DESC}){
  totalCount nodes{stargazerCount languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}
 contributionsCollection{totalCommitContributions
  contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}}}"""

def fetch():
    if DEMO:
        rng = random.Random(42)
        weeks = [[0 if rng.random() < .35 else int(rng.expovariate(1/4)) for _ in range(7)] for _ in range(53)]
        return dict(stars=1284, commits=842, prs=137, issues=64, repos=38, followers=219,
                    langs=[("Python", 41.2), ("TypeScript", 27.8), ("Rust", 14.1), ("Go", 9.6), ("Shell", 7.3)],
                    weeks=weeks, total=sum(map(sum, weeks)))
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        {"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json", "User-Agent": "profile-gen"})
    with urllib.request.urlopen(req) as r:
        d = json.load(r)
    if d.get("errors"):
        sys.exit(f"GraphQL error: {d['errors']}")
    u = d["data"]["user"]
    sizes = defaultdict(int)
    for repo in u["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            sizes[e["node"]["name"]] += e["size"]
    tot = sum(sizes.values()) or 1
    cc = u["contributionsCollection"]
    cal = cc["contributionCalendar"]
    return dict(
        stars=sum(r["stargazerCount"] for r in u["repositories"]["nodes"]),
        commits=cc["totalCommitContributions"], prs=u["pullRequests"]["totalCount"],
        issues=u["issues"]["totalCount"], repos=u["repositories"]["totalCount"],
        followers=u["followers"]["totalCount"], total=cal["totalContributions"],
        langs=[(k, v * 100 / tot) for k, v in sorted(sizes.items(), key=lambda x: -x[1])[:5]],
        weeks=[[x["contributionCount"] for x in w["contributionDays"]] for w in cal["weeks"]])

def fmt(n):
    return f"{n/1000:.1f}k".replace(".0k", "k") if n >= 10000 else f"{n:,}".replace(",", ".")

def stats(d):
    W, PAD = 830, 40
    c = Canvas(W, 400)

    items = [("estrelas", "stars", d["stars"]), ("commits (1y)", None, d["commits"]),
             ("pull requests", None, d["prs"]), ("issues", None, d["issues"]),
             ("repositórios", "repositories", d["repos"]), ("seguidores", "followers", d["followers"])]
    widths = [14 + max(tw(lab, 12), tw(en or "", 11), tw(fmt(val), 28)) for lab, en, val in items]
    gap = ((W - PAD * 2) - sum(widths)) / (len(items) + 1)
    x = PAD + gap
    for i, (lab, en, val) in enumerate(items):
        tx = x + 14
        c.add_star(round(x) + 2, 16, 2, "plus", "c3")
        c.text(tx, 22, lab, 12, "c3")
        if en:
            c.text(tx, 37, en, 11, "c3")
        c.text(tx - 1, 72, fmt(val), 28, "c5", weight=300)
        x += widths[i] + gap

    y = 124
    BX = PAD + 130
    N = int((W - PAD - 56 - BX) // 10)
    for i, (lang, pct) in enumerate(d["langs"]):
        ry = y + i * 22
        c.text(PAD, ry + 9, lang, 12, "c4")
        filled = max(1, round(pct / 100 * N))
        for s_ in range(N):
            c.px(BX + s_ * 10, ry + 3, "c4" if s_ < filled else "c1", 4)
        c.text(W - PAD, ry + 9, f"{pct:.1f}%", 12, "c3", anchor="end")

    sy = 266
    c.text(PAD, sy, "céu de contribuições · contribution sky", 12, "c3")
    lit = f"{d['total']} estrelas acesas · stars lit"
    c.text(W - PAD, sy, lit, 12, "c3", anchor="end")
    vals = sorted(n for w in d["weeks"] for n in w if n)
    VSTEP, gy = 15, sy + 18
    nw = len(d["weeks"])
    first, last = PAD + 2, W - PAD - 4
    hstep = (last - first) / max(1, nw - 1)
    def level(n):
        return 0 if n == 0 else 1 + min(3, vals.index(n) * 4 // len(vals))
    waves = defaultdict(str)
    for wi, week in enumerate(d["weeks"]):
        for di, n in enumerate(week):
            lv, cx, cy = level(n), round(first + wi * hstep), gy + di * VSTEP + 4
            if lv == 0:   c.px(cx, cy, "c1", 2)
            elif lv == 1: c.px(cx, cy, "c2", 2)
            elif lv == 2: c.px(cx, cy, "c3", 2)
            elif lv == 3: waves[(wi, "c3")] += c.star(cx, cy, 2, "plus", "c3")
            else:         waves[(wi, "c4")] += c.star(cx, cy, 2, "plus", "c4")
    for (wi, cls), dd in sorted(waves.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        c.wave(cls, dd, wi)
    c.h = gy + 7 * VSTEP + 8
    return c

def stacks():
    W, PAD, H, GAP, SEP, SZ = 830, 4, 26, 8, 26, 12
    c = Canvas(W, 10)
    items = [(n, sl, gi) for gi, (_, lst) in enumerate(STACKS) for n, sl in lst]
    rows, cur, curw, prev = [], [], 0, None
    for name, slug, gi in items:
        w = round(10 + 12 + 6 + tw(name, SZ) + 11)
        gap = 0 if not cur else (SEP if gi != prev else GAP)
        if cur and curw + gap + w > W - PAD * 2:
            rows.append((cur, curw)); cur, curw, gap = [], 0, 0
        cur.append((name, slug, w, gap, gi != prev and bool(cur)))
        curw += gap + w
        prev = gi
    rows.append((cur, curw))

    y = 6
    for row, rw in rows:
        x = (W - rw) / 2
        for name, slug, w, gap, is_sep in row:
            if is_sep:
                c.add_star(round(x + gap / 2 - 1), y + H // 2 - 1, 2, "plus", "c2")
            x += gap
            xi = round(x)
            c.px(xi + 1, y, "c2", w - 2, 1); c.px(xi + 1, y + H - 1, "c2", w - 2, 1)
            c.px(xi, y + 1, "c2", 1, H - 2); c.px(xi + w - 1, y + 1, "c2", 1, H - 2)
            ix, iy = xi + 10, y + (H - 12) // 2
            ic = ICONS.get(slug)
            if isinstance(ic, dict):
                c.raw(f'<g class="st" transform="translate({ix} {iy}) scale(0.5)">{ic["x"]}</g>')
            elif ic:
                c.raw(f'<path class="c4" transform="translate({ix} {iy}) scale(0.5)" d="{ic}"/>')
            else:
                c.add_star(ix + 4, iy + 4, 2, "plus", "c3")
            c.text(xi + 10 + 12 + 6, y + H // 2 + 4, name, SZ, "c4", tl=round(tw(name, SZ), 1))
            x += w
        y += H + 10
    c.h = y - 4
    return c

def divider():
    W, H = 830, 56
    c = Canvas(W, H)
    n = 94
    for i in range(n):
        c.px(round(40 + i * (W - 40 - 2 - 40) / (n - 1)), H // 2, "c1", 2)
    return c

def interest():
    W, H, CX = 830, 132, 415
    c = Canvas(W, H)
    rng = random.Random(USER + "-interest")

    label = "interesse atual · current interest"
    lw = tw(label, 12)
    lx = round(CX - lw / 2)
    c.text(lx, 28, label, 12, "c3", tl=round(lw, 1))

    T = 11.0
    def line(text, size, cls, base, t0, t1, cur_vis):
        w = tw(text, size)
        xs = round(CX - w / 2)
        n = len(text)
        pre = [tw(text[:i], size) for i in range(n + 1)]
        kt = [0] + [(t0 + i * (t1 - t0) / n) / T for i in range(n + 1)] + [10.0 / T]
        wv = [0] + pre + [0]
        cid = f"k{base}"
        fmtl = lambda xs_: ";".join(f"{v:.2f}" for v in xs_)
        ks = ";".join(f"{k:.4f}" for k in kt)
        c.raw(f'<clipPath id="{cid}"><rect x="{xs}" y="{base - size}" width="{w + 6:.1f}" height="{size * 1.35:.1f}">'
              f'<animate attributeName="width" calcMode="discrete" dur="{T:g}s" repeatCount="indefinite" '
              f'keyTimes="{ks}" values="{fmtl([v + 6 if i_ == n + 1 else v for i_, v in enumerate(wv)])}"/></rect></clipPath>')
        c.raw(f'<g clip-path="url(#{cid})"><text class="{cls}" x="{xs}" y="{base}" font-size="{size}" font-weight="300" textLength="{w:.1f}" lengthAdjust="spacing">{escape(text)}</text></g>')
        a, b = cur_vis
        first = (a == 0)
        v1, v2 = ("1", "0") if first else ("0", "1")
        sw = b if first else a
        vis = (f'<animate attributeName="opacity" calcMode="discrete" dur="{T:g}s" repeatCount="indefinite" '
               f'keyTimes="0;{sw / T:.4f};{10.0 / T:.4f}" values="{v1};{v2};{v1}"/>')
        ch = round(size * 0.85)
        c.raw(f'<g opacity="0">{vis}<rect class="c5" x="{xs + 1}" y="{base - ch}" width="2" height="{ch}" opacity="0">'
              f'<animate attributeName="x" calcMode="discrete" dur="{T:g}s" repeatCount="indefinite" keyTimes="{ks}" '
              f'values="{fmtl([xs + 1 + v for v in wv])}"/>'
              f'<animate attributeName="opacity" calcMode="discrete" dur="1s" repeatCount="indefinite" keyTimes="0;0.5" values="1;0"/>'
              f'</rect></g>')

    line("cibersegurança", 32, "c5", 68, 0.4, 2.4, (0.0, 2.9))
    line("cybersecurity", 18, "c4", 100, 2.9, 4.7, (2.9, 10.0))

    placed = []
    for _ in range(400):
        if len(placed) >= 8: break
        gx, gy = rng.randrange(8, 150, 2), rng.randrange(10, H - 40, 2)
        if any(abs(gx - x) < 30 and abs(gy - y) < 26 for x, y in placed): continue
        placed.append((gx, gy))
        r = rng.random()
        kind, cls = ("plus", rng.choice(["c2", "c3"])) if r > 0.78 else ("dot", rng.choice(["c1", "c2", "c3"]))
        animated = kind == "plus" or rng.random() < 0.3
        for px in (gx, W - gx - 2):
            d_ = c.star(px, gy, 2, kind, cls)
            if animated:
                c.blink(cls, d_, round(rng.uniform(3.5, 7), 1), round(rng.uniform(0, 7), 1))
            else:
                c.layers[cls].append(d_)
    return c

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    data = fetch()
    for name, canvas in (("banner", banner()), ("interest", interest()), ("stats", stats(data)), ("stacks", stacks()), ("divider", divider())):
        for theme in PALETTE:
            (OUT / f"{name}-{theme}.svg").write_text(canvas.render(theme), encoding="utf-8")
    print(f"ok → {OUT} ({'demo' if DEMO else USER})")