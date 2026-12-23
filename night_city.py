"""Render the public profile's contribution calendar with only Python's standard library."""
from datetime import datetime, timedelta, timezone, date
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen


def fetch_days():
    now = datetime.now(timezone.utc)
    def github(query, **params):
        params["login"] = os.environ["PROFILE"]
        req = Request("https://api.github.com/graphql",
                      data=json.dumps(dict(query=query, variables=params)).encode(),
                      headers={"Authorization": "Bearer " + os.environ["GH_TOKEN"],
                               "Content-Type": "application/json"})
        with urlopen(req, timeout=30) as response:
            payload = json.load(response)
        if payload.get("errors"):
            raise RuntimeError(payload["errors"])
        return payload["data"]["user"]
    created = github("query($login:String!){user(login:$login){createdAt}}")
    first = date.fromisoformat(created["createdAt"][:10])
    query = """query($login:String!, $start:DateTime!, $end:DateTime!) {
      user(login:$login) {
        contributionsCollection(from:$start, to:$end) {
          contributionCalendar { weeks { contributionDays { date contributionCount } } }
        }
      }
    }"""
    days = []
    start = first
    while start <= now.date():
        end = min(start + timedelta(days=363), now.date())
        until = now.strftime("%Y-%m-%dT%H:%M:%SZ") if end == now.date() else f"{end}T23:59:59Z"
        data = github(query, start=f"{start}T00:00:00Z", end=until)
        weeks = data["contributionsCollection"]["contributionCalendar"]["weeks"]
        counts = {d["date"]: d["contributionCount"] for w in weeks for d in w["contributionDays"]}
        while start <= end:
            day = start.isoformat()
            days.append((day,counts[day]))
            start += timedelta(days=1)
    return days


def stats(history):
    current = best = run = 0
    now_end = best_end = None
    for i,(day,n) in enumerate(history):
        run = run+1 if n else 0
        if run > best:
            best,best_end = run,i
        if n and i >= len(history)-2:
            current,now_end = run,i
    def period(end,length):
        if not length: return '--'
        a,b = history[end-length+1][0][5:].replace('-','/'),history[end][0][5:].replace('-','/')
        return a if length==1 else a+' - '+b
    return [(sum(n for _,n in history),'TOTAL CONTRIBUTIONS','SINCE '+history[0][0].replace('-','/')),
            (current,'CURRENT STREAK',period(now_end,current)),
            (best,'LONGEST STREAK',period(best_end,best))]


def render(history):
    if not history:
        raise ValueError("No contribution history")
    days = history[-30:]
    while len(days)<30:
        days.insert(0,((date.fromisoformat(days[0][0])-timedelta(days=1)).isoformat(),0))
    dates = [date.fromisoformat(d) for d, _ in days]
    values = [v for _, v in days]
    if len(days) != 30 or any(type(v) != int or v < 0 for v in values) or any(
            d != dates[0] + timedelta(days=i) for i, d in enumerate(dates)):
        raise ValueError("Expected 30 consecutive days")
    summary=stats(history)
    cream,accent,muted="#ddd9c9","#ff875c","#969db9"
    svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 630" shape-rendering="crispEdges">',
         f'<title>{summary[0][0]} all time, {summary[1][0]} current streak, {summary[2][0]} longest streak. {sum(values)} contributions from {dates[0]} to {dates[-1]}. Peak: {max(values)}</title>',
         '<rect width="960" height="630" fill="#101427"/>',
         """<style>
@keyframes ride{from{transform:translateX(-384px)}to{transform:translateX(1056px)}}
@keyframes wag{0%,50%{transform:translateY(0)}51%,100%{transform:translateY(-3px)}}
@keyframes glint{0%,100%{opacity:.36}50%{opacity:1}}
@keyframes trail{0%,68%{opacity:0;transform:translate(110px,-19px)}72%{opacity:1}85%,100%{opacity:0;transform:translate(-140px,19px)}}
@media (prefers-reduced-motion:no-preference){
.spark0{animation:glint 4s linear infinite}.spark1{animation:glint 4s -2s linear infinite}#meteor{animation:trail 8s linear infinite}
#train{animation:ride 8s linear infinite}
#tail{animation:wag 1.3s steps(1) infinite}
}</style><defs><clipPath id="crop"><rect width="960" height="222"/></clipPath></defs>"""]
    glyphs=dict(zip("0123456789/ABCDEFGHILMNORSTUVY ",[
        "75557","26227","71747","71717","55711","74717","74757","71111","75757","75717","11244",
        "25755","65656","74447","65556","74647","74644","74557","55755","72227","44447","57755","65555","75557","65655","74717","72222","55557","55552","55222","00000"]))
    def label(x,y,string,c=cream,size=3):
        path=[]
        for ch in string:
            for row,bits in enumerate(glyphs[ch]):
                for col in range(3):
                    if int(bits,16)&(4>>col):
                        path.append(f'M{x+size*col} {y+row*size}h{size}v{size}h-{size}z')
            x+=4*size
        svg.append(f'<path fill="{c}" d="{"".join(path)}"/>')
    import random, math
    rng=random.Random(811)
    glyphs.update({'K':'55655','-':'00700',',':'00022'})
    add=svg.append
    add("""<defs>
    <linearGradient id="sky" x2="0" y2="1">
    <stop stop-color="#060a20"/><stop offset=".43" stop-color="#111737"/><stop offset=".7" stop-color="#293066"/><stop offset=".86" stop-color="#855788"/><stop offset="1" stop-color="#ed8982"/></linearGradient>
    <radialGradient id="haze"><stop stop-color="#8d65ee" stop-opacity=".26"/><stop offset="1" stop-color="#7364d4" stop-opacity="0"/></radialGradient>
    <radialGradient id="heat"><stop stop-color="#fd652c" stop-opacity=".45"/><stop offset="1" stop-color="#e55322" stop-opacity="0"/></radialGradient>
    <radialGradient id="mist"><stop stop-color="#518cff" stop-opacity=".26"/><stop offset="1" stop-color="#60acff" stop-opacity="0"/></radialGradient>
    <linearGradient id="shade"><stop stop-color="#101427" stop-opacity=".9"/><stop offset=".48" stop-color="#101427" stop-opacity=".78"/><stop offset="1" stop-color="#101427" stop-opacity="0"/></linearGradient></defs><rect width="960" height="540" fill="url(#sky)"/>
    <ellipse cx="570" cy="208" rx="515" ry="68" transform="rotate(-15 570 208)" fill="url(#haze)"/>""")
    add('<rect y="341" width="106" height="199" fill="url(#shade)"/><style>@keyframes hover{0%,100%{transform:translateY(0)}50%{transform:translateY(-5px)}}@media (prefers-reduced-motion:no-preference){.planet{animation:hover 4s ease-in-out infinite}.crescent{animation:hover 4s -2s ease-in-out infinite}}</style>')
    def center(x,y,text,c,size):
        label(x-(len(text)*4-1)*size/2,y,text,c,size)
    def star(x,y,s,c):
        add(f'<path fill="{c}" d="M{x-s*3} {y}h{s*7}v{s}h-{s*7}zM{x} {y-s*3}h{s}v{s*7}h-{s}zM{x-s} {y-s}h{s*3}v{s*3}h-{s*3}z"/>')
    def pixel(x,y,s,c):
        add(f'<rect x="{x}" y="{y}" width="{s}" height="{s}" fill="{c}"/>')
    # Distant stars and the diagonal band of the Milky Way.
    for j in range(1150):
        x=rng.randrange(960)
        y=rng.randrange(430) if j<520 else int(360-x*.27+rng.gauss(0,21))
        if y<0 or (117<y<244 and min(abs(x-a) for a in (165,480,795))<122) or 294<y<326:continue
        pixel(x,y,1 if j%5 else 2,rng.choice(['#444675','#454976','#68619c','#666da9','#a2a9e6']))
    for idx,pts in enumerate([[(0,116),(32,75),(56,78),(90,26),(134,14)],[(262,34),(305,69),(332,130),(309,166),(352,217),(384,205)],[(558,17),(598,47),(662,53),(640,95),(598,47)],[(865,12),(885,40),(926,49),(904,87),(958,106)],[(10,211),(56,257),(117,249),(143,273)],[(891,253),(915,212),(945,188)]]):
        add('<polyline fill="none" stroke="#515688" stroke-width="1" points="'+' '.join(f'{x},{y}' for x,y in pts)+'"/>')
        for j,(x,y) in enumerate(pts):
            add(f'<g class="spark{(j+idx)%2}">')
            star(x,y,1 if j!=1 else 2,'#a5bcff' if j%2 else cream)
            add('</g>')
    for x,y in [(246,90),(402,83),(361,34),(566,108),(690,200),(735,48),(874,114),(269,271),(36,158),(534,259),(828,262)]:
        add(f'<g class="spark{x%2}">')
        star(x,y,1.5,'#ffedbb')
        add('</g>')
    add('<g id="meteor">')
    for j in range(20):
        add(f'<rect x="{673+4*j}" y="{271-j}" width="4" height="2" fill="{["#ffefbb","#ef946f","#cc7b88","#916292","#634e8e"][j//4]}"/>')
    star(673,271,1,'#fff1cd')
    add('</g>')
    # Five columns per digit, one byte per row.
    digits=['0e11131519110e','040c040404040e','0e11010204081f','1e01010e01011e','02060a121f0202','1f10101e01011e','0e10101e11110e','1f010204080808','0e11110e11110e','0e11110f01010e']
    def big(cx,n,c):
        s=str(n)
        scale=min(7,224//(6*len(s)))
        x=cx-(len(s)*6-1)*scale/2
        for ch in s:
            for row,bits in enumerate(bytes.fromhex(digits[int(ch)])):
                for col in range(5):
                    if bits&(16>>col):
                        pixel(x+col*scale,148+(row-3.5)*scale,scale,c)
            x+=6*scale
    for idx,(n,title,period) in enumerate(summary):
        cx=165+315*idx
        tone=['#bcabff','#ffa069','#8bdcff'][idx]
        add(f'<g transform="translate({cx} 68)"><circle r="78" fill="url(#{["haze","heat","mist"][idx]})"/>')
        add('<g class="'+['planet','fire','crescent'][idx]+'">')
        if idx==0:
            for front in (False,True):
                if not front:
                    for y in range(-10,11):
                        for x in range(-10,11):
                            if x*x+y*y>104:continue
                            shade=['#7866cb','#9783ec','#c7afff','#aa92fc','#816ad6'][((y+x//4)//3)%5]
                            if x+y>6:shade='#53479e' if x+y<11 else '#372c77'
                            if x+y<-10:shade='#f3d9ff'
                            pixel(x*3-1.5,y*3-1.5,3,shade)
                else:
                    for j in range(340):
                        a=2*math.pi*j/340
                        x=round(25*math.cos(a))
                        y=round(5*math.sin(a)-x*.32)
                        if x*x+y*y<252 and math.sin(a)<0:continue
                        pixel(x*2-1,y*2-1,3,'#ffe3bf' if math.sin(a)>0 else '#ac89d7')
        elif idx==1:
            for y in range(-14,13):
                for x in range(-12,13):
                    if (x*x/105+(y-3)**2/95<1 or
                        (-14<=y<=3 and abs(x-round(3*math.sin(y*.34)))<=(y+14)*.45) or
                        (-6<=y<=4 and 8-(y+6)*.5<=x<=8+(y+6)*.2) or
                        (-4<=y<=5 and -10<=x<=-10+(y+4)*.65)):
                        shade='#f35038' if y<0 or abs(x)>7 else '#ff8b39'
                        if (x*x/39+(y-6)**2/40<1 or (-3<=y<6 and abs(x-1)<(y+4)*.6)):shade='#ffcb59'
                        if x*x/14+(y-9)**2/19<1:shade='#fff6bc'
                        pixel(x*3-1.5,y*3-1.5,3,shade)
            for x,y in [(-22,-29),(25,-35),(34,-13),(-32,-17)]:pixel(x,y,4,'#ff9955')
        else:
            for y in range(-11,12):
                for x in range(-11,12):
                    if x*x+y*y<130 and (x-5)**2+(y+4)**2>98:
                        pixel(x*3-1.5,y*3-1.5,3,'#f2fbff' if x-y<-12 else '#acf0fc' if x+y<4 else '#68aee8')
            star(13,-10,3,'#fff1a9')
            star(32,-28,1.5,'#ffd687')
        add('</g></g>')
        big(cx,n,'#fff1dc' if idx!=1 else '#ff9e63')
        center(cx,190,title,tone,3)
        center(cx,219,period,'#c1c7e6',2.5)
    add('<g transform="translate(0 280)">')
    total=str(sum(values))
    label(926-12*(len(total)+14),22,total,accent)
    label(773,22,'CONTRIBUTIONS')
    label(926-12*(len(total)+24),22,'30 DAYS /',muted)
    # Align the tallest building with the cat and scale the axis in whole units.
    peak=values.index(max(values))
    scale=max(1,(max(values)+39)//40)
    svg.append('<g transform="translate(0 48)">')
    import random
    rng=random.Random(333)
    def box(x,y,w,h,c):
        svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
    for k in range(103):
        x,y=rng.randrange(65,928),rng.randrange(7,155)
        box(x,y,2,2,rng.choice(['#586382','#353957','#969db9']))
        if k%14==0:
            box(x-2,y,6,2,cream)
            box(x,y-2,2,6,cream)
    moon=300 if peak>10 else 650
    for layer,c in enumerate(['#1c2340','#292e50']):
        x=63
        while x<923:
            w=rng.randrange(9,28)
            h=rng.randrange(18,88)-layer*15
            box(x,222-h,w,h,c)
            if rng.random()<.5: box(x+3,210-h,2,12,c)
            for z in range(4,h-4,7):
                if rng.random()<.45:box(x+4,222-h+z,3,2,'#414569')
            x+=w+2
    for tick in range(0,41,5):
        n=str(tick*scale)
        y=222-4*tick
        size=3 if len(n)<=3 else 2
        label(46-4*size*len(n),y-5*size//2,n,'#f1ecfa' if tick%10==0 else '#c3c9e9',size)
        svg.append(f'<path d="M51 {y}h6v1h-6z" fill="#79808a"/>')
        if tick%10==0 and tick:
            svg.append(f'<path d="M64 {y}H926" stroke="#aaaaca" stroke-dasharray="7 5"/>')
    for r,w in enumerate([4,8,10,10,12,12,12,12,10,10,8,4]):
        box(moon-w*3,28+6*r,w*6,6,'#ffce8c' if r<8 else '#f6a36f')
    for dx,y,w in [(-60,80,52),(-44,76,18),(4,90,60),(28,86,20)]:
        box(moon+dx,y,w,4,'#343552')
    svg.append('<g clip-path="url(#crop)">')
    for i,v in enumerate(values):
        x=64+29*i
        height=(v+scale-1)//scale
        y=222-height*4
        svg.append(f'<g class="bar" style="animation-delay:{i*.045:.3f}s"><title>{dates[i]}: {v}</title>')
        if v:
            hot=i==peak
            box(x-1,y,24,height*4,'#a34442' if hot else ['#48528a','#395f79','#63568a'][i%3])
            box(x+17,y,6,height*4,'#673449' if hot else '#31385b')
            box(x-2,y,26,2,accent if hot else '#afbade')
            for j in range(height):
                for lane in range(3):
                    lit=rng.random()<.52
                    shade=('#ffde89' if hot else ['#9de0ea','#fbce92','#d2bcff'][i%3]) if lit else '#222842'
                    box(x+1+lane*6,219-j*4,4,2,shade)
        if i==peak and v:
            svg.append(f'<g transform="translate({x} {y-28})" fill="{accent}"><path d="M0 0h3v3h3v3h9V3h3V0h3v15h-3v6h3v6H0v-6h3v-6H0zM18 24h12v3H18z"/><path id="tail" d="M27 27v-9h3v-6h6v3h-3v6h-3v6z"/><path fill="#101427" d="M3 9h3v3H3zM12 9h3v3h-3z"/></g>')
        svg.append('</g>')
    svg.append('</g>')
    box(62,222,898,5,'#161d34')
    svg.append('<g transform="translate(0 5)">')
    # Elevated maglev, with a moving reflection on the fixed rail.
    box(0,228,960,28,'#0c1026')
    box(62,217,898,2,'#7c7296')
    for x in range(0,960,58):
        box(x,256,8,12,'#282e4f')
        box(x-4,256,16,4,'#3d4366')
        box(x+1,258,2,8,'#484c78')
        box(x+26,255,7,2,'#886aaf')
    box(0,253,960,2,'#596697')
    add("""<defs>
    <linearGradient id="wake"><stop stop-color="#ec338d" stop-opacity="0"/><stop offset="1" stop-color="#ff64ab"/></linearGradient>
    <linearGradient id="beam"><stop stop-color="#66faff"/><stop offset="1" stop-color="#58cfff" stop-opacity="0"/></linearGradient>
    <linearGradient id="underglow"><stop stop-color="#764ac9" stop-opacity="0"/><stop offset=".55" stop-color="#9558ff"/><stop offset=".9" stop-color="#48d2ff"/><stop offset="1" stop-color="#48d2ff" stop-opacity="0"/></linearGradient>
    </defs><g id="train">""")
    box(-84,243,97,2,'url(#wake)')
    box(-49,247,75,1,'url(#wake)')
    box(-26,252,358,2,'url(#underglow)')
    box(312,244,68,2,'url(#beam)')
    box(308,247,43,1,'url(#beam)')
    box(20,235,268,12,'#545188')
    for x in (17,109,201):
        box(x,230,89,19,'#343167')
        box(x+2,228,83,2,'#8881bf')
        box(x,232,89,10,'#141934')
        box(x+1,243,87,2,'#49efff')
        box(x+4,249,81,2,'#12122c')
        box(x+6,249,23,1,'#d762ff')
        box(x+57,249,23,1,'#d762ff')
        for j in range(9):
            xx=x+4+j*9
            if j in (1,7):
                box(xx-1,231,8,17,'#56508d')
                box(xx,234,5,6,'#d6e9ff')
                box(xx+2,233,1,15,'#1f2243')
            else:
                box(xx,234,6,6,'#5067bf')
                box(xx,234,6,4,['#6cdbff','#a797ef','#b6faff'][j%3])
        box(x+37,227,21,1,'#d487fb')
    add("""<path fill="#6d6db0" d="M17 230H12v3H8v4H4v3H0v7h5v2h12zM286 228h9v2h5v2h4v3h4v3h5v2h5v2h5v2h4v3h-5v2h-36z"/>
    <path fill="#181d43" d="M289 231h7v2h5v3h4v3h4v2h-20zM17 233h-4v3H9v3H6v2h11z"/>
    <path fill="#64ebff" d="M286 243h21v-2h7v2h-5v2h-23zM294 232h4v2h3v2h-4v-2h-3z"/>
    <path fill="#ebffff" d="M311 244h13v2h-13z"/>
    <path fill="#ff609b" d="M0 243h14v2H0zM13 230h9v2h-9z"/>
    </g>""")
    svg.append('</g>')
    for i in range(30):
        if i in (0,7,14,21,29):
            label(max(35,min(870,46+29*i)),278,dates[i].strftime('%m/%d'),muted)
    return "\n".join(svg+['</g></g></svg>'])


if __name__ == "__main__":
    image = render(fetch_days())
    Path("assets").mkdir(exist_ok=True)
    Path("assets/night-city.svg").write_text(image, encoding="utf-8")
