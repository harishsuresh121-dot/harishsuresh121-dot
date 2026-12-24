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
    # The public feed is limited to projects explicitly featured in this profile.
    featured = {f"{USER}/careerconnect", f"{USER}/portfolio-", "vickyy-ft/briefready"}
    pushes = [e for e in events if e.get("type")=="PushEvent" and e.get("repo",{}).get("name","").lower() in featured]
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

def render_pixel(data, now):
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
    s.append('<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="610" viewBox="0 0 1000 610" role="img"><title>Harish S | Developer Studio</title><desc>Pixel-style workspace with local time, public GitHub project languages and recent featured project push activity.</desc>')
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
        tx(348,245,"No recent featured pushes" if data["live"] else "Awaiting first GitHub sync",13,"#a6bbd4")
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


# Eight intentionally different compositions, paired with the rotating palettes.
# Only their decoration changes: every figure is drawn from the same public data.
LAYOUTS = ("PIXEL STUDIO", "MISSION CONTROL", "TERMINAL", "BENTO", "BLUEPRINT",
           "EDITORIAL", "ORBITAL", "RETRO ARCADE")

def render_alternate(data, now, layout):
    theme, hue, accent, rng, motto = hourly_style(now)
    repos = data["repos"]
    languages = Counter(r.get("language") for r in repos if r.get("language"))
    pushes = data["pushes"][:3]
    def shade(value, saturation=.42, offset=0):
        rgb = colorsys.hsv_to_rgb((hue+offset)%1, saturation, value)
        return "#" + "".join(f"{round(c*255):02x}" for c in rgb)
    base, panel, border = shade(.105,.48), shade(.18,.40), shade(.37,.36)
    raised = shade(.25,.40)
    light, muted = "#f1f6ff", "#aebfd4"
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="610" viewBox="0 0 1000 610" role="img" aria-labelledby="title desc" data-layout="{layout}">',
         f'<title id="title">Harish S | {escape(layout.title())}</title><desc id="desc">Rotating developer profile layout with public GitHub repositories, followers, project languages and recent featured pushes.</desc>',
         """<style><![CDATA[
         .pulse{animation:pulse 3s ease-in-out infinite}
         .sweep{animation:sweep 4.8s ease-in-out infinite}
         .cursor{animation:blink 1.2s step-end infinite}
         .float{animation:float 4s ease-in-out infinite}
         @keyframes pulse{0%,100%{opacity:.4}50%{opacity:1}}
         @keyframes sweep{0%,100%{opacity:.15}50%{opacity:.75}}
         @keyframes blink{0%,100%{opacity:1}50%{opacity:0}}
         @keyframes float{0%,100%{transform:translateY(0)}50%{transform:translateY(-7px)}}
         @media(prefers-reduced-motion:reduce){.pulse,.sweep,.cursor,.float{animation:none!important}}
         ]]></style>"""]
    def rect(x,y,w,h,fill,stroke=None,rx=0,extra=""):
        s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"'+(f' stroke="{stroke}" stroke-width="1.5"' if stroke else '')+extra+'/>')
    def circle(x,y,r,fill,stroke=None,extra=""):
        s.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"'+(f' stroke="{stroke}" stroke-width="1.5"' if stroke else '')+extra+'/>')
    def line(x1,y1,x2,y2,color,sw=1,extra=""):
        s.append(f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{color}" stroke-width="{sw}" fill="none"'+extra+'/>')
    def text(x,y,val,size=16,color=light,weight=400,anchor="start",mono=False):
        font = "monospace" if mono else "Arial, sans-serif"
        s.append(f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(val))}</text>')
    def trim(t,n):
        t=str(t)
        return t if len(t)<=n else t[:n-1]+"…"
    def card(x,y,w,h,fill=panel,radius=16):
        rect(x,y,w,h,fill,border,radius)
    def label(x,y,val):
        text(x,y,val,13,muted,700,mono=True)
    def number(x,y,val,caption,size=52):
        text(x,y,val,size,accent,700)
        label(x,y+25,caption)
    def language_rows(x,y,width,limit=4,step=30,bar=False):
        if not languages:
            text(x,y,"No public language data",14,muted)
            return
        most = languages.most_common(limit)
        for i,(name,count) in enumerate(most):
            yy=y+i*step
            c=LANG_COLORS.get(name,accent)
            circle(x+5,yy-5,4,c)
            text(x+17,yy,trim(name,18),15,light,600)
            text(x+width,yy,count,14,muted,600,"end",True)
            if bar:
                rect(x,yy+8,width,4,raised,rx=2)
                rect(x,yy+8,max(7,round(width*count/max(1,sum(languages.values())))),4,c,rx=2)
    def feed(x,y,width,step=31,limit=3):
        if not pushes:
            text(x,y,"No recent featured pushes" if data["live"] else "Awaiting GitHub sync",14,muted)
            return
        for i,e in enumerate(pushes[:limit]):
            yy=y+i*step
            circle(x+5,yy-5,4,accent,extra=' class="pulse"')
            text(x+17,yy,trim(e.get("repo",{}).get("name","").split("/")[-1],21),15,light,600)
            text(x+width,yy,e.get("created_at","")[:10],12,muted,400,"end",True)
    def header(x=40,y=47):
        text(x,y,"HARISH S",30,light,700)
        text(x,y+23,"FULL-STACK DEVELOPMENT  /  UI & UX",12,muted,700,mono=True)
        text(960,y-2,layout+"  /  "+theme,13,accent,700,"end",True)
        text(960,y+22,"COIMBATORE · "+now.strftime("%H:%M IST"),12,muted,400,"end",True)
    def footer():
        line(38,556,962,556,border)
        text(40,582,"KIT  /  B.TECH IT  /  2028",12,muted,700,mono=True)
        text(960,582,now.strftime("SYNC %d %b %Y %H:%M IST") if data["live"] else "PREVIEW  /  LIVE SYNC PENDING",12,muted,400,"end",True)
    rect(0,0,1000,610,base,rx=22)

    if layout=="MISSION CONTROL":
        # Wide telemetry strip and two distinct data panes.
        for x in range(20,1000,40): line(x,0,x,610,border,.5,' opacity=".22"')
        for y in range(10,610,40): line(0,y,1000,y,border,.5,' opacity=".22"')
        header()
        for x,caption,val in [(40,"PROJECT REPOSITORIES",len(repos)),(354,"PROFILE FOLLOWERS",data["followers"]),(668,"PRIMARY LANGUAGES",len(languages))]:
            card(x,110,292,136)
            rect(x+16,126,34,4,accent,rx=2,extra=' class="pulse"')
            number(x+18,196,val,caption,49)
        card(40,266,445,266)
        label(62,298,"01  /  LANGUAGE DISTRIBUTION")
        language_rows(63,338,398,4,42,True)
        card(505,266,455,266)
        label(527,298,"02  /  RECENT FEATURED PUSHES")
        feed(527,341,410,43)
        line(527,477,938,477,border)
        text(527,510,motto,15,accent,700,mono=True)

    elif layout=="TERMINAL":
        # Single emulator window, text-first with a side pane.
        header()
        card(36,105,928,427,shade(.13,.45),10)
        rect(36,105,928,40,raised,border,10)
        for i,c in enumerate(("#f78b8b","#ffca79",accent)): circle(57+i*19,125,5,c)
        text(500,130,"harish@developer-studio: ~/profile",14,light,600,"middle",True)
        line(602,145,602,511,border,1)
        text(60,183,"$ whoami",17,accent,700,mono=True)
        text(60,216,"Harish S · Information Technology",19,light,600,mono=True)
        text(60,254,"$ git public-summary",17,accent,700,mono=True)
        text(60,290,"repositories :",16,muted,mono=True);text(240,290,len(repos),20,light,700,mono=True)
        text(60,321,"followers    :",16,muted,mono=True);text(240,321,data["followers"],20,light,700,mono=True)
        text(60,360,"$ git recent-pushes",17,accent,700,mono=True)
        feed(60,393,511,31)
        text(60,504,"$",18,accent,700,mono=True);rect(77,488,11,18,accent,extra=' class="cursor"')
        label(625,183,"/ STACK")
        language_rows(625,222,312,5,37,True)
        text(625,471,"BUILD • LEARN • SHIP",16,accent,700,mono=True)

    elif layout=="BENTO":
        # Asymmetric masonry: large identity tile, vertical stats, and bottom cards.
        card(36,30,573,227,panel,28)
        text(61,85,"HARISH S",38,light,700)
        text(61,114,"Full-stack developer",19,muted,600)
        for i,val in enumerate(("JavaScript","Java","UI/UX")):
            x=61+i*153;rect(x,142,142,34,raised,border,17);text(x+71,164,val,13,light,600,"middle")
        text(61,214,motto,16,accent,700,mono=True)
        card(629,30,335,105,raised,22);number(651,85,len(repos),"PUBLIC PROJECT REPOS",43)
        card(629,152,335,105,panel,22);number(651,208,data["followers"],"PROFILE FOLLOWERS",43)
        card(36,276,366,256,panel,24)
        label(60,310,"CURRENT STACK");language_rows(60,352,316,4,39,True)
        card(420,276,544,177,panel,24)
        label(444,310,"RECENT FEATURED PUSHES");feed(444,346,495,33)
        card(420,468,544,64,raised,19)
        text(443,505,layout+" / "+theme,15,accent,700,mono=True)
        text(940,505,now.strftime("%H:%M IST"),14,muted,600,"end",True)

    elif layout=="BLUEPRINT":
        # Grid, engineering annotation lines and large typographic measurements.
        for x in range(20,981,20): line(x,20,x,548,border,.7,' opacity=".22"')
        for y in range(20,549,20): line(20,y,980,y,border,.7,' opacity=".22"')
        header()
        rect(40,106,920,425,"none",accent,2)
        for x in (40,960):
            for y in (106,531):
                circle(x,y,5,base,accent)
        line(57,124,942,124,border);label(62,150,"DRAWING 01 / PUBLIC DEVELOPER PROFILE")
        line(525,166,525,512,accent,.9,' stroke-dasharray="5 6"')
        line(63,313,505,313,border)
        number(64,245,len(repos),"PROJECT REPOSITORIES",66)
        number(282,245,data["followers"],"FOLLOWERS",66)
        label(64,348,"LANGUAGE REGISTER");language_rows(64,383,428,4,31)
        label(550,188,"PUBLIC ACTIVITY LOG");feed(550,230,383,47)
        rect(550,390,380,105,panel,border,4)
        text(566,422,"DESIGN SPEC",13,accent,700,mono=True)
        text(566,451,"FULL-STACK / UI & UX",17,light,600,mono=True)
        text(566,478,motto,13,muted,mono=True)

    elif layout=="EDITORIAL":
        # Oversized editorial title and vertically ruled typography.
        rect(23,22,954,526,panel,border,3)
        rect(23,22,954,13,accent)
        text(48,71,"DEVELOPER JOURNAL",15,accent,700,mono=True)
        text(952,71,theme+" / "+now.strftime("%H:%M IST"),13,muted,600,"end",True)
        text(46,148,"Harish S.",72,light,700)
        text(49,180,"Engineering useful products and thoughtful interfaces.",18,muted)
        line(47,203,953,203,border)
        text(48,229,"01 / PROFILE",13,accent,700,mono=True)
        number(48,294,len(repos),"PROJECT REPOS",52);number(238,294,data["followers"],"FOLLOWERS",52)
        line(455,218,455,519,border)
        text(477,239,"02 / PUBLIC ACTIVITY",13,accent,700,mono=True)
        feed(477,282,471,46)
        line(48,338,431,338,border)
        text(48,365,"03 / LANGUAGE INDEX",13,accent,700,mono=True)
        language_rows(48,398,382,4,30)
        line(477,421,949,421,border)
        text(477,452,"CURRENT FOCUS",13,accent,700,mono=True)
        text(477,485,"Full-stack development · UI/UX",20,light,600)
        text(477,509,"Learning SAP ABAP",15,muted)

    elif layout=="ORBITAL":
        # Circular language visualization, orbiting decorative stars (not a fake metric).
        header()
        for i in range(32):
            x,y=rng.randint(25,975),rng.randint(105,540)
            circle(x,y,rng.choice((1,1,2)),accent,extra=f' class="pulse" style="animation-delay:-{i%6*.3}s"')
        circle(273,321,207,"none",border,extra=' stroke-dasharray="4 8"')
        circle(273,321,160,panel,accent)
        circle(273,321,118,base,border)
        text(273,306,len(repos),68,accent,700,"middle")
        text(273,339,"PUBLIC PROJECTS",15,muted,700,"middle",True)
        text(273,373,f"{data['followers']} follower"+("" if data["followers"]==1 else "s"),17,light,600,"middle")
        for i,(name,count) in enumerate(languages.most_common(6)):
            from math import cos,sin,pi
            angle=2*pi*i/max(1,min(6,len(languages)))-pi/2
            x,y=round(273+184*cos(angle)),round(321+184*sin(angle))
            circle(x,y,9,LANG_COLORS.get(name,accent),extra=' class="pulse"')
        card(515,115,447,214,panel,20)
        label(540,148,"LANGUAGE ORBIT");language_rows(540,188,394,4,38,True)
        card(515,348,447,184,panel,20)
        label(540,384,"RECENT FEATURED PUSHES");feed(540,422,394,34)

    elif layout=="RETRO ARCADE":
        # Color-block scoreboard and an original animated pixel-style controller.
        card(28,25,944,509,shade(.15,.55),9)
        for x in range(48,953,14):
            rect(x,45,7,6,accent,extra=f' opacity="{.33 if (x//14)%2 else .85}"')
        text(53,96,"HARISH S",34,light,700,mono=True)
        text(947,96,"DEV ARCADE  /  "+theme,15,accent,700,"end",True)
        line(50,112,950,112,border)
        for x,val,caption in [(50,len(repos),"PROJECTS"),(350,data["followers"],"FOLLOWERS"),(650,len(languages),"LANGUAGES")]:
            card(x,130,286,104,raised,6);number(x+14,182,val,caption,38)
        card(50,250,415,255,base,6)
        label(66,280,"LANGUAGE SELECT")
        language_rows(66,319,377,4,36,True)
        card(485,250,465,255,base,6)
        label(503,280,"RECENT FEATURED PUSHES")
        feed(503,318,425,34)
        s.append('<g class="float">')
        rect(766,431,137,48,raised,accent,8)
        rect(782,445,30,8,accent);rect(793,434,8,30,accent)
        circle(873,447,7,"#ffbc7c");circle(888,459,7,accent)
        rect(825,448,23,5,muted,rx=2)
        s.append('</g>')
        text(503,475,motto,12,accent,700,mono=True)

    footer()
    s.append("</svg>")
    return "".join(s)


# Personal field notes: every composition spotlights a real project or learning
# area. These illustrations are original, conceptual sketches, not live metrics.
CHAPTERS = (
    ("JAVA ROOTS", "From Java to web APIs", "CareerConnect began with Java Servlets and Oracle.", "JAVA / SERVLETS / ORACLE"),
    ("CAREERCONNECT", "Connect, share, discover", "A professional network with feed, jobs and messaging.", "NODE.JS / EXPRESS / SUPABASE"),
    ("ABAP LAB", "Enterprise data practice", "Learning internal tables, reports and SAP ABAP.", "SAP ABAP / SQL / ALV"),
    ("PORTFOLIO", "Design that tells a story", "A responsive portfolio with project case studies.", "HTML / CSS / RESPONSIVE UI"),
    ("BRIEFREADY", "From request to clear brief", "My work: serverless APIs, validation and share storage.", "SERVERLESS / VALIDATION / DEPLOYMENT"),
    ("HUMAN-CENTRED DESIGN", "Make interfaces intuitive", "Exploring usability through human-computer interaction.", "HCI / FIGMA / UI & UX"),
    ("AGROGUARD AI", "Observe, detect, respond", "Plant-health monitoring and ESP32-based spraying prototype.", "PYTHON / COMPUTER VISION / ESP32"),
    ("CAREERCONNECT", "Build for conversation", "Direct messaging as part of a professional network.", "JAVASCRIPT / API / DATABASE"),
)

def field_note(svg, now, index):
    theme, hue, accent, rng, _ = hourly_style(now)
    def shade(v, sat):
        return "#" + "".join(f"{round(c*255):02x}" for c in colorsys.hsv_to_rgb(hue,sat,v))
    base, panel, edge, subtle = shade(.105,.48), shade(.19,.42), shade(.40,.38), shade(.28,.42)
    light, muted = "#eef5ff", "#b2c3d6"
    category, title, desc, tools = CHAPTERS[index]
    out = ['<style><![CDATA[.hs-flow{stroke-dasharray:5 7;animation:hsFlow 3s linear infinite}.hs-live{animation:hsLive 2.7s ease-in-out infinite}@keyframes hsFlow{to{stroke-dashoffset:-24}}@keyframes hsLive{0%,100%{opacity:.42}50%{opacity:1}}@media(prefers-reduced-motion:reduce){.hs-flow,.hs-live{animation:none!important}}]]></style>']
    def r(x,y,w,h,fill,stroke=None,rx=0):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"'+(f' stroke="{stroke}" stroke-width="1.3"' if stroke else '')+'/>')
    def t(x,y,v,size=12,c=light,weight=500,anchor="start",mono=False):
        out.append(f'<text x="{x}" y="{y}" font-family="{ "monospace" if mono else "Arial, sans-serif" }" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{c}">{escape(str(v))}</text>')
    def p(d,c=accent,w=2,cls=""):
        out.append(f'<path d="{d}" stroke="{c}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round"'+(f' class="{cls}"' if cls else '')+'/>')
    def c(x,y,radius,fill,stroke=None,cls=""):
        out.append(f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{fill}"'+(f' stroke="{stroke}" stroke-width="1.3"' if stroke else '')+(f' class="{cls}"' if cls else '')+'/>')
    # A custom H/S signature monogram, drawn as connected traces.
    r(0,606,1000,170,base,rx=18)
    r(25,610,950,142,panel,edge,15)
    r(42,625,49,49,subtle,edge,11)
    p("M54 637V662 M54 649H69 M69 637V662 M80 637H74V649H80V662H74",accent,2.5)
    c(54,637,2.7,accent);c(80,662,2.7,accent)
    # Static signature stays legible; a tiny luminous trace travels over it.
    out.append(f'<path d="M54 637V662 M54 649H69 M69 637V662 M80 637H74V649H80V662H74" stroke="#ffffff" stroke-width="1.4" fill="none" class="hs-tracer" opacity=".72" stroke-linecap="round"/>')
    t(106,639,f"HARISH / FIELD NOTES {index+1:02d}",11,accent,700,mono=True)
    t(106,666,title,23,light,700)
    t(106,689,desc,14,muted)
    t(106,720,tools,11,accent,700,mono=True)
    p("M608 627V735",edge,1.2)
    # Right-hand original sketches, one distinct silhouette for each chapter.
    t(627,639,category,11,muted,700,mono=True)
    out.append('<g transform="translate(629 646)">')
    def node(x,y,w,h,label):
        r(x,y,w,h,subtle,edge,7);t(x+w/2,y+h/2+4,label,11,light,700,"middle",True)
    if index==0:
        node(0,24,82,38,"JAVA");node(111,24,88,38,"SERVLET")
        p("M82 43H111 M199 43H238",accent,2,"hs-flow")
        r(239,25,76,42,subtle,edge,5)
        out.append(f'<ellipse cx="277" cy="25" rx="38" ry="10" fill="{panel}" stroke="{accent}" stroke-width="1.3"/>')
        p("M239 47 Q277 65 315 47",edge,1.4);t(277,51,"ORACLE",11,light,700,"middle",True)
    elif index==1:
        for x,y,l in [(45,24,"FEED"),(45,72,"JOBS"),(271,24,"MESSAGES"),(271,72,"PEOPLE")]:
            p(f"M158 48L{x} {y}",accent,1.5,"hs-flow");r(x-39,y-13,78,26,subtle,edge,7);t(x,y+4,l,10,light,700,"middle",True)
        c(158,48,28,panel,accent);c(158,39,6,accent);p("M146 59Q158 43 170 59",accent,3);c(158,48,33,"none",edge,"hs-live")
    elif index==2:
        for i,(x,l) in enumerate([(2,"MARA"),(185,"INTERNAL")]):
            r(x,5,124,82,subtle,edge,7);t(x+10,22,l,11,accent,700,mono=True)
            for j in range(3):
                p(f"M{x+8} {33+j*16}H{x+116}",edge,1)
                r(x+12,38+j*16,24+j*7,4,accent if j==i else muted,rx=2)
                r(x+80,38+j*16,30,4,edge,rx=2)
        p("M127 47H183",accent,2,"hs-flow");p("M176 42L183 47L176 52",accent,2)
    elif index==3:
        r(0,4,218,81,subtle,edge,8);p("M0 19H218",edge,1)
        for x in (9,17,25):c(x,12,2.5,accent)
        r(11,28,83,48,panel,rx=4);r(18,35,58,6,accent,rx=2);r(18,48,46,4,muted,rx=2);r(18,61,30,8,accent,rx=3)
        for x in (105,157):r(x,28,42,48,panel,edge,4);r(x+5,33,32,18,edge,rx=2);r(x+5,56,26,4,muted,rx=1)
        r(248,1,63,88,subtle,accent,8);r(256,13,47,66,panel,rx=4);r(261,20,37,18,edge,rx=2);r(261,44,29,4,accent,rx=2);r(261,54,37,18,edge,rx=2)
        p("M220 45H245",accent,1.5,"hs-flow")
    elif index==4:
        for i,(x,l) in enumerate([(0,"REQUEST"),(116,"VALIDATE"),(232,"BRIEF")]):
            r(x,13,82,64,subtle,edge,7);t(x+41,31,l,10,accent,700,"middle",True)
            for j in range(3):r(x+10,40+j*9,47-(j%2)*12,3,muted,rx=1)
            if i==1:p(f"M{x+60} 54l4 4 8 -9",accent,2)
        for x in (84,200):p(f"M{x} 45H{x+30}",accent,2,"hs-flow")
    elif index==5:
        r(3,4,145,82,subtle,edge,8)
        r(13,16,125,11,accent,rx=3);r(13,36,83,5,muted,rx=2);r(13,48,100,5,muted,rx=2);r(13,63,62,13,panel,accent,6)
        c(123,69,9,"none",accent,"hs-live")
        for i,(label,mark) in enumerate([("CLARITY","01"),("ACCESSIBILITY","02"),("USABILITY","03")]):
            y=20+i*28;c(174,y-4,10,panel,accent);t(174,y,mark,10,accent,700,"middle",True);t(194,y,label,12,light,700)
    elif index==6:
        r(1,5,93,79,subtle,edge,7)
        p("M48 71V27 M48 54Q15 58 21 31Q43 30 48 54 M48 42Q49 18 76 23Q74 49 48 42",accent,2.8)
        p("M96 45H123",accent,2,"hs-flow");node(125,26,73,38,"VISION")
        p("M199 45H221",accent,2,"hs-flow");node(223,26,91,38,"ESP32")
        p("M268 65V77 M257 83L251 88 M268 83V90 M279 83L285 88",accent,2)
    elif index==7:
        r(2,9,138,67,subtle,edge,12);r(178,9,138,67,subtle,edge,12)
        c(23,29,9,panel,accent);c(295,29,9,panel,accent)
        r(42,21,82,6,accent,rx=3);r(42,35,57,4,muted,rx=2);r(15,56,105,5,edge,rx=2)
        r(192,21,82,6,accent,rx=3);r(217,35,57,4,muted,rx=2);r(196,56,104,5,edge,rx=2)
        p("M144 36H175 M175 54H144",accent,2,"hs-flow")
        p("M169 31L175 36L169 41 M150 49L144 54L150 59",accent,2)
    out.append('</g>')
    # Decorative footer circuit, separated from the content and data.
    p("M42 763H168L175 757H455 M545 757H825L832 763H958",edge,1)
    out.append(f'<path d="M42 763H168L175 757H455 M545 757H825L832 763H958" stroke="{accent}" stroke-width="1.6" fill="none" class="hs-tracer" opacity=".65"/>')
    # Keep the original viewBox coordinate scale, extending only the lower edge.
    return svg.replace('height="610" viewBox="0 0 1000 610"', 'height="776" viewBox="0 0 1000 776"',1).replace('</svg>',"".join(out)+'</svg>',1)



def motion_layer(svg, now, index):
    """Decorative motion specific to each layout, independent of real metrics."""
    _, _, accent, _, _ = hourly_style(now)
    out = ['''<style><![CDATA[
    .hs-tracer{stroke-dasharray:13 95;animation:hsTrace 7s linear infinite}
    .hs-breathe{animation:hsBreathe 3.7s ease-in-out infinite}
    .hs-wink{animation:hsWink 3.4s ease-in-out infinite}
    .hs-orbit{transform-origin:0 0;animation:hsOrbit 17s linear infinite}
    .hs-orbit-reverse{transform-origin:0 0;animation:hsOrbit 23s linear infinite reverse}
    .hs-softscan{animation:hsScan 6.4s ease-in-out infinite}
    @keyframes hsTrace{to{stroke-dashoffset:-108}}
    @keyframes hsBreathe{0%,100%{opacity:.22}50%{opacity:.86}}
    @keyframes hsWink{0%,100%{opacity:.17}35%,55%{opacity:.94}}
    @keyframes hsOrbit{to{transform:rotate(360deg)}}
    @keyframes hsScan{0%,100%{transform:translateY(0);opacity:.12}50%{transform:translateY(28px);opacity:.65}}
    @media(prefers-reduced-motion:reduce){
      .hs-tracer,.hs-breathe,.hs-wink,.hs-orbit,.hs-orbit-reverse,.hs-softscan{animation:none!important}
    }
    ]]></style><g aria-hidden="true" pointer-events="none">''']
    def trace(d, delay=0, width=2, opacity=.72):
        out.append(f'<path d="{d}" fill="none" stroke="{accent}" stroke-width="{width}" stroke-linecap="round" opacity="{opacity}" class="hs-tracer" style="animation-delay:{delay}s"/>')
    def dot(x, y, r=2.6, delay=0, cls="hs-breathe"):
        out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{accent}" opacity=".65" class="{cls}" style="animation-delay:{delay}s"/>')
    def ring(x, y, r, delay=0):
        out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{accent}" stroke-width="1.2" opacity=".45" class="hs-breathe" style="animation-delay:{delay}s"/>')
    def key(x, y, w=5, h=2, delay=0):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="1" fill="{accent}" class="hs-wink" style="animation-delay:{delay}s"/>')
    if index == 0:
        # Typing lights across the keyboard and a rotating tower fan.
        for i in range(12):
            key(444+i*9, 352, 6, 2, -i*.22)
        out.append('<g transform="translate(635 405)"><g class="hs-orbit">')
        for a in range(0, 360, 90):
            out.append(f'<path d="M0 -5L2 -2L0 0" transform="rotate({a})" fill="none" stroke="{accent}" stroke-width="1.4" stroke-linecap="round"/>')
        out.append('</g></g>')
        ring(827,422,13,-.7)
    elif index == 1:
        # Independent status indicators on each telemetry card (not extra metrics).
        for i,x in enumerate((40,354,668)):
            trace(f'M{x+205} 127H{x+267}V161', -i*1.2)
            ring(x+248,148,10,-i*.9);dot(x+248,148,3,-i*.9)
        trace('M62 519H463', -1.5, 1.4)
    elif index == 2:
        # Cursor activity and the terminal's left-hand signal rail.
        for i in range(3):
            dot(105+i*12,497,2.3,-i*.35,"hs-wink")
        trace('M49 155V477', -1.5, 1.3,.55)
        trace('M611 156H947', -2, 1.3,.55)
    elif index == 3:
        # Fine corner sweeps along asymmetric bento cards.
        for i,(x,y,d) in enumerate(((573,48,'h-30v23'),(930,45,'h-28v16'),(930,167,'h-28v16'),(367,291,'h-26v18'),(930,291,'h-26v18'))):
            trace(f'M{x} {y}{d}', -i*.9, 2.3)
            dot(x+4,y+4,2,-i*.65)
        trace('M443 525H941', -2, 1.2,.5)
    elif index == 4:
        # Animated engineering outline, with restrained registration pulses.
        trace('M40 124V106H960V531H40V475', -2.4, 2.2)
        for i,(x,y) in enumerate(((40,106),(960,106),(960,531),(40,531))):
            ring(x,y,10,-i*.8)
        trace('M525 174V505', -1.1, 1.6,.6)
    elif index == 5:
        # Soft highlight travelling through the editorial masthead.
        trace('M48 28H949', -1.2, 2.4,.9)
        trace('M48 203H953', -2.8, 1.6,.55)
        for i in range(3):
            dot(903+i*15,91,2.5,-i*.55)
        trace('M477 531H950', -3.1, 1.4,.5)
    elif index == 6:
        # Actual revolving decorative satellites, unrelated to the language data.
        out.append('<g transform="translate(273 321)"><g class="hs-orbit">')
        out.append(f'<circle cx="0" cy="-207" r="4.8" fill="{accent}"/><path d="M-8 -207Q0 -211 8 -207" fill="none" stroke="{accent}" opacity=".45"/>')
        out.append('</g><g class="hs-orbit-reverse">')
        out.append(f'<circle cx="118" cy="0" r="3.6" fill="{accent}" opacity=".72"/>')
        out.append('</g></g>')
        trace('M540 317H938', -2, 1.4,.6)
    elif index == 7:
        # Arcade cabinet marquee and two controller signal lights.
        for i,x in enumerate(range(48,953,28)):
            key(x,45,7,6,-i*.13)
        for i,x in enumerate((908,920,932)):
            dot(x,417,2.6,-i*.43,"hs-wink")
        trace('M51 113H949', -1.2,1.7,.65)
    out.append('</g>')
    return svg.replace('</svg>', ''.join(out)+'</svg>', 1)


def render(data, now):
    # Hourly layouts are independent of palette: 8 × 11 combinations,
    # and the daily/hourly seed varies decorative patterns as well.
    local = now.astimezone(IST) if now.tzinfo else now.replace(tzinfo=IST)
    index = (local.toordinal()*24 + local.hour) % len(LAYOUTS)
    if index == 0:
        svg = render_pixel(data, local).replace('<svg xmlns=', '<svg data-layout="PIXEL STUDIO" xmlns=', 1)
    else:
        svg = render_alternate(data, local, LAYOUTS[index])
    return field_note(motion_layer(svg, local, index), local, index)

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
