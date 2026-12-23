#!/usr/bin/env python3
"""Render an original GitHub profile studio using public data only."""
from datetime import datetime, timezone, timedelta
from pathlib import Path
from collections import Counter
from html import escape
import argparse, json, os, urllib.request
import colorsys, random, re

ROOT = Path(__file__).resolve().parents[1]
USER = "harishsuresh121-dot"
IST = timezone(timedelta(hours=5, minutes=30))
LANG_COLORS = {"JavaScript":"#f8d966", "HTML":"#fb927c", "Java":"#ffad67", "Python":"#76cdf5", "TypeScript":"#6ca9ff", "CSS":"#d49cfa", "C#":"#9ddc85", "C++":"#f5a5d0"}
def api(path):
    headers = {"Accept":"application/vnd.github+json", "User-Agent":"harish-studio"}
    if os.getenv("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request("https://api.github.com"+path, headers=headers), timeout=25) as response:
        return json.load(response)

def pages(path, max_pages=None):
    rows = []
    page = 1
    while max_pages is None or page <= max_pages:
        batch = api(path + ("&" if "?" in path else "?") + f"per_page=100&page={page}")
        if not isinstance(batch,list):
            raise ValueError("Expected GitHub list response")
        rows.extend(batch)
        if len(batch)<100:
            break
        page+=1
    return rows

def live_data():
    profile = api(f"/users/{USER}")
    repos = [r for r in pages(f"/users/{USER}/repos?type=owner") if not r["private"] and r["name"].lower()!=USER.lower()]
    events = pages(f"/users/{USER}/events/public", 3)
    pushes = [e for e in events if e.get("type")=="PushEvent" and e.get("repo",{}).get("name","").lower()!=f"{USER}/{USER}".lower()]
    return {"repos":repos, "followers":profile["followers"], "pushes":pushes, "live":True}

def seed_data():
    return {"repos":[{"name":"careerconnect","language":"JavaScript"},{"name":"portfolio-","language":"HTML"}],"followers":1,"pushes":[],"live":False}

# Original pixel room, re-styled for each local hour. All data remains real.
THEMES = [
    ("MIDNIGHT", 0.60, "#5de8c4"),
    ("JADE", 0.43, "#a5ef9b"),
    ("COBALT", 0.64, "#89c8ff"),
    ("LAVENDER", 0.76, "#d7b5ff"),
    ("EMBER", 0.035, "#ffc08b"),
    ("ARCTIC", 0.53, "#a5f4ff"),
    ("SANDSTONE", 0.11, "#f4d78a"),
    ("ROSEWOOD", 0.93, "#ffa7cf"),
    ("DEEP SEA", 0.49, "#8df1d9"),
    ("GRAPE", 0.81, "#efb3ff"),
    ("GOLDEN HOUR", 0.075, "#ffe5a2"),
]
MOTTOS = [
    "BUILD  ·  LEARN  ·  SHIP", "DESIGN WITH PURPOSE",
    "SHIP SMALL  ·  THINK BIG", "MAKE IT SIMPLE",
    "CODE  ·  CREATE  ·  REPEAT", "STAY CURIOUS",
    "FROM IDEA TO IMPACT", "LEARN SOMETHING NEW",
    "PROGRESS OVER PERFECTION",
]

def hourly_style(now):
    stamp = now.toordinal()*24 + now.hour
    rng = random.Random(stamp)
    name, hue, accent = THEMES[stamp % len(THEMES)]
    return name, hue, accent, rng, MOTTOS[stamp % len(MOTTOS)]

def recolor(svg, hue, accent):
    # Shift the room's cool dark surfaces while retaining language-specific
    # colors, legible light text, warm wood, sky and window highlights.
    preserved = set(LANG_COLORS.values())
    def color(match):
        raw = match.group(0)
        if raw in ("#5de8c4", "#52d8b3"):
            return accent
        if raw in preserved:
            return raw
        rgb = tuple(int(raw[i:i+2],16)/255 for i in (1,3,5))
        h, sat, v = colorsys.rgb_to_hsv(*rgb)
        if .48 <= h <= .69 and .15 <= sat and v <= .66:
            shifted = (hue + (h-.59)*.46) % 1.0
            rgb2 = colorsys.hsv_to_rgb(shifted, min(.63,sat), v)
            return "#" + "".join(f"{round(c*255):02x}" for c in rgb2)
        return raw
    return re.sub(r"#[0-9a-fA-F]{6}(?![0-9a-fA-F])", color, svg)

def render(data, now):
    theme, hue, accent, rng, motto = hourly_style(now)
    s=[]
    def rect(x,y,w,h,c,stroke=None,sw=2,rx=0):
        s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" rx="{rx}"'+(f' stroke="{stroke}" stroke-width="{sw}"' if stroke else '')+'/>')
    def tx(x,y,val,size=16,c="#e6f2ff",weight=400,anchor="start"):
        s.append(f'<text x="{x}" y="{y}" fill="{c}" font-family="monospace" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(val))}</text>')
    def poly(points,c):
        s.append(f'<polygon points="{points}" fill="{c}"/>')
    def line(x1,y1,x2,y2,c,w=2):
        s.append(f'<path d="M{x1} {y1}H{x2}V{y2}" stroke="{c}" stroke-width="{w}" fill="none"/>')
    def trim(t,n):
        t=str(t)
        return t if len(t)<=n else t[:n-1]+"…"
    repos=data["repos"]
    lang=Counter(r["language"] for r in repos if r.get("language"))
    night=now.hour<6 or now.hour>=18
    s.append('<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="610" viewBox="0 0 1000 610" role="img"><title>Harish S | Developer Studio</title><desc>Pixel-style workspace with local time, public GitHub project languages and recent public push activity.</desc>')
    s.append("""<defs>
      <clipPath id="sky"><rect x="75" y="147" width="196" height="152"/></clipPath>
      <clipPath id="screen"><rect x="337" y="203" width="332" height="110"/></clipPath>
      <linearGradient id="scan" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stop-color="#5de8c4" stop-opacity="0"/>
        <stop offset=".5" stop-color="#5de8c4" stop-opacity=".13"/>
        <stop offset="1" stop-color="#5de8c4" stop-opacity="0"/>
      </linearGradient>
    </defs><style><![CDATA[
    .cursor { animation: blink 1.4s step-end infinite; }
    .cloud { animation: drift 16s linear infinite; }
    .cloud2 { animation: drift 23s linear infinite -9s; }
    .star { animation: glow 3.6s ease-in-out infinite; }
    .scan { animation: scan 5s linear infinite; }
    .steam { animation: steam 3.2s ease-out infinite; }
    .robot { animation: hover 3.8s ease-in-out infinite; }
    .eye { animation: eyes 5s step-end infinite; }
    .led { animation: glow 2.8s ease-in-out infinite; }
    .bar { animation: glow 2s ease-in-out infinite; }
    @keyframes blink { 0%,100%{opacity:1} 50%{opacity:0} }
    @keyframes drift { from{transform:translateX(-85px)} to{transform:translateX(200px)} }
    @keyframes glow { 0%,100%{opacity:.48} 50%{opacity:1} }
    @keyframes scan { from{transform:translateY(-25px)} to{transform:translateY(112px)} }
    @keyframes steam { 0%{transform:translateY(0);opacity:0} 20%{opacity:.7} 100%{transform:translateY(-28px);opacity:0} }
    @keyframes hover { 0%,100%{transform:translateY(0)} 50%{transform:translateY(-9px)} }
    @keyframes eyes { 0%,44%,50%,100%{opacity:1} 45%,49%{opacity:.12} }
    @media(prefers-reduced-motion:reduce){.cursor,.cloud,.cloud2,.star,.scan,.steam,.robot,.eye,.led,.bar{animation:none!important}}
    ]]></style>""")
    rect(0,0,1000,610,"#0b1220",rx=18)
    rect(18,18,964,574,"#131e30","#30485e",2,12)
    # Header
    rect(36,37,8,48,"#5de8c4")
    tx(58,65,"HARISH S",30,"#f3faff",700)
    tx(60,87,"FULL-STACK DEVELOPER  /  UI & UX",14,"#a6bbd4",700)
    title = "STUDIO / " + theme
    s.append(f'<circle class="led" cx="{958-len(title)*8.43-11:.2f}" cy="53" r="4" fill="#5de8c4"/>')
    tx(958,58,title,14,"#5de8c4",700,"end")
    tx(958,80,"COIMBATORE, IN",13,"#a6bbd4",400,"end")
    # Room architecture
    rect(36,106,928,327,"#22354c","#101c2c",4)
    rect(40,110,920,260,"#263e57")
    rect(40,370,920,59,"#17263b")
    rect(40,359,920,12,"#15283c")
    for y in range(124,351,32):
        rect(40,y,920,1,"#2e465e")
    for y in (385,406,426):
        rect(40,y,920,2,"#243750")
    # Window and mountain city
    rect(65,137,216,172,"#142437","#101c2c",4)
    sky_color = "#182944" if night else ("#dda59e" if now.hour in (6,7,17) else "#79b9db")
    rect(75,147,196,152,sky_color)
    if night:
        rect(217,164,23,23,"#f6e4a4");rect(225,160,17,16,"#182944")
        for x,y in [(rng.randint(80,261),rng.randint(152,210)) for _ in range(9)]:
            s.append(f'<rect class="star" style="animation-delay:-{(x%7)/2}s" x="{x}" y="{y}" width="3" height="3" fill="#c9dafa"/>')
    else:
        rect(218,160,26,26,"#ffe4a3")
        s.append('<g clip-path="url(#sky)"><g class="cloud">')
        rect(92,166,44,5,"#d1e9f4");rect(101,161,24,5,"#d1e9f4")
        s.append('</g><g class="cloud2">')
        rect(158,180,35,5,"#cce6f0");rect(166,175,19,5,"#cce6f0")
        s.append('</g></g>')
    peaks = [(75,259),(115,rng.randint(207,239)),(151,rng.randint(237,263)),(183,rng.randint(207,239)),(225,rng.randint(237,263)),(271,rng.randint(215,249)),(271,299),(75,299)]
    poly(" ".join(f"{x},{y}" for x,y in peaks),"#294f6c")
    poly("75,279 129,247 171,274 209,242 271,277 271,299 75,299","#365f72")
    for x,w in [(81,18),(105,24),(135,16),(157,25),(188,19),(213,24),(243,21)]:
        h = rng.randint(24,57)
        rect(x,299-h,w,h,"#22364b")
        if h>=50:
            rect(x+w//2-1,299-h-7,2,7,"#22364b")
        for yy in range(303-h,294,10):
            rect(x+5,yy,3,4,"#f3cc7b" if night and rng.random()>.25 else "#79a6bd")
    rect(169,147,7,152,"#142437");rect(75,222,196,7,"#142437")
    rect(59,309,228,9,"#526b80")
    # Side clock
    rect(74,329,198,25,"#142437")
    tx(84,347,now.strftime("%H:%M IST") if data["live"] else "INDIA  /  IST",14,"#d2f4ef",700)
    tx(262,347, "NIGHT" if night else "DAY",12,"#78b3c7",400,"end")
    # Poster above desk
    rect(331,122,312,36,"#1a2b40","#49657c",2)
    tx(487,145,motto,15,"#5de8c4",700,"middle")
    # Shelf and books
    rect(718,133,208,205,"#17273a","#101c2c",4)
    rect(730,145,184,77,"#2d4256")
    rect(730,235,184,89,"#2d4256")
    rect(722,222,200,12,"#607082")
    labels=list(lang.most_common(6))
    for i,(name,count) in enumerate(labels):
        x=737+i*28
        h=59+(i%3)*5
        color=LANG_COLORS.get(name,"#99b8e0")
        rect(x,220-h,23,h,color)
        rect(x+3,220-h+5,17,5,"#22354c")
        rect(x+3,212,17,3,"#22354c")
        s.append(f'<text transform="translate({x+15} 204) rotate(-90)" fill="#18283d" font-family="monospace" font-size="11" font-weight="700">{escape({"JavaScript":"JS","TypeScript":"TS","Python":"PY","HTML":"HTML","CSS":"CSS"}.get(name,trim(name,5)))}</text>')
    if not labels:
        tx(821,187,"No language data",12,"#aec4d5",400,"middle")
    # Certificates and plant
    rect(745,253,73,53,"#d7d9c7","#122034",4)
    rect(752,260,59,39,"#eaf0d7")
    tx(781,274,"SQL",13,"#254759",700,"middle");tx(781,291,"ASSOCIATE",8,"#254759",700,"middle")
    pot_color = rng.choice(["#d58362","#b89ad4","#79b8ba","#d5b16f","#df9fb0"])
    rect(861,290,34,27,pot_color)
    rect(869,266,7,28,"#5de8a6");rect(854,260,20,10,"#62c991");rect(874,249,17,12,"#8ade9a");rect(880,274,19,9,"#45ae84")
    # workbench
    rect(302,348,402,13,"#a17d64","#18293b",3)
    rect(314,361,378,14,"#654f51")
    rect(323,375,18,50,"#705e60");rect(665,375,18,50,"#705e60")
    # workstation monitor
    rect(327,169,352,158,"#0b1421","#111c2b",4,4)
    rect(337,179,332,134,"#111f30")
    rect(337,179,332,24,"#243a50")
    for i,color in enumerate(["#fb927c","#f5ce78","#5de8c4"]):
        rect(346+i*14,187,8,8,color,rx=2)
    tx(658,196,"PUBLIC GITHUB FEED",12,"#a6bbd4",700,"end")
    tx(348,221,"> recent pushes",14,"#5de8c4",700)
    pushes=data["pushes"][:3]
    if pushes:
        for i,e in enumerate(pushes):
            n=e["repo"]["name"].split("/")[-1]
            date=e.get("created_at","")[:10]
            tx(348,242+i*19,trim(n,20),13,"#e7efff")
            tx(658,242+i*19,date,12,"#8baec3",400,"end")
    else:
        tx(348,245,"No recent public pushes" if data["live"] else "Awaiting first GitHub sync",13,"#a6bbd4")
    # Terminal scan, a blinking cursor and a gentle animated signal indicator
    s.append('<g clip-path="url(#screen)"><rect class="scan" x="337" y="203" width="332" height="19" fill="url(#scan)"/></g>')
    s.append('<rect class="cursor" x="348" y="294" width="7" height="11" fill="#5de8c4"/>')
    for i in range(6):
        s.append(f'<rect class="bar" style="animation-delay:{i*.18}s" x="{619+i*6}" y="{303-i*2}" width="4" height="{4+i*2}" fill="#5de8c4"/>')
    rect(479,328,47,11,"#405a71");rect(463,340,80,6,"#405a71")
    # Keyboard, cup, mouse
    rect(432,350,137,7,"#d3e2eb");rect(444,352,110,2,"#7e99a9")
    rect(581,346,22,8,"#9fb8c4")
    for i in range(3):
        x=639+i*6
        s.append(f'<path class="steam" style="animation-delay:-{i*.9}s" d="M{x} 320 q-5 -6 0 -10 q5 -6 0 -10" stroke="#c0e5e9" stroke-width="2" fill="none" opacity=".6"/>')
    cup = rng.choice(["#80a8be","#c3a2d8","#98c9a3","#e5b18a","#d3d3d3"])
    rect(635,324,24,23,cup);rect(658,329,8,11,cup);rect(640,321,14,3,"#b7d5df")
    # Desk PC tower
    rect(600,378,50,47,"#101f31","#304b60",2)
    rect(608,384,34,4,"#385a74");rect(608,391,34,4,"#385a74");s.append('<rect class="led" x="610" y="405" width="8" height="8" fill="#5de8c4"/>')
    # Plant in front of window and floor
    rect(86,385,49,39,"#986862","#15263b",2)
    rect(107,369,8,17,"#408c6c")
    rect(91,369,22,8,"#5ecb9a");rect(112,358,24,10,"#8ae5ab")
    rect(82,375,27,7,"#479d7e");rect(114,371,26,8,"#69bd93")
    # A tiny animated pixel robot companion, hovering above the floor.
    s.append('<ellipse cx="827" cy="422" rx="32" ry="4" fill="#0e1c2d" opacity=".8"/>')
    s.append('<g class="robot">')
    rect(824,353,5,9,"#829db4")
    s.append('<rect class="led" x="820" y="348" width="13" height="7" fill="#5de8c4"/>')
    rect(805,362,44,30,"#a9c1d0","#101c2c",3,3)
    rect(811,368,32,17,"#14283a")
    s.append('<g class="eye"><rect x="817" y="374" width="5" height="6" fill="#5de8c4"/><rect x="832" y="374" width="5" height="6" fill="#5de8c4"/></g>')
    rect(812,391,30,18,"#7b9caf","#101c2c",2,3)
    rect(802,394,8,13,"#69899c");rect(844,394,8,13,"#69899c")
    s.append('<rect class="led" x="822" y="397" width="10" height="5" fill="#5de8c4"/>')
    rect(816,409,8,5,"#52d8b3");rect(831,409,8,5,"#52d8b3")
    s.append('</g>')
    # Three compact profile cards
    for x in [36,350,664]:
        rect(x,449,300,94,"#17283c","#30485e",2,8)
    tx(54,473,"PUBLIC PROJECT REPOS",12,"#9eb7cb",700)
    tx(54,518,len(repos),32,"#5de8c4",700)
    tx(108,518,"projects",15,"#b7c8d9")
    tx(368,473,"PROFILE FOLLOWERS",12,"#9eb7cb",700)
    tx(368,518,data["followers"],32,"#5de8c4",700)
    tx(422,518,"people",15,"#b7c8d9")
    tx(682,473,"TOP PUBLIC LANGUAGES",12,"#9eb7cb",700)
    for i,(name,count) in enumerate(lang.most_common(2)):
        rect(682,487+i*20,9,9,LANG_COLORS.get(name,"#99b8e0"))
        tx(698,497+i*20,trim(name,19),13,"#e2ecf7")
        tx(945,497+i*20,count,12,"#a6bbd4",400,"end")
    tx(37,570,"KIT  /  B.TECH INFORMATION TECHNOLOGY  /  2028",12,"#a6bbd4")
    tx(960,570,now.strftime("SYNC %d %b %Y %H:%M IST") if data["live"] else "PREVIEW  /  LIVE SYNC PENDING",11,"#7898ae",400,"end")
    s.append("</svg>")
    return recolor("".join(s), hue, accent)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--preview",action="store_true",help="Render initial verified profile snapshot without API")
    args=p.parse_args()
    data=seed_data() if args.preview else live_data()
    svg=render(data,datetime.now(IST))
    path=ROOT/"assets"/"studio.svg"
    path.parent.mkdir(exist_ok=True)
    path.write_text(svg,encoding="utf-8")

if __name__=="__main__":
    main()
