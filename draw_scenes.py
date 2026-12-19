"""Draw the animated pixel-art scenes for athebear's GitHub profile.
Run with Python 3.9+ from the repository root. No external images or libraries.
"""
from pathlib import Path
from collections import defaultdict
from html import escape
import math as m
import random

OUT = Path('assets')
OUT.mkdir(exist_ok=True)
rng = random.Random(17)
ri = rng.randint
pick = rng.choice
pieces = []
styles = []
defs = []
put = pieces.append

def reset(seed):
    rng.seed(seed)
    pieces.clear()
    styles.clear()
    defs.clear()

def color(c):
    return c if c.startswith(('url', '#', 'none')) else '#' + c

def mix(a,b,f):
    return ''.join('%02x' % round(int(a[i:i+2],16)*(1-f)+int(b[i:i+2],16)*f) for i in range(0,6,2))

def gradient(name,colors,horizontal=False):
    coords='x2="1" y2="0"' if horizontal else 'x2="0" y2="1"'
    defs.append(f'<linearGradient id="{name}" {coords}>'+''.join(f'<stop offset="{round(100*i/(len(colors)-1))}%" stop-color="{color(c)}"/>' for i,c in enumerate(colors))+'</linearGradient>')
    return 'url(#'+name+')'

def rect(x,y,w,h,c,extra=''):
    if w>0 and h>0: put(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color(c)}"{extra}/>')

def path(d,c,extra=''):
    put(f'<path d="{d}" fill="{color(c)}"{extra}/>')

def group(attrs=''):
    put('<g'+(' '+attrs if attrs else '')+'>')

def end(): put('</g>')

def animate(name,seconds,frames,ease='linear',delay=0):
    styles.append(f'.{name}{{animation:{name} {seconds}s {ease} {delay}s infinite}}@keyframes {name}{{{frames}}}')

def move(name,seconds,xy,ease='linear',delay=0):
    animate(name,seconds,''.join(f'{p}%{{transform:translate({x}px,{y}px)}}' for p,x,y in xy),ease,delay)

def begin(name, x=0, y=0, scale=1):
    group(f'transform="translate({x} {y}) scale({scale})"')
    group(f'class="{name}"')

def finish(): end(); end()

def save(file,w,h,title,radius=5,z=3):
    css=''.join(styles)+'@media (prefers-reduced-motion:reduce){*{animation:none!important}}'
    s=(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w*z}" height="{h*z}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">'
       f'<title>{escape(title)}</title><defs><clipPath id="frame"><rect width="{w}" height="{h}" rx="{radius}"/></clipPath>'
       +''.join(defs)+'</defs><style>'+css+'</style><g clip-path="url(#frame)" shape-rendering="crispEdges">'+''.join(pieces)+'</g></svg>\n')
    from xml.etree import ElementTree
    ElementTree.fromstring(s)
    (OUT/file).write_text(s,encoding='utf-8')
    print(file,len(s.encode()))

class Pixels:
    """Compress a hand-drawn pixel layer into compound paths grouped by ink."""
    def __init__(self): self.rows=defaultdict(dict)
    def dot(self,x,y,c): self.rows[int(y)][int(x)]=c
    def box(self,x,y,w,h,c):
        for j in range(y,y+h):
            for i in range(x,x+w): self.dot(i,j,c)
    def line(self,x,y,u,v,c):
        n=max(1,abs(u-x),abs(v-y))
        for i in range(n+1): self.dot(round(x+(u-x)*i/n),round(y+(v-y)*i/n),c)
    def disk(self,x,y,r,c,ry=None):
        ry=ry or r
        for j in range(-ry,ry+1):
            dx=round(r*(1-(j/ry)**2)**.5)
            self.box(x-dx,y+j,2*dx+1,1,c)
    def draw(self):
        inks=defaultdict(list)
        for y,row in sorted(self.rows.items()):
            last=None
            for x in sorted(row):
                v=row[x]
                if last is not None and (x!=prev+1 or last!=v):
                    inks[last].append(f'M{a} {y}h{prev+1-a}v1H{a}Z')
                    last=None
                if last is None: a=x
                last=v; prev=x
            if last is not None: inks[last].append(f'M{a} {y}h{prev+1-a}v1H{a}Z')
        for ink,parts in inks.items(): path(''.join(parts),ink)

def sprite(rows,palette,x=0,y=0):
    layer=Pixels()
    for j,row in enumerate(rows.strip('\n').splitlines()):
        for i,c in enumerate(row):
            if c in palette: layer.dot(x+i,y+j,palette[c])
    layer.draw()

# A hand-lettered seven-row bitmap alphabet. Lowercase uses a five-row x-height.
glyphs={
'A':'0e11111f111111','B':'1e11111e11111e','C':'0f10101010100f','D':'1e11111111111e',
'E':'1f10101e10101f','F':'1f10101e101010','G':'0e11101711110f','H':'1111111f111111',
'I':'0e04040404040e','J':'0702020212120c','K':'11121418141211','L':'1010101010101f',
'M':'111b1515111111','N':'11191915131311','O':'0e11111111110e','P':'1e11111e101010',
'Q':'0e11111115120d','R':'1e11111e141211','S':'0f10100e01011e','T':'1f040404040404',
'U':'1111111111110e','V':'11111111110a04','W':'1111111515150a','X':'11110a040a1111',
'Y':'11110a04040404','Z':'1f01020408101f','0':'0e11131519110e','1':'040c040404040e',
'2':'0e11010204081f','3':'1e01010e01011e','4':'02060a121f0202','5':'1f10101e01011e',
'6':'0e10101e11110e','7':'1f010204080808','8':'0e11110e11110e','9':'0e11110f01010e',
' ':'00000000000000','+':'0004041f040400','-':'0000000e000000','.':'00000000000606',
'/':'01010204081010',':':'00060000000600','>':'00080402040800','!':'04040404040004',
'i':'04000c0404040e','n':'00001e11111111','r':'00001619101010','a':'00000e010f110f',
'o':'00000e1111110e','g':'00000f1111110f010e','e':'00000e111f100e','t':'08081e08080906',
'h':'10101e11111111','b':'10101e1111111e','u':'0000111111130d','m':'00001a15151515',
's':'00000f100e011e','l':'0c04040404040e','p':'00001e1111111e1010','v':'00001111110a04',
'c':'00000f1010100f','d':'01010f1111110f','y':'0000111111110f010e','w':'0000111115150a',
'x':'0000110a040a11','f':'0609091e080808','k':'101011121c1211','j':'02000602020202120c',
}
def lettering(text,x,y,size,ink,thick=0,track=1):
    pix=Pixels()
    cursor=0
    for ch in text:
        code=bytes.fromhex(glyphs[ch])
        xs=[i for i in range(5) if any(n&(16>>i) for n in code)] or [0,2]
        for j,row in enumerate(code):
            for i in xs:
                if row&(16>>i): pix.dot(cursor+i-min(xs),j,ink)
        cursor+=max(xs)-min(xs)+1+track
    group(f'transform="translate({x} {y}) scale({size})"')
    if thick: group(f'stroke="{color(ink)}" stroke-width="{thick}"')
    pix.draw()
    if thick:end()
    end()

def star(x,y,c='fff9ce',r=2):
    path(f'M{x-r} {y}h{r*2+1}v1h-{r*2+1}ZM{x} {y-r}h1v{2*r+1}h-1Z',c)

def sparkles(coords,c='ffffdc'):
    for i in range(3):
        name=f'glint{i}'
        animate(name,3.7+i*.63,'0%,14%,100%{opacity:.25}35%,54%{opacity:1}72%{opacity:.45}',delay=-i*1.5)
        group(f'class="{name}"')
        for x,y,r in coords[i::3]: star(x,y,c,r)
        end()

def halo(name,x,y,r,col,opacity):
    defs.append(f'<radialGradient id="{name}"><stop stop-color="#{col}" stop-opacity="{opacity}"/><stop offset="1" stop-color="#{col}" stop-opacity="0"/></radialGradient>')
    rect(x-r,y-r,2*r,2*r,'url(#'+name+')')

def cloud(x,y,w,h,c,shade,light):
    p=Pixels()
    p.box(x,y,w,2,shade)
    p.box(x+2,y-1,w-5,2,c)
    for i in range(w//6):
        a=ri(4,w-4)
        b=max(2,int(h*(1-abs(a/w-.53)*1.7)*rng.uniform(.4,1.2)))
        p.box(x+a-3,y-b,6,b,c)
        p.box(x+a-2,y-b-1,4,1,light)
        if i%2==0:p.box(x+a-4,y+1,ri(3,7),1,shade)
    p.box(x-4,y+1,3,1,light)
    p.box(x+w+2,y+2,6,1,light)
    p.draw()

def ridge(w,line,base,col,rough=1):
    """Stepped ridgeline through the given mountain peaks."""
    pts=[]; idx=0; noise=0
    for x in range(w+1):
        if idx+2<len(line) and x>line[idx+1][0]:idx+=1
        a,b=line[idx];c,d=line[idx+1]
        noise=.72*noise+rng.uniform(-rough,rough)
        y=round(b+(d-b)*(x-a)/(c-a)+noise)
        pts.append(y)
    s=f'M0 {base}V{pts[0]}'
    for x,v in enumerate(pts[1:],1):
        if v!=pts[x-1]: s+=f'H{x}V{v}'
    path(s+f'H{w}V{base}Z',col)
    return pts

def ripple(w,y,h,x,shine,colors,n):
    for i in range(2):
        cls='water'+str(i)
        move(cls,3.8+2*i,[(0,-2,0),(50,3,0),(100,-2,0)],'steps(5)', -i)
        group(f'class="{cls}"')
        p=Pixels()
        for _ in range(n//2):
            j=ri(0,h-1); a=ri(0,w)
            p.box(a,y+j,ri(1,7+j//4),1,pick(colors))
        for _ in range(h):
            j=ri(0,h-1); radius=max(5,int(w/17-j*.3))
            p.box(x+ri(-radius,radius),y+j,ri(1,9),1,pick(shine))
        p.draw();end()

def pilot():
    # A little blue bear in an open cockpit, with a scarf in the slipstream.
    ink='112342'
    pal=dict(X=ink,B='2071ba',b='42a8ea',u='85d7fa',W='fff7de',w='dec8a7',N='16294a',F='f48458',S='ffcf6e')
    sprite("""
...XXXX........XXXX...
..XubbBX......XbbubX..
.XubBBbXXXXXXXXbuBbbX.
.XbBBbuuuuuuuubbbBBbX.
.XBbbbbbbbbbbbbbBbBBX.
..XbbbbbbbbbbbbbbbBX..
..XbbbbbbbbbbbbbbbBX..
.XBbbbbbbbbbbbbbbbbBX.
.XBbbbbbbbbbbbbbbbbBX.
.XBbbbbbbbWWWWWWbbbBX.
.XBbbbFbbWWNNNNWWbFBX.
.XBbbbbbbWWWNNWWWbbBX.
..XBbbbbbWWWWWWWWbBX..
...XBBBbbbWWWWWWbBX...
....XXXBBBBBBBBXXX....
......XXXXXXXXXX......
""",pal)
    animate('blink',4.8,'0%,50%,53%,100%{opacity:1}51%,52%{opacity:0}')
    for x in (7,16):
        rect(x,8,2,1,ink)
        group('class="blink"');rect(x,6,2,2,ink);end()
    rect(7,14,11,2,'ff663d')
    rect(7,16,11,1,'bb3340')
    move('silk',1.3,[(0,0,0),(50,0,-1),(100,0,0)],'steps(2)')
    begin('silk')
    path('M8 14H3V13H-4V12H-8V13H-13V16H-9V15H-4V16H2V17H8Z','d34537')
    path('M8 14H3V13H-4V12H-8V13H-13V14H-6V15H8Z','ff9660')
    finish()

def aircraft():
    move('fly',9.1,[(0,-5,1),(27,6,-4),(50,10,0),(77,-2,4),(100,-5,1)],'ease-in-out')
    begin('fly',285,12,1.18)
    group('opacity=".85"')
    for y,dx in ((26,-8),(29,-16),(33,-2)):
        name='wind'+str(y)
        animate(name,1+y/100,'0%{opacity:0;transform:translateX(7px)}20%,55%{opacity:1}100%{opacity:0;transform:translateX(-16px)}',delay=-y*.13)
        group(f'class="{name}"');rect(dx-8,y,12,1,'fff6d7');rect(dx-13,y,3,1,'fff6d7');end()
    end()
    ink='142745'
    # Undercarriage and the far wing.
    path('M35 22H28V19H24V14H41V17H45V22Z',ink)
    path('M34 21H30V18H26V15H39V18H43V21Z','f77a31')
    path('M41 34H43V37H46V40H43V38H41Z',ink)
    p=Pixels()
    for x,y,r in ((45,40,3),(13,32,2)):
        p.disk(x,y,r,ink);p.disk(x,y,1,'9bb8c5')
    p.draw()
    begin('body',29,3);pilot();finish()
    # Fuselage, cowl, swept-back tail and near wing.
    path('M0 15H10V17H13V21H16V23H29V21H33V19H53V17H58V19H63V21H65V30H63V33H59V35H31V34H22V33H15V31H8V29H4V24H2V20H0Z',ink)
    path('M2 16H9V18H12V22H15V25H30V23H34V21H54V19H58V21H62V23H63V30H61V31H57V33H31V32H18V30H11V28H6V23H4V19H2Z','ed582b')
    path('M2 16H9V18H12V22H15V25H30V23H34V21H54V19H58V21H62V23H55V24H39V25H33V27H14V25H8V23H5V20H2Z','ffb443')
    path('M5 25H12V27H33V26H54V29H15V28H5Z','fff5cf')
    path('M23 31H45V33H31V32H23Z','bf3b31')
    rect(4,17,5,2,'fff3bd');rect(52,21,2,10,ink)
    rect(56,20,3,11,'ffca51');rect(55,22,6,2,'fff6b2')
    rect(6,26,11,1,ink);rect(5,27,11,2,'ffa940')
    path('M33 28H51V30H48V32H44V34H40V36H35V38H17V35H20V33H25V31H30V29H33Z',ink)
    path('M33 30H46V31H42V33H38V35H33V36H20V35H24V33H29V32H33Z','ffb53c')
    rect(28,33,8,1,'fff4c6');rect(20,36,13,1,'d85832')
    for x in [36,40,44,48]:rect(x,23,2,2,ink)
    rect(48,14,3,1,ink);rect(50,15,2,4,'b6fbff');rect(52,16,1,4,ink)
    rect(64,24,4,3,ink)
    animate('spin',.26,'0%,100%{transform:scaleY(1)}50%{transform:scaleY(.14)}','steps(3)')
    begin('spin',67,25)
    rect(-1,-13,2,27,ink)
    rect(0,-12,1,9,'7084a7');rect(-1,3,1,9,'58749b')
    rect(-1,-14,2,3,'fff8de');rect(-1,11,2,3,'fff8de')
    finish()
    rect(65,23,4,5,ink);rect(66,24,4,3,'ffb53c');rect(70,25,1,1,ink)
    finish()

def towers(night):
    p=Pixels();w=480
    dark,mid,lit,glass,glow,top=(('142447','203763','34497a','425c88','ffda84','7698c5') if night else ('255272','387197','629abd','8fc5d6','ffe5b4','cbe9ed'))
    # Farther districts.
    for x in range(-3,w,5):
        ht=ri(6,24);a=ri(6,14)
        p.box(x,117-ht,a,ht,pick(('3c4676','555888','485585') if night else ('8eafc1','98bed2','a3c6d3')))
        if x%3:p.box(x+3,115-ht,2,3,glass)
    # Distinctive stepped profile of the China Zun and the tapered TV tower.
    for j in range(64):
        dx=4+round(4*((j-28)/34)**2)
        p.box(408-dx,49+j,dx*2+1,1,mid)
        p.box(408-dx,49+j,3,1,lit)
        p.box(408+dx-3,49+j,4,1,dark)
        if j%3==0:p.box(408-dx,49+j,2*dx+1,1,glass if night else 'a0c1cc')
        if j%5==0:p.box(408-dx+2,49+j,ri(1,dx),1,glow)
    p.box(400,48,17,1,top); p.box(404,46,9,2,mid)
    p.box(272,69,2,43,mid);p.box(270,80,6,36,mid);p.box(267,81,12,4,dark);p.box(268,80,10,2,glow)
    p.box(272,62,1,14,dark);p.box(271,72,3,6,lit)
    p.box(271,74,4,1,top);p.box(266,81,14,1,lit)
    # A sloping loop silhouette in the eastern business district.
    for j in range(35):
        a=343+j//5;b=371-j//6
        p.box(a,74+j,8,1,mid);p.box(a,74+j,3,1,lit)
        p.box(b,69+j,9,1,dark);p.box(b,69+j,3,1,lit)
        if j%3==0:p.box(a+3,74+j,5,1,glass);p.box(b+1,69+j,6,1,glass)
    for j in range(30):
        a=344+j;b=74+j//3 if j<11 else 78-(j-11)//2
        p.box(a,b,1,6,mid);p.dot(a,b,top);p.dot(a,b+5,dark)
    # Near skyline with rooftop details, stripes and lights.
    for x in range(-8,w,12):
        width=ri(9,17);ht=ri(13,32)
        if x>300 and x not in range(339,381):ht+=ri(2,22)
        if abs(x-405)<13 or abs(x-273)<9 or x in range(339,381):ht=ri(10,18)
        y=119-ht
        c=pick([dark,mid,mid,lit])
        p.box(x,y,width,ht,c);p.box(x,y,3,ht,lit if c==dark else glass)
        p.box(x,y,width,1,top if not night else glass)
        p.box(x+2,y-2,ri(2,6),2,c)
        if x%5==0:p.box(x+4,y-7,1,5,c)
        for j in range(y+3,117,3):
            if x%3==0:p.box(x+1,j,width-2,1,lit)
            for k in range(x+2,x+width-1,3):
                if ri(0,4)==0:p.box(k,j,ri(1,2),1,pick([glow,top,glass]))
    p.draw()
    animate('beacon',2.4,'0%,39%{opacity:1}40%,100%{opacity:.15}')
    group('class="beacon"')
    for x,y in [(272,62),(407,45),(371,68)]:rect(x,y,2,1,'ff644e')
    end()

def railway(night):
    ink='101c3a' if night else '173553'
    iron='2a3d63' if night else '385674'
    steel='6f83a5' if night else '85a2b1'
    span=73
    for x in range(7,501,span):
        path(f'M{x-18} 134h37v3h-6v3h-4v4h-3v21h-11v-21h-3v-4h-4v-3h-6Z',ink)
        rect(x-4,143,2,19,iron);rect(x-8,162,17,3,ink);rect(x-8,162,17,1,steel)
        rect(x-13,166,25,1,iron);rect(x-6,169,19,1,iron)
    rect(0,130,480,6,ink);rect(0,132,480,1,steel);rect(0,135,480,1,iron)
    for x in range(0,480,7):rect(x,130,4,1,steel)
    # The train rolls from left to right, with lit windows in the night variant.
    styles.append('@media (prefers-reduced-motion:reduce){.express{transform:translateX(42px)}}')
    move('express',17,[(0,-395,0),(100,495,0)],'linear',-8.5)
    begin('express',0,116)
    cab='fff3db' if not night else 'b5cbe5'
    win='224667' if not night else 'ffe19e'
    for j in range(6):
        x=j*58
        rect(x,2,57,11,ink);rect(x+1,2,55,9,cab)
        rect(x+4,1,49,1,'c0d5df');rect(x+9,0,11,1,iron)
        rect(x+1,9,55,2,'dd503d');rect(x+1,8,55,1,'fdb345')
        for dx in (4,25,48):
            rect(x+dx,3,6,8,iron);rect(x+dx+1,4,4,4,win);rect(x+dx+3,4,1,7,steel)
        for dx in (12,18,33,39):rect(x+dx,4,5,4,win)
        for dx in (8,40):rect(x+dx,12,9,2,ink)
    path('M347 2h5v1h3v2h3v2h3v2h3v3h-17Z',cab)
    path('M348 4h6v1h3v2h2v1h-11Z',ink)
    rect(347,9,15,2,'dd503d');rect(347,12,17,1,ink);rect(361,9,3,1,'fffcd7')
    if night:halo('beam',365,10,10,'ffd886',.55)
    finish()
    p=Pixels()
    for x in range(13,510,span):
        p.box(x,103,1,27,ink);p.box(x-1,105,2,26,iron)
        p.box(x-2,105,11,1,ink);p.line(x,109,x+6,105,ink)
        p.line(x,105,x+36,109,iron);p.line(x+36,109,x+span,105,iron)
        p.box(x,113,span,1,ink)
        for ix in [15,38,57]:p.line(x+ix,109,x+ix,113,iron)
    p.draw()

def skyline(night):
    reset(45)
    sky=['101737','21397b','556ab3','b783b9','ef9e8d'] if night else ['50b5ec','8eddfa','c1f0fc','ffe8bc','ffb6a1']
    rect(0,0,480,122,gradient('sky',sky))
    if night:
        starfield=Pixels()
        for _ in range(150):
            x=ri(1,479);y=ri(1,83)
            if y<17 or x>252 or y>66:starfield.dot(x,y,pick(['879bda','ffffef','5a84ce']))
        starfield.draw()
        move('comet',8,[(0,0,0),(17,-111,53),(100,-111,53)],'linear',-1)
        animate('flash',8,'0%,17%,100%{opacity:0}4%,11%{opacity:.85}',delay=-1)
        group('class="flash"');begin('comet',323,-4)
        p=Pixels()
        for i in range(29):p.dot(i,-i//2,mix('fffceb','4167ab',i/28))
        p.draw();star(0,0,r=1);finish();end()
    for i in range(2):
        name=f'clouds{i}'
        move(name,42-i*11,[(0,0,0),(50,-33-i*7,0),(100,0,0)],'ease-in-out',-7)
        group(f'class="{name}"')
        for x,y,w,h in ([(3,14,68,10),(199,9,52,5),(277,19,48,6),(418,24,85,13)] if i==0 else [(5,82,69,12),(195,78,67,11),(251,63,32,5),(341,66,55,7),(448,68,49,10)]):
            cloud(x,y,w,h,*(['455698','384888','6577b2'] if night else ['fff6dc','bee2ec','fffdfa']))
        end()
    sx,sy=415,33
    halo('sunlight',sx,sy,77,'fdde93' if not night else '70cfff',.9 if not night else .4)
    p=Pixels();p.disk(sx,sy,17,'fffad4' if not night else 'e7f6fc')
    if night:
        for x,y,r in [(407,30,3),(411,37,2),(422,24,2),(407,40,1),(402,34,1),(416,43,1)]:p.disk(x,y,r,'c9e5f3')
    p.draw()
    sparkles([(142,12,1),(266,26,2),(389,55,2),(449,11,1),(304,61,1),(21,61,1),(478,41,2),(255,72,1),(376,9,2),(122,77,1)])
    ridge(480,[(0,87),(27,72),(48,85),(90,90),(108,81),(127,86),(166,77),(198,90),(246,84),(265,90),(311,70),(338,83),(370,74),(425,85),(460,64),(480,78)],120,'6c6ca0' if night else 'abaac2',1.05)
    ridge(480,[(0,83),(55,97),(84,88),(139,99),(184,87),(223,100),(278,85),(330,92),(452,79),(480,86)],120,'3f5187' if night else '739aba',.95)
    towers(night)
    rect(0,117,480,57,gradient('lake',['675f9a','263d6f','142548'] if night else ['92e4ec','61b4d1','357dae']))
    ripple(480,119,53,sx,['ffe7af','fff1d9','ffc18c'] if not night else ['aac7fa','f7dfd5','dac6f6'],(['253559','5876b7','6873ab'] if night else ['417dad','a3e3e9','65c2d5']),173)
    railway(night)
    # A frame of riverbank leaves in three planes.
    tree=Pixels()
    for x,y,r in [(0,151,24),(18,164,17),(45,173,11),(481,146,18),(467,163,19),(440,171,12),(425,175,6)]:
        for j in range(3):
            for k in range(24):
                a=x+ri(-r,r); b=y+ri(-r//2,r)+j*3
                tree.box(a,b,ri(3,9),ri(3,8),(['236087','123a5b','0b203d'] if night else ['318978','1f6666','133954'])[j])
                if ri(0,3)==0:tree.box(a,b,2,2,pick(['ffb45c','61cac2','addf8f'] if not night else ['68aebc','ceb3fd','478ab2']))
    tree.draw()
    group('opacity=".75"')
    for i in range(3):
        move('bird'+str(i),19+i,[(0,0,1),(50,24,-3),(100,0,1)],'ease-in-out',-i*4)
        begin('bird'+str(i),267+i*7,47+(i%2)*4)
        path('M-3 0h2v1h2v-1h2v1H1v1h-2V1h-2Z','e0ecff' if night else '466380');finish()
    end()
    ink='f7f6d8' if night else '122f54'
    lettering('Xinran Xiong',22,27,3.55,'102047' if night else '83bdd5',.2)
    lettering('Xinran Xiong',22,24,3.55,ink,.16)
    lettering('MULTIMODAL + CODING AGENTS',23,62,1.36,'96ebff' if night else '1f4a70',.04)
    aircraft()
    save('flight-'+('night' if night else 'day')+'.svg',480,172,'Xinran Xiong · Multimodal AI and coding agents · Beijing',7,3)

def pine(layer,x,y,h,ink,glint):
    layer.box(x,y-h,1,h,ink)
    for j in range(3,h,2):
        w=round(.17*j)+ri(0,1)
        layer.box(x-w,y-h+j,w*2,1,ink)
        layer.box(x-w+1,y-h+j-1,w*2-1,1,ink)
        if j%3==0:layer.box(x-w,y-h+j,2,1,glint)

def alpine():
    reset(21)
    rect(0,0,252,80,gradient('dawn',['a5598f','f28a85','ffbf88','ffde9c']))
    halo('ray',190,38,57,'fff79f',.8)
    p=Pixels();p.disk(190,38,17,'fff9c9')
    for i in range(50):p.box(ri(5,249),ri(18,59),ri(2,11),1,pick(['ffc48c','ffddb0']))
    p.draw()
    move('high',33,[(0,0,0),(50,-23,0),(100,0,0)],'ease-in-out')
    group('class="high"')
    for x,y,w,h in [(108,39,38,5),(172,47,29,4),(222,21,35,6),(17,48,56,4)]:cloud(x,y,w,h,'ffcb99','ef9593','ffe3a5')
    end()
    ridge(252,[(0,42),(38,52),(56,48),(88,61),(113,44),(120,51),(147,44),(194,55),(220,45),(252,40)],80,'cf7294',.9)
    line=ridge(252,[(0,56),(32,64),(77,58),(106,66),(128,52),(139,46),(146,38),(150,39),(155,32),(175,55),(182,50),(210,64),(237,54),(252,50)],78,'78487b',1.2)
    p=Pixels()
    for x in range(120,194):
        y=line[x]
        if x>155 or 145<x<150 or 127<x<132:
            p.box(x,y,1,ri(2,7),'ef968b')
        if 139<x<174:
            p.box(x,y,1,ri(1,4),'ffddac' if x>=155 else 'ffa7ac')
        if x%4==0:p.line(x,y+4,x-6,y+12,'a6577e')
    p.draw()
    ridge(252,[(0,50),(17,55),(44,52),(104,74),(134,69),(179,72),(212,69),(244,59),(252,54)],81,'533367',.65)
    rect(0,73,252,37,gradient('river',['f89985','c3708a','764678','402e62']))
    ripple(252,74,33,190,['fff7b0','ffbf93','ffdda1'],['ffbb93','af6280','e7848b','884b7e'],75)
    shore=ridge(252,[(0,65),(13,69),(32,80),(58,81),(78,88),(98,94),(113,100),(149,104),(209,101),(252,82)],110,'382959',.6)
    p=Pixels()
    for x in list(range(0,100,2))+list(range(221,252,2)):
        pine(p,x,shore[x]+2,ri(5,11)+max(0,(40-x)//3,(x-215)//2),'2b2248','6f3c64')
    for x in (6,14,32,63,231,249):pine(p,x,shore[x]+9,ri(22,38),'221d3f','44335c')
    p.draw()
    # One luminous scanline, broken into image tiles as it crosses the lake.
    animate('scan',8.6,'0%,5%{opacity:0;transform:translateX(-20px)}13%,76%{opacity:.85}88%,100%{opacity:0;transform:translateX(248px)}')
    begin('scan',6,0)
    rect(0,2,1,102,'fffbd3');p=Pixels()
    for j in range(39):p.box(ri(-11,2),ri(3,106),ri(1,3),ri(1,2),pick(['fffcc8','ffb7bc','ffd590']))
    p.draw();finish()
    sparkles([(89,49,1),(125,14,1),(208,14,2),(228,37,1),(173,56,1),(17,84,1),(87,71,2),(202,83,2)],'fff7cc')
    lettering('MINIMAX H3',12,13,2.08,'582750',.12)
    lettering('MINIMAX H3',12,11,2.08,'fff9d5',.12)
    lettering('ASCEND / 4K',13,32,1.2,'45234e',.06)
    for x,y,a,b in [(7,7,1,1),(244,7,-1,1),(7,100,1,-1),(244,100,-1,-1)]:
        path(f'M{x} {y}h{a*5}v{b}h{-a*4}v{b*4}h{-a}Z','fffcd6')
    save('minimax.svg',252,108,'MiniMax-H3 · 4K image comparison on Ascend',5,3)

def lab():
    reset(48)
    rect(0,0,252,108,gradient('office',['151c46','3b2c66','8d5685']))
    # A rain-streaked window above the desk.
    rect(132,0,120,83,'120e31')
    rect(136,0,113,76,gradient('blue',['13274d','375d9b','a97caf','f8a78f']))
    p=Pixels();p.disk(219,22,9,'ffe9c0')
    for i in range(54):p.dot(ri(139,247),ri(2,57),pick(['c0e0eb','a1b3ec','708dc3']))
    for x in range(136,248,8):
        y=ri(37,64);p.box(x,y,ri(7,10),76-y,pick(['464675','263464','343666']))
        if x%3==0:p.box(x+2,y-5,1,5,'242955')
        for j in range(y+2,75,3):
            if ri(0,1):p.box(x+1,j,2,1,pick(['f9c493','f1908f','9191c7']))
    p.draw()
    for i in range(3):
        name='rain'+str(i)
        move(name,1.5+i*.5,[(0,0,-62),(100,-10,0)],'linear',-i*.7)
        group(f'class="{name}" opacity=".45"')
        p=Pixels()
        for k in range(21):
            x=ri(147,245);y=ri(0,60)
            for j in (0,62):p.line(x,y+j,x-1,y+5+j,'8fd6fe')
        p.draw();end()
    for x in [135,184,245]:rect(x,0,4,79,'251b44');rect(x,0,1,79,'8a658e')
    rect(135,30,114,3,'271943');rect(135,31,114,1,'5a4769')
    rect(135,76,117,7,'3e2651')
    # Desk, warm pool of lamplight, books.
    rect(0,83,252,25,gradient('desk',['da806b','ae555d','652f51']))
    rect(0,83,252,2,'ffc283');rect(0,100,252,8,'302044');rect(0,100,252,1,'713257')
    p=Pixels()
    for i in range(52):p.box(ri(0,250),ri(86,99),ri(2,9),1,pick(['814158','f18b6b']))
    p.draw()
    halo('warm',34,62,35,'ffb648',.43)
    for x,y,w,c in [(12,79,42,'4b969b'),(15,74,39,'b84157'),(11,69,39,'5486b9')]:
        rect(x-1,y-1,w+2,6,'22183c');rect(x,y,w,5,c);rect(x+4,y+1,w-4,3,'ffe0ac');rect(x+8,y+2,w-10,1,'dc9570')
    rect(27,58,2,10,'2c2552');rect(19,67,18,2,'271941')
    path('M22 48H34V52H36V56H38V60H17V56H19V52H22Z','ffd889');rect(17,58,21,2,'ff9253')
    rect(48,61,10,8,'e18368');rect(50,62,5,6,'ffd597')
    rect(55,62,6,5,'ffcd93');rect(57,63,3,3,'6c315a')
    move('steam',3,[(0,0,1),(50,2,-2),(100,0,1)],'ease-in-out')
    group('class="steam" opacity=".8"');path('M51 60v-3h-2v-3h1v2h2v4ZM55 56v-3h2v-2h1v3h-2v2Z','ffe9ba');end()
    # A cyan CRT cycles between a picture and its retrieved note.
    ink='221936'
    rect(78,80,59,6,ink);rect(81,80,52,3,'a87799')
    rect(67,34,80,47,ink);rect(69,32,76,51,ink);rect(69,34,76,45,'e0ad96')
    rect(70,34,74,2,'ffdbaf');rect(141,36,4,42,'b26d80')
    rect(74,38,56,37,'78475f');rect(76,39,53,34,'1d2541')
    rect(78,41,49,30,gradient('glass',['113855','267785']))
    rect(133,42,6,6,'6a3e5a');rect(134,43,4,3,'fff3a6')
    for y in [54,57,60,63]:rect(132,y,7,1,'6e414e')
    rect(132,71,5,2,'73fbc7')
    animate('retrieve',6.4,'0%,37%,100%{opacity:1}47%,89%{opacity:0}')
    animate('lookup',6.4,'0%,37%,100%{opacity:0}47%,89%{opacity:1}')
    group('class="retrieve"')
    rect(88,46,28,20,'85f5db');rect(90,48,24,16,'15445e')
    p=Pixels();p.disk(108,52,2,'fcda83')
    for i in range(24):
        h=max(1,10-abs(i-6),7-abs(i-16));p.box(90+i,64-h,1,h,'74e6c9' if i<12 else '3daab3')
    p.draw();end()
    group('class="lookup" opacity="0"')
    rect(87,47,30,16,'83f9da');path('M91 62h6l-6 5Z','83f9da')
    for y,w in [(50,21),(54,17),(58,10)]:rect(90,y,w,2,'184361')
    end()
    move('beamline',3,[(0,0,0),(100,0,29)])
    group('class="beamline" opacity=".38"');rect(78,41,49,1,'b2ffed');end()
    halo('crt',101,55,35,'36e2ed',.16)
    rect(71,89,61,7,ink);rect(73,89,57,5,'c89286')
    for j in range(2):
        for i in range(13):rect(75+i*4,89+j*2,3,1,'ffe1b8')
    # Bear with headphones next to a leafy plant.
    rect(155,75,31,17,ink);rect(157,73,26,17,'3277b2')
    rect(164,79,15,11,'efddba');rect(149,88,12,5,ink);rect(150,88,10,3,'4aaee2')
    begin('friend',153,55,1.58);pilot()
    rect(-1,5,4,7,ink);rect(0,6,2,5,'ffbd64');rect(19,5,4,7,ink);rect(20,6,2,5,'ffbd64')
    finish()
    p=Pixels()
    for i in range(15):
        dx=ri(-14,14);dy=ri(7,24);p.line(222,79,222+dx,80-dy,'286064')
        p.disk(222+dx,79-dy,ri(2,4),pick(['50c8a3','328688','276576']),ri(2,6))
    p.draw()
    rect(212,76,21,12,ink);rect(214,77,17,10,'ce6a5f');rect(212,76,21,3,'ffc086')
    rect(215,81,3,5,'ed996f')
    lettering('EVIDENCEWEAVE',10,11,1.56,'dbf9e6',.12)
    lettering('AGENT MEMORY',11,26,1.18,'7be2df')
    sparkles([(202,17,1),(242,42,1),(160,23,1),(67,8,1)],'fff7b3')
    save('evidence.svg',252,108,'EvidenceWeave · retrieving an image and its original note',5,3)

def tiny_icons():
    for topic,ink in [('accelerator','ffb755'),('search','5cd6c6'),('stream','68c2ff'),('editor','db94f9'),('terminal','9ed5ff')]:
        reset(80)
        rect(0,0,24,24,'192b4d')
        if topic=='accelerator':
            for i in range(4,20,4):
                rect(i+1,2,2,20,'77668b')
                rect(2,i+1,20,2,'77668b')
            rect(4,4,16,16,ink);rect(6,6,12,12,'34294f')
            animate('pulse',1.8,'0%,100%{opacity:.4}45%,68%{opacity:1}')
            group('class="pulse"');path('M12 7h4l-3 4h3l-7 6 2-5H8Z','fff4a0');end()
        elif topic=='search':
            for y in [5,9,13,17]:rect(4,y,14,2,'476b8f')
            move('find',3,[(0,-2,-2),(55,3,3),(100,-2,-2)],'steps(5)')
            begin('find',10,10)
            p=Pixels();p.line(2,3,7,8,'fff1bf');p.line(3,3,8,8,'fff1bf');p.disk(0,0,5,ink);p.disk(0,0,3,'1f3e59');p.dot(-1,-1,'ffffff');p.draw();finish()
        elif topic=='stream':
            for n in range(3):
                rect(3,5+6*n,18,2,'395c85')
                move(f'send{n}',1.8,[(0,0,0),(100,13,0)],'steps(13)',-n*.5)
                begin('send'+str(n),3,4+6*n);rect(0,0,5,4,ink if n!=1 else 'fff1ae');finish()
        elif topic=='editor':
            rect(2,4,20,16,ink);rect(3,7,18,10,'452c63')
            for x in range(3,21,4):
                for y in (5,18):rect(x,y,2,1,'321d46')
            path('M10 8v8l6-4Z','fff2c6')
            move('cut',3,[(0,0,0),(70,15,0),(100,0,0)],'steps(15)')
            begin('cut',4,2);rect(0,0,1,20,'f79285');finish()
        else:
            rect(3,4,18,16,ink);rect(4,7,16,12,'183654');path('M6 9h2v1h2v1h2v3h-2v1H8v1H6v-2h2v-3H6Z','83efc3')
            animate('blink',1.3,'0%,50%{opacity:1}51%,100%{opacity:0}')
            group('class="blink"');rect(12,15,6,2,'fff6cd');end()
        save('pr-'+topic+'.svg',24,24,topic,4,2)

def typing():
    reset(0)
    lines=['Reading agent harnesses line by line','Running them for real','Contributing to open source']
    styles.append('text{font:500 22px ui-monospace,Menlo,Consolas,monospace;fill:#1974b7} .cursor{fill:#1974b7} @media(prefers-color-scheme:dark){text,.cursor{fill:#6dc2ff}}')
    animate('blink',1,'0%,55%{opacity:1}56%,100%{opacity:.1}','step-end')
    for i,line in enumerate(lines):
        n=len(line);w=n*13;x=320-w//2
        defs.append(f'<clipPath id="mask{i}"><rect x="{x}" y="0" width="{w+1}" height="45" class="line{i}"/></clipPath>')
        delay=-12.9+4.3*i
        animate('slot'+str(i),12.9,'0%,32.9%{opacity:1}33%,100%{opacity:0}',delay=delay)
        animate('line'+str(i),12.9,f'0%{{transform:translateX(-{w}px);animation-timing-function:steps({n})}}19%,29%{{transform:translateX(0);animation-timing-function:steps({n})}}32.95%,100%{{transform:translateX(-{w}px)}}',delay=delay)
        group(f'class="slot{i}" opacity="{int(not i)}"')
        put(f'<text x="{x}" y="30" textLength="{w}" lengthAdjust="spacingAndGlyphs" clip-path="url(#mask{i})">{line}</text>')
        group(f'class="line{i}"');group('class="blink"')
        rect(x+w+2,10,2,24,'2678ba',' class="cursor"');end();end();end()
    save('typing.svg',640,44,'Reading agent harnesses, running them for real, contributing to open source',0,1)

def orbit():
    reset(6)
    rect(0,0,480,110,gradient('space',['101234','292154','463781']))
    p=Pixels()
    for _ in range(145):p.dot(ri(0,479),ri(0,107),pick(['5068a3','8aa0e5','cccdfa']))
    p.draw()
    sparkles([(34,37,1),(67,79,2),(143,84,1),(192,26,2),(263,16,1),(324,82,2),(418,24,1),(434,80,1)])
    # The sequence follows a fixed route through three stellar checkpoints.
    halo('violet',421,99,102,'7d65ef',.45)
    p=Pixels();p.disk(416,116,58,'bba3f6');p.disk(420,118,56,'776bdd')
    p.disk(427,125,54,'5849a8');p.disk(391,79,8,'8f7adf',3);p.disk(409,75,4,'af9eee',2)
    p.draw()
    path('M333 110Q370 82 438 77Q526 70 456 100L452 96Q510 75 440 83Q377 88 343 110Z','eeb8ff')
    lettering('BEAR FLIGHT',12,10,1.18,'9fdafe')
    points=[(0,-45,68),(13,30,59),(28,107,26),(42,176,47),(54,234,78),(66,286,62),(77,339,30),(90,414,31),(100,528,28)]
    for i,percent in enumerate((28,54,77)):
        _,x,y=next(t for t in points if t[0]==percent)
        name=f'collect{i}'
        animate(name,12,f'0%,{percent-2}%{{opacity:1}}{percent}%,97%{{opacity:0}}100%{{opacity:1}}',delay=-2)
        begin(name,x,y)
        sprite("""
....XX....
....XX....
...XXXX...
..XXWWXX..
XXXWWWWXXX
.XXXXXXXX.
..XXXXXX..
..XX..XX..
.XX....XX.
""",dict(X='ffbe55',W='fffaac'),-5,-5);finish()
        burst='burst'+str(i)
        animate(burst,12,f'0%,{percent-2}%,{percent+6}%,100%{{opacity:0}}{percent}%,{percent+2}%{{opacity:1}}',delay=-2)
        begin(burst,x,y)
        for dx,dy in [(-8,-7),(8,8),(-8,8),(8,-7)]:star(dx,dy,r=2)
        finish()
        rect(408+i*21,9,16,11,'181736')
        group(f'transform="translate({416+i*21} 14)"')
        star(0,0,'5b5881',3);end()
        name=f'counter{i}'
        animate(name,12,f'0%,{percent-1}%,100%{{opacity:0}}{percent}%,98%{{opacity:1}}',delay=-2)
        group(f'class="{name}" opacity="0"');star(416+i*21,14,'ffdd66',3);end()
    move('voyage',12,points,'linear',-2)
    group('class="voyage" transform="translate(48 54)"')
    for i in range(11):
        rect(-16-i*3,ri(-1,5),ri(1,3),1,pick(['fff2a4','ff9157','fb6954']))
    path('M-16 -2h28v10h-28Z','fb8854')
    path('M-17 1h33v6h-33Z','ffcf7d')
    begin('bear',-10,-16,.97);pilot();finish()
    path('M-17 1H12V-4H17V-2H20V1H24V6H20V8H17V10H12V7H-17Z','e9f7ff')
    rect(-13,3,23,2,'77c4ee');rect(-7,7,10,2,'f46049');rect(15,1,4,4,'3560a4')
    end()
    save('star-flight.svg',480,110,'The blue bear collects three stars over a ringed planet',6,3)

if __name__=='__main__':
    skyline(False)
    skyline(True)
    alpine()
    lab()
    tiny_icons()
    typing()
    orbit()
