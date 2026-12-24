import base64, json, math, os, random, re, urllib.request
from html import escape

USER = "xuzong08"
ICONS = {"JavaScript": "javascript", "TypeScript": "typescript", "Python": "python", "HTML": "html5", "CSS": "css3",
         "C": "c", "C++": "cplusplus", "Java": "java", "Lua": "lua", "Shell": "bash"}
COLORS = ["#3fb950", "#58a6ff", "#d29922", "#bc8cff", "#f778ba"]

def get(url):
    headers = {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"]} if os.getenv("GITHUB_TOKEN") else {}
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
        return json.load(r)

def commits(repo):
    url = repo["url"] + "/commits?per_page=1"
    headers = {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"]} if os.getenv("GITHUB_TOKEN") else {}
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
        last = re.search(r'[?&]page=(\d+)>; rel="last"', r.headers.get("Link", ""))
        return int(last.group(1)) if last else len(json.load(r))

def icon(name):
    slug = ICONS.get(name)
    if not slug:
        return None
    url = f"https://raw.githubusercontent.com/devicons/devicon/v2.16.0/icons/{slug}/{slug}-original.svg"
    with urllib.request.urlopen(url, timeout=30) as r:  # MIT-licensed icon set
        return "data:image/svg+xml;base64," + base64.b64encode(r.read()).decode()

def render(repos, langs, still=False):
    total = sum(langs.values()) or 1
    top = sorted(langs.items(), key=lambda kv: -kv[1])[:4]
    cx, cy = 400, 310
    rnd = random.Random(8)  # fixed seed: sky stays the same between runs
    ease = 'calcMode="spline" keySplines=".4 0 .6 1;.4 0 .6 1" repeatCount="indefinite"'
    out = [f'<circle cx="{rnd.randrange(10,790)}" cy="{rnd.randrange(10,540)}" r="{rnd.choice([.6,.9,1.3])}" fill="#fff" opacity=".3">'
           f'<animate attributeName="opacity" values=".2;.8;.2" dur="{rnd.uniform(3,7):.1f}s" {ease}/></circle>' for _ in range(140)]

    def text(x, y, s, size=13, color="#c9d1d9", anchor="middle"):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}">{escape(s)}</text>')

    orbits = [(140, 85, 16), (205, 115, 24), (270, 145, 34), (340, 175, 46)]  # rx, ry, seconds
    for rx, ry, _ in orbits[:len(top)]:
        out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="#58a6ff" stroke-opacity=".25" stroke-dasharray="3 7"/>')

    out.append(f'<circle cx="{cx}" cy="{cy}" r="34" fill="#f85149" opacity=".2"><animate attributeName="r" values="28;40;28" dur="4s" {ease}/></circle>'
               f'<circle cx="{cx}" cy="{cy}" r="14" fill="#ff7b54"/>')
    text(cx, cy + 56, "ANTARES", 16, "#ff7b54")

    # project comets: fly down-left, tail trails behind
    out.append('<linearGradient id="tail" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="90" y2="-24"><stop offset="0" stop-color="#9be7ff"/><stop offset="1" stop-color="#9be7ff" stop-opacity="0"/></linearGradient>')
    lanes = [(900, 130, -200, 423), (1000, 270, -200, 590), (880, 40, -220, 333), (1060, 330, -160, 655), (960, 190, -200, 499)]
    for i, r in enumerate(repos[:5]):
        x1, y1, x2, y2 = lanes[i]
        secs, phase = 14 + 3 * i, [.3, .55, .72, .4, .85][i]
        if still:
            out.append(f'<g transform="translate({x1+(x2-x1)*phase:.0f} {y1+(y2-y1)*phase:.0f})">')
        else:
            out.append(f'<g><animateMotion dur="{secs}s" begin="-{secs*phase:.1f}s" repeatCount="indefinite" path="M{x1} {y1}L{x2} {y2}"/>')
        out.append('<path d="M-3 -5L90 -24L3 5Z" fill="url(#tail)"/><circle r="6" fill="#fff"/>')
        text(-10, 4, r["name"][:28], 12, "#9be7ff", "end")
        out.append('</g>')

    # language planets
    for i, (name, size) in enumerate(top):
        rx, ry, secs = orbits[i]
        phase = [.55, .9, .3, .08][i]
        path = f"M{cx+rx} {cy}A{rx} {ry} 0 1 1 {cx-rx} {cy}A{rx} {ry} 0 1 1 {cx+rx} {cy}"
        if still:  # static renderers ignore animateMotion
            a = 2 * math.pi * phase
            out.append(f'<g transform="translate({cx+rx*math.cos(a):.0f} {cy+ry*math.sin(a):.0f})">')
        else:
            out.append(f'<g><animateMotion dur="{secs}s" begin="-{secs*phase:.1f}s" repeatCount="indefinite" path="{path}"/>')
        src = icon(name)
        if src:
            out.append(f'<image x="-22" y="-22" width="44" height="44" href="{src}"/>')
        else:
            text(0, 5, name[:3], 15, COLORS[i])
        out.append(f'<rect x="-48" y="31" width="96" height="34" rx="8" fill="#07090f" opacity=".85"/>')
        text(0, 45, name, 12)
        text(0, 60, f"{100*size/total:.0f}%", 13, COLORS[i])
        out.append('</g>')

    for x, label, color in ((32, "CYBERSECURITY", "#3fb950"), (182, "AI", "#bc8cff")):
        w = len(label) * 8 + 24
        out.append(f'<rect x="{x}" y="76" width="{w}" height="26" rx="13" fill="#0d1117" stroke="{color}"/>')
        text(x + w / 2, 93, label, 13, color)
    text(32, 40, "JOVAN ANTARES", 22, "#fff", "start")
    text(32, 62, "CS student | learning cybersecurity and AI", 13, "#8b949e", "start")

    text(32, 580, "PROJECTS", 16, "#ff7b54", "start")
    y = 600
    for r in repos[:5]:
        out.append(f'<rect x="24" y="{y}" width="752" height="58" rx="8" fill="#0d1117" stroke="#30363d"/>')
        text(40, y + 24, r["name"][:40], 15, "#79c0ff", "start")
        text(40, y + 45, f'github.com/{USER}/{r["name"][:40]}', 12, "#8b949e", "start")
        text(760, y + 24, f'{r["commits"]} commit{"s" * (r["commits"] != 1)}', 13, "#3fb950", "end")
        text(760, y + 45, f'updated {r["pushed_at"][:10]}', 12, "#8b949e", "end")
        y += 68
    h = y + 14
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="800" height="{h}" viewBox="0 0 800 {h}" '
            'font-family="ui-monospace,Consolas,Menlo,monospace">'
            f'<rect width="800" height="{h}" rx="12" fill="#07090f"/>{"".join(out)}</svg>')

def main():
    repos = get(f"https://api.github.com/users/{USER}/repos?per_page=100&sort=pushed")
    repos = [r for r in repos if not r["fork"] and r["name"] != USER]
    for r in repos[:5]:
        r["commits"] = commits(r)
    langs = {}
    for r in repos:
        for k, v in get(r["languages_url"]).items():
            langs[k] = langs.get(k, 0) + v
    open("card.svg", "w").write(render(repos, langs))

if __name__ == "__main__":
    main()
