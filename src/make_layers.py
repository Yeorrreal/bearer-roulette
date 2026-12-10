"""background / people / text.webp 생성: 선화(흰 채움·검은 선) + 사진."""
import math
from make_photos import *
Image.MAX_IMAGE_PIXELS = None
S = 6000
TEXT_BOX = 250              # 설명 레이어는 중심에서 ±250(2000 기준)만 잘라 쓴다
HOURS = [12,1,2,3,4,5,6,7,8,9,10,11]      # 사진이 있는 자리
ENGRAVED = []                # 사진 오기 전까지 기존 선화

def up(name): return Image.open(SRC/name).convert('RGBA').resize((S,S), Image.LANCZOS)
def px(v): return v*S/2000
def disc(r, size=S):
    m = Image.new('L',(size,size),0); c=size/2; rr=r*size/2000
    ImageDraw.Draw(m).ellipse((c-rr,c-rr,c+rr,c+rr), fill=255); return m
def annulus(r0,r1,size=S): return ImageChops.subtract(disc(r1,size), disc(r0,size))
def masked(im, m):
    o = im.copy(); o.putalpha(ImageChops.multiply(im.getchannel('A'), m)); return o
def mono(rgb_black, alpha):
    """검은 선 마스크 + 알파 → 흰 면에 검은 선"""
    out = Image.new('RGBA', alpha.size, (255,255,255,0))
    out.paste((0,0,0,0), (0,0), rgb_black); out.putalpha(alpha); return out
def dark(im, t): return im.convert('L').point(lambda v:255 if v<t else 0)
def edges(im, med, t, w=3):
    f = im.convert('RGB').filter(ImageFilter.MedianFilter(med))
    d = ImageChops.difference(f.filter(ImageFilter.MaxFilter(w)), f.filter(ImageFilter.MinFilter(w)))
    r,g,b = d.split()
    return ImageChops.lighter(ImageChops.lighter(r,g),b).point(lambda v:255 if v>t else 0)

# ── 설명 ──
def text_layer():
    im = Image.open(SRC/'text_color.webp').convert('L')
    ink = im.point(lambda v:255 if v<150 else 0)
    out = Image.new('L', im.size, 255); out.paste(0, (0,0), ink)
    alpha = disc(236, im.width)
    box = tuple(round(px(v)) for v in (1000-TEXT_BOX,)*2 + (1000+TEXT_BOX,)*2)
    return Image.merge('RGBA',(out,out,out,alpha)).resize((S,S), Image.LANCZOS).crop(box)

# ── 사람 바퀴의 색 띠 → 선화 ──
def band():
    R = 6000; c = R/2; k_ = R/4000       # 아래 반지름·굵기는 4000px 기준
    flat = Image.open(SRC/'people_color.webp').convert('RGBA')
    a,b,d = flat, flat.rotate(120,Image.BICUBIC,center=(c,c)), flat.rotate(240,Image.BICUBIC,center=(c,c))
    med = ImageChops.lighter(ImageChops.darker(a,b), ImageChops.darker(ImageChops.lighter(a,b),d))  # 인물 흔적 제거
    med.paste(flat, (0,0), disc(335,R))    # 안쪽은 인물이 닿지 않으니 원본 그대로
    # 중앙값으로도 남는 발자국: 같은 모양의 틀이 깨끗한 60° 옆 칸에서 가져와 덮는다
    spot = Image.new('L',(R,R),0); sg = ImageDraw.Draw(spot); rr = 372*R/2000
    for t0,t1 in [(-9.5,-0.4),(27,34)]:
        for k in range(3): sg.pieslice((c-rr,c-rr,c+rr,c+rr), t0+k*120-90, t1+k*120-90, fill=255)
    med.paste(med.rotate(60,Image.BICUBIC,center=(c,c)), (0,0), ImageChops.multiply(spot, annulus(334,372,R)))
    lines = ImageChops.lighter(edges(med,7,48,5), dark(med,60))
    out = Image.new('L',(R,R),255); out.paste(0,(0,0),ImageChops.multiply(lines, annulus(233,371,R)))
    g = ImageDraw.Draw(out)
    def circ(r,w=4):
        r *= k_; g.ellipse((c-r,c-r,c+r,c+r), outline=0, width=round(w*k_))
    for r,w in [(466,5),(742,5),(825,4),(835,3),(876,3),(887,6)]: circ(r,w)
    pol = lambda r,t: (c+r*k_*math.sin(t), c-r*k_*math.cos(t))
    for k in range(12): g.line([pol(825,k*math.pi/6), pol(887,k*math.pi/6)], fill=0, width=6)
    for k in range(12*18):                 # 바깥 띠: 구슬-빗금 반복
        if k%18 in (0,17): continue
        t = (k+.5)/(12*18)*2*math.pi; x,y = pol(855.5,t)
        if k%2: g.ellipse((x-13,y-13,x+13,y+13), outline=0, width=5)
        else:
            q = [pol(r,t+dt) for r,dt in [(868,-.001),(868,.007),(843,.001),(843,-.007)]]
            g.line(q+[q[0]], fill=0, width=5)
    alpha = annulus(233,443.5,R)
    return Image.merge('RGBA',(out,out,out,alpha)).resize((S,S), Image.LANCZOS)

def build():
    people = Image.new('RGBA',(S,S)); carried = Image.new('RGBA',(S,S))
    ids = [Image.new('L',(500,500)), Image.new('L',(500,500))]   # 클릭 판정용: 픽셀값 = 시*20
    for h in HOURS:
        p,c = split(h)
        for layer, m, src in zip((people, carried), ids, (p, c)):
            placed = place(src,h,S); layer.alpha_composite(placed)
            m.paste(h*20, (0,0), placed.getchannel('A').resize((500,500), Image.NEAREST).point(lambda v:255 if v>40 else 0))
    Image.merge('RGB', (ids[0], ids[1], Image.new('L',(500,500)))).save(SRC/'ids.png', optimize=True)

    bg = up('ring_lineart.png')
    inner = up('background_engraved.webp')
    deco = mono(dark(inner,130), inner.getchannel('A'))
    bg.alpha_composite(Image.new('RGBA',(S,S),(255,255,255,0)))
    white = Image.new('RGBA',(S,S),(255,255,255,0)); white.putalpha(disc(470))
    bg.alpha_composite(white)
    bg.alpha_composite(masked(deco, annulus(446,470)))
    bg.alpha_composite(carried)

    ppl = band(); ppl.alpha_composite(people)
    for name,im in [('background',bg),('people',ppl),('text',text_layer())]:
        im.save(SRC/(name+'.webp'), 'WEBP', quality=88, method=6)

if __name__ == '__main__': build()
