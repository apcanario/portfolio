import math, random
random.seed(11)
W,H=412,300
# peaks: (x,y,height,label,value) heights on a log scale of commits
peaks=[(300,120,1.00,'ACADEMY','1987'),(110,95,0.72,'GRV','256'),(205,215,0.58,'RSTR','89'),(70,225,0.50,'RLX','45'),(360,245,0.44,'WADO','28')]
def h(x,y):
    v=0
    for px,py,ph,_,_ in peaks:
        d2=((x-px)**2+(y-py)**2)
        v+=ph*math.exp(-d2/(2*(20+ph*30)**2))
    v+=0.035*math.sin(x/23.0+1.3)*math.cos(y/19.0)+0.02*math.sin((x+y)/11.0)
    return v
step=4
nx,ny=W//step+1,H//step+1
g=[[h(i*step,j*step) for i in range(nx)] for j in range(ny)]
def contour(level):
    segs=[]
    def ip(a,b,pa,pb):
        t=(level-a)/(b-a) if b!=a else .5
        return (pa[0]+(pb[0]-pa[0])*t, pa[1]+(pb[1]-pa[1])*t)
    for j in range(ny-1):
        for i in range(nx-1):
            c=[g[j][i],g[j][i+1],g[j+1][i+1],g[j+1][i]]
            p=[(i*step,j*step),((i+1)*step,j*step),((i+1)*step,(j+1)*step),(i*step,(j+1)*step)]
            pts=[]
            for k in range(4):
                a,b=c[k],c[(k+1)%4]
                if (a<level)!=(b<level): pts.append(ip(a,b,p[k],p[(k+1)%4]))
            if len(pts)==2: segs.append((pts[0],pts[1]))
            elif len(pts)==4: segs.append((pts[0],pts[1])); segs.append((pts[2],pts[3]))
    return segs
def topo(cls=''):
    out=[]
    levels=[0.06+0.072*k for k in range(13)]
    for n,l in enumerate(levels):
        d=" ".join(f"M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}" for a,b in contour(l))
        out.append(f'<path class="c{" idx" if n%4==0 else ""}" d="{d}"/>')
    marks=[]
    for px,py,ph,lab,val in peaks:
        marks.append(f'<g class="pk"><path d="M{px-4} {py}h8M{px} {py-4}v8"/><text x="{px+7}" y="{py-5}">{lab}</text><text class="v" x="{px+7}" y="{py+7}">{val}</text></g>')
    return f'<svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice">'+"".join(out)+"".join(marks)+'</svg>'
T=topo()
rows=[("01","ACADEMY","Learning system","239 units / 13 courses"),("02","GRV","Instrument","50 min to first sound"),("03","RSTR","Generator","14 min to prototype"),("04","RLX","Arcade","5 games built, 2 kept"),("05","WADO","Handbook","2 days to live / 73 versions")]
def phone(theme):
    r="".join(f'<a class="row"><span class="n">{n}</span><span class="nm">{nm}</span><span class="k">{k}</span><span class="f">{f}</span><span class="ar">&#8599;</span></a>' for n,nm,k,f in rows)
    return f'''<div class="ph {theme}">
  <div class="bar"><span>PC / PORTFOLIO</span><span>41.15N 8.63W</span><span class="tg">{'LIGHT' if theme=='l' else 'DARK'}</span></div>
  <div class="hero">
    <p class="lab">PRODUCT STRATEGY / AI ORCHESTRATION</p>
    <h1>I build<br>the tools<br>I can't<br><em>find.</em></h1>
  </div>
  <div class="map">{T}<div class="cap"><b>FIG. 01</b> TERRAIN. ONE PEAK PER PROJECT. HEIGHT FROM COMMITS, LOG SCALE.</div></div>
  <div class="blk"><span class="big">05</span><span class="bt">PRODUCTS I WANTED,<br>SPECIFIED AND SHIPPED.<br>AI DID THE TYPING.<br>BUILT FOR ME. SHARED<br>WITH THE WORLD FOR FREE.</span></div>
  <div class="hd"><span>WORK</span><span>05 / 05</span></div>
  <div class="rows">{r}</div>
  <div class="brief">
    <div class="hd2"><span>CASE 04 / RLX</span><span>BRIEF</span></div>
    <div class="h2w"><h2>Defined by what it refuses to have.</h2><svg class="seal" viewBox="0 0 100 100"><circle cx="50" cy="50" r="46"/><circle cx="50" cy="50" r="33"/><path id="sp" d="M50 50m-39.5 0a39.5 39.5 0 1 1 79 0a39.5 39.5 0 1 1 -79 0" fill="none" stroke="none"/><text><textPath href="#sp">NO SCORE / NO SETTINGS / NO SOUND / NO WAY TO LOSE /</textPath></text><text class="m" x="50" y="47" text-anchor="middle">ONE</text><text class="m" x="50" y="60" text-anchor="middle">THUMB</text></svg></div>
    <div class="st"><div><b>13 MIN</b><i>idea to first screen</i></div><div><b>17 H</b><i>idea to Android app</i></div><div><b>5&#8594;2</b><i>games built, kept</i></div></div>
    <div class="dec"><span class="vd ok">HELD</span><p><b>Nothing on screen but the game.</b> Given up: any way to show progress or teach a gesture.</p></div>
    <div class="dec"><span class="vd no">NEEDS WORK</span><p><b>Five games before one was lived with.</b> Given up: two days of build on games that were archived.</p></div>
  </div>
</div>'''
css='''
@font-face{font-family:Archivo;src:url(archivo.woff2);font-weight:100 900;font-stretch:62% 125%}
@font-face{font-family:SM;src:url(sm4.woff2);font-weight:400}@font-face{font-family:SM;src:url(sm7.woff2);font-weight:700}
*{box-sizing:border-box;margin:0;padding:0}
body{background:#8a8780;display:flex;gap:28px;padding:28px;width:max-content;font-family:Archivo,sans-serif}
.ph{width:412px;--or:#FF5A1F}
.ph.l{--bg:#EFECE3;--ink:#161614;--mid:#6f6c64;--ln:#161614;--topo:#161614;--card:#E4E0D5}
.ph.d{--bg:#131311;--ink:#ECE8DE;--mid:#9a968b;--ln:#ECE8DE;--topo:#ECE8DE;--card:#1d1d1a}
.ph{background:var(--bg);color:var(--ink)}
.bar{display:flex;justify-content:space-between;align-items:center;font:700 10px/1 SM;letter-spacing:.08em;padding:12px 14px;border-bottom:3px solid var(--ln)}
.bar .tg{background:var(--ink);color:var(--bg);padding:4px 6px}
.hero{padding:22px 14px 16px}
.lab{font:700 10px/1 SM;letter-spacing:.12em;color:var(--or);margin-bottom:14px}
h1{font-weight:900;font-stretch:68%;font-size:92px;line-height:.84;letter-spacing:-.02em;text-transform:uppercase}
h1 em{font-style:normal;color:var(--or)}
.map{position:relative;border-top:3px solid var(--ln);border-bottom:3px solid var(--ln);height:300px;overflow:hidden}
.map svg{position:absolute;inset:0;width:100%;height:100%}
.map .c{fill:none;stroke:var(--topo);stroke-width:.7;opacity:.55}
.map .c.idx{stroke-width:1.5;opacity:.9}
.map .pk path{stroke:var(--or);stroke-width:2.2;fill:none}
.map .pk text{font:700 9px SM;fill:var(--ink);letter-spacing:.06em;paint-order:stroke;stroke:var(--bg);stroke-width:3px}
.map .pk text.v{fill:var(--or)}
.cap{position:absolute;left:0;bottom:0;background:var(--bg);font:400 8.5px/1.35 SM;letter-spacing:.06em;padding:6px 8px;border-top:3px solid var(--ln);border-right:3px solid var(--ln);max-width:74%}
.cap b{color:var(--or)}
.blk{background:var(--or);color:#161614;display:grid;grid-template-columns:auto 1fr;gap:14px;align-items:end;padding:10px 14px 12px}
.blk .big{font-weight:900;font-stretch:62%;font-size:120px;line-height:.78;letter-spacing:-.03em}
.blk .bt{font:700 11px/1.35 SM;letter-spacing:.06em;padding-bottom:4px}
.hd,.hd2{display:flex;justify-content:space-between;font:700 10px/1 SM;letter-spacing:.12em;padding:12px 14px;border-bottom:3px solid var(--ln)}
.hd{border-top:3px solid var(--ln)}
.row{display:grid;grid-template-columns:30px 1fr auto;grid-template-areas:"n nm ar" "n k ar" "n f ar";column-gap:8px;padding:12px 14px;border-bottom:1.5px solid var(--ln);align-items:center}
.row .n{grid-area:n;font:700 11px SM;color:var(--or);align-self:start;padding-top:8px}
.row .nm{grid-area:nm;font-weight:900;font-stretch:72%;font-size:44px;line-height:.9;letter-spacing:-.01em}
.row .k{grid-area:k;font:700 9.5px SM;letter-spacing:.12em;text-transform:uppercase;color:var(--mid);margin-top:6px}
.row .f{grid-area:f;font:400 11px SM;margin-top:3px}
.row .ar{grid-area:ar;font-weight:900;font-size:34px;color:var(--or)}
.brief{border-top:3px solid var(--ln);margin-top:22px}
.h2w{display:grid;grid-template-columns:1fr 92px;gap:6px;align-items:center;padding:14px 14px 12px}
.brief h2{font-weight:900;font-stretch:75%;font-size:36px;line-height:.92;text-transform:uppercase;letter-spacing:-.01em}
.seal{width:92px;height:92px;transform:rotate(-12deg)}.seal circle{fill:none;stroke:var(--or);stroke-width:2.5}.seal text{font:700 6.6px SM;fill:var(--or);letter-spacing:.05em}.seal text.m{font:900 13px Archivo;font-stretch:70%}
.st{display:grid;grid-template-columns:1fr 1fr 1fr;border-top:3px solid var(--ln);border-bottom:3px solid var(--ln)}
.st div{padding:10px 10px 12px;border-right:1.5px solid var(--ln)}.st div:last-child{border-right:0}
.st b{display:block;font-weight:900;font-stretch:70%;font-size:30px;line-height:1;color:var(--or)}
.st i{font:400 9px/1.3 SM;font-style:normal;text-transform:uppercase;letter-spacing:.06em;display:block;margin-top:5px}
.dec{display:grid;grid-template-columns:86px 1fr;gap:10px;padding:12px 14px;border-bottom:1.5px solid var(--ln);align-items:start}
.vd{font:700 9px/1 SM;letter-spacing:.1em;padding:5px 6px;text-align:center;border:1.5px solid var(--ln)}
.vd.ok{background:var(--ink);color:var(--bg)}
.vd.no{background:var(--or);color:#161614;border-color:var(--or)}
.dec p{font-size:13.5px;line-height:1.35;font-stretch:95%}.dec b{font-weight:800}
'''
open('style.html','w').write(f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{css}</style></head><body>{phone("l")}{phone("d")}</body></html>')
