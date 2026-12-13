import numpy as np, random, math, sys
from PIL import Image
H2=lambda s:tuple(int(s[i:i+2],16) for i in (1,3,5))
RAMPS={
 'stone':['#141110','#1f1a17','#2c2520','#3a312a','#4b4036','#5e5042','#76624c','#937754','#b38f5e'],
 'mortar':['#0e0c0b','#171310','#211b17','#2d251f','#3b3128','#4d3f31'],
 'wood':['#160d08','#24150c','#341f12','#472a18','#5e381f','#784a28','#965f33','#b47a42'],
 'iron':['#0b0a0a','#18161a','#26232a','#37333b','#4a4550'],
 'night':['#070a14','#0c1222','#121c34','#1b2948','#26385e','#34497a'],
 'moon':['#8f9ab0','#c8ccd4','#eef0e8'],
 'glass':['#0a0e1a','#111a30','#1a2848','#24365e'],
 'wax':['#5e4a34','#8a7050','#b89c70','#dcc596','#f2e2b8','#fff4d8'],
 'flame':['#c0601a','#e8902a','#f6c04a','#ffe9a0','#fffbe8'],
 'red':['#1e0a0c','#330f13','#4c171b','#6a2026','#88302e','#a6473a','#c2643f'],
 'green':['#0c140e','#142219','#1f3324','#2c4a30','#3e633b','#567d46'],
 'blue':['#0c0f1a','#141a2c','#1e2940','#2a3a58','#3a4e70'],
 'ochre':['#1e140a','#33220f','#4d3415','#6e4c1c','#916826','#b88a38','#d9ac52'],
 'parch':['#3a3022','#5c4c36','#85704e','#ab9469','#cbb486','#e6d4a6','#f6ead0'],
 'ginger':['#2a1408','#4a240e','#703816','#985020','#bc6c2c','#d88c42','#eeae66'],
 'teal':['#0a1616','#122524','#1c3836','#28504b','#386b62','#4c887a'],
 'black':['#050404','#0b0908','#120f0d'],
}
MATS=list(RAMPS)
PAL={m:np.array([H2(c) for c in RAMPS[m]],float) for m in MATS}
B=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-0.47
class C:
  def __init__(s,w,h,amb=.32,seed=3):
    s.w,s.h=w,h;s.mat=np.zeros((h,w),int);s.val=np.full((h,w),.5);s.emi=np.zeros((h,w),bool);s.lights=[];s.amb=amb;random.seed(seed);np.random.seed(seed)
  def px(s,x,y,m,v=.5,e=False):
    x,y=int(x),int(y)
    if 0<=x<s.w and 0<=y<s.h: s.mat[y,x]=MATS.index(m);s.val[y,x]=v;s.emi[y,x]=e
  def rect(s,x,y,w,h,m,v=.5,e=False):
    for j in range(int(y),int(y+h)):
      for i in range(int(x),int(x+w)): s.px(i,j,m,v,e)
  def bevel(s,x,y,w,h,m,v=.5,hi=.2,lo=.2):
    s.rect(x,y,w,h,m,v)
    for i in range(int(x),int(x+w)): s.px(i,y,m,v+hi); s.px(i,y+h-1,m,v-lo)
    for j in range(int(y),int(y+h)): s.px(x,j,m,v+hi*.6); s.px(x+w-1,j,m,v-lo*.6)
  def shape(s,f,m,v,e=False,box=None):
    x0,y0,x1,y1=box or (0,0,s.w,s.h)
    for j in range(max(0,int(y0)),min(s.h,int(y1))):
      for i in range(max(0,int(x0)),min(s.w,int(x1))):
        r=f(i+.5,j+.5)
        if r is True: s.px(i,j,m,v,e)
        elif r not in (False,None): s.px(i,j,m,r,e)
  def light(s,x,y,i,r): s.lights.append((x,y,i,r))
  def stones(s,x0,y0,x1,y1,bw=12,bh=7,v=.45):
    for j in range(y0,y1):
      row=(j-y0)//bh; off=(bw//2)*(row%2)
      for i in range(x0,x1):
        bx=(i-x0+off)//bw; lx=(i-x0+off)%bw; ly=(j-y0)%bh
        if lx==0 or ly==0: s.px(i,j,'mortar',.45);continue
        rnd=random.Random(row*977+bx*131).random()
        vv=v+(rnd-.5)*.18
        if ly==1 or lx==1: vv+=.1
        if ly==bh-1 or lx==bw-1: vv-=.1
        vv+=(np.random.rand()-.5)*.06
        s.px(i,j,'stone',vv)
  def lancet(s,cx,top,w,bottom,frame=3):
    # pointed arch: centers at cx±w/2*0.?; radius=w
    r=w; spring=top+int(w*0.87)
    def inside(x,y,pad=0):
      if y>bottom-pad or y<top+pad*0.6: return False
      if abs(x-cx)>w/2-pad: return False
      if y>=spring: return True
      return (x-(cx-w/2+r))**2+(y-spring)**2<= (r-pad)**2 and (x-(cx+w/2-r))**2+(y-spring)**2<=(r-pad)**2
    box=(cx-w/2-1,top-1,cx+w/2+1,bottom+1)
    s.shape(lambda x,y: .55 if inside(x,y) else False,'stone',.55,box=box)
    s.shape(lambda x,y: .3 if inside(x,y,1.5) else False,'stone',.3,box=box)
    s.shape(lambda x,y: (.25+.6*(y-top)/(bottom-top)) if inside(x,y,frame) else False,'night',.5,True,box=box)
    return inside,spring
  def render(s,ambcol=None):
    H,W=s.h,s.w;yy,xx=np.mgrid[0:H,0:W]
    L=np.full((H,W),s.amb)
    for (x,y,i,r) in s.lights:
      d=np.sqrt((xx-x)**2+((yy-y)*1.0)**2); L+=i*np.clip(1-d/r,0,1)**1.6
    out=np.zeros((H,W,3))
    for k,m in enumerate(MATS):
      msk=s.mat==k
      if not msk.any(): continue
      ramp=PAL[m];n=len(ramp)
      v=np.where(s.emi,s.val,s.val*L)
      t=np.clip(v,0,1)*(n-1)+B[yy%4,xx%4]
      idx=np.clip(np.floor(t+.5),0,n-1).astype(int)
      out[msk]=ramp[idx[msk]]
    return Image.fromarray(out.astype(np.uint8))

def candle(c,x,base,h,holder=True,lit=True,big=1.0):
  # candle body x..x+2
  c.rect(x,base-h,3,h,'wax',.75); c.rect(x+2,base-h,1,h,'wax',.55); c.px(x,base-h,'wax',.95)
  c.px(x+1,base-h-1,'black',.5)
  if lit:
    c.px(x+1,base-h-2,'flame',.9,True);c.px(x+1,base-h-3,'flame',.75,True);c.px(x+1,base-h-4,'flame',.45,True);c.px(x,base-h-2,'flame',.35,True);c.px(x+2,base-h-2,'flame',.35,True)
    c.light(x+1,base-h-3,1.0*big,46*big)
  if holder:
    c.rect(x-2,base,7,1,'iron',.6);c.rect(x-1,base+1,5,1,'iron',.4);c.rect(x+1,base+2,1,3,'iron',.5);c.rect(x-1,base+5,5,1,'iron',.5)

def book_stack(c,x,y,specs):
  # specs list of (w,h,mat,dx) bottom to top
  yy=y
  for (w,h,m,dx) in specs:
    yy-=h
    c.bevel(x+dx,yy,w,h,m,.55,.25,.25)
    c.rect(x+dx+w-2,yy+1,1,h-2,'parch',.7)  # page edge
    c.rect(x+dx+2,yy+h//2,w-6,1,'ochre',.8)
  return yy

def scroll(c,x,y,w):
  c.rect(x,y,w,4,'parch',.75); c.rect(x,y+3,w,1,'parch',.5); c.rect(x,y,w,1,'parch',.95)
  c.rect(x-1,y,2,4,'parch',.6); c.rect(x+w-1,y,2,4,'parch',.6); c.rect(x+w//2,y,1,4,'red',.6)

def shelf_books(c,x0,x1,base,seed=1):
  r=random.Random(seed);x=x0
  while x<x1-2:
    w=r.choice([2,2,3,3,4]);h=r.randint(7,11);m=r.choice(['red','red','green','blue','ochre','red','parch'])
    if r.random()<.1: # jar
      m='teal';w=4;h=5;c.rect(x,base-h,w,h,m,.6);c.rect(x+1,base-h-1,2,1,'wood',.6);c.px(x+1,base-h+1,'teal',.95);x+=w+1;continue
    if x+w>x1: break
    lean=r.random()<.08
    c.rect(x,base-h,w,h,m,.5);c.rect(x,base-h,1,h,m,.7);c.rect(x,base-h+2,w,1,'ochre',.75)
    x+=w+(1 if r.random()<.25 else 0)

def cat(c,x,y):
  # loaf cat lying, ~16x7, at baseline y
  g='ginger'
  c.shape(lambda X,Y: (.5+.25*(1-(Y-(y-7))/7)) if ((X-(x+7))/7.5)**2+((Y-(y))/6.5)**2<=1 and Y<y else False,g,.6,box=(x-1,y-8,x+16,y))
  c.shape(lambda X,Y: .7 if ((X-(x+14))/3.6)**2+((Y-(y-4))/3.2)**2<=1 else False,g,.7,box=(x+9,y-9,x+19,y))
  c.px(x+12,y-8,g,.7);c.px(x+12,y-7,g,.7);c.px(x+16,y-8,g,.7);c.px(x+16,y-7,g,.7)
  c.px(x+13,y-4,'black',.3);c.px(x+15,y-4,'black',.3)
  for i in (4,7,10): c.px(x+i,y-6,g,.35);c.px(x+i,y-5,g,.4)
  c.rect(x-3,y-1,4,1,g,.55);c.px(x-3,y-2,g,.55)

# ---------------- splash 160x224 ----------------
def splash():
  c=C(160,224,amb=.30)
  c.stones(0,0,160,224,bw=14,bh=8,v=.5)
  # vault ribs at top
  for side in (-1,1):
    c.shape(lambda x,y,s=side: .35 if abs(((x-80)*s)-(-(y-6)**2/14+70))<1.6 and y<30 else False,'stone',.6,box=(0,0,160,32))
  ins1,_=c.lancet(42,30,44,148);ins2,_=c.lancet(118,30,44,148)
  for cx,ins in ((42,ins1),(118,ins2)):
    # stars
    r=random.Random(cx)
    for k in range(10):
      x=cx-18+r.randint(0,36);y=40+r.randint(0,60)
      if ins(x,y,3): c.px(x,y,'moon',.6+r.random()*.4,True)
    # tracery: mullion + transoms + trefoil ring
    c.shape(lambda x,y,cx=cx,ins=ins: .45 if ins(x,y,3) and (abs(x-cx)<1 or (y-30)%22<1.2 and y>66) else False,'stone',.45,box=(cx-22,30,cx+22,148))
    c.shape(lambda x,y,cx=cx: .45 if 6.2<math.hypot(x-cx,y-48)<8 else False,'stone',.45,box=(cx-9,38,cx+9,58))
    c.shape(lambda x,y,cx=cx,ins=ins: .5 if ins(x,y,3) and (((x-cx)+(y-80))%6<1 or ((x-cx)-(y-80))%6<1) else False,'glass',.0,True,box=(cx-22,60,cx+22,148))
  # moon in right window
  c.shape(lambda x,y: (.95 if math.hypot(x-126,y-56)<6 and math.hypot(x-129,y-54)>5 else False),'moon',.9,True,box=(118,48,134,64))
  # sills
  c.bevel(16,148,52,4,'stone',.55);c.bevel(92,148,52,4,'stone',.55)
  # central column with niche and candle
  c.bevel(72,24,16,140,'stone',.45,.15,.2)
  c.shape(lambda x,y: .2 if (abs(x-80)<5 and y>96 and y<126) or (math.hypot(x-80,y-96)<5 and y<=96) else False,'stone',.2,box=(74,88,86,127))
  candle(c,79,124,7,holder=False,big=.6)
  # hanging chandelier ring
  c.rect(79,0,1,14,'iron',.5)
  c.shape(lambda x,y: .55 if abs(((x-80)/16)**2+((y-18)/3)**2-1)<.25 else False,'iron',.55,box=(62,13,99,23))
  for x in (66,74,86,94): candle(c,x-1,17,4,holder=False,big=.55)
  # bookshelf left edge & right edge peeking
  for (x0,x1) in ((0,12),(148,160)):
    c.rect(x0,40,x1-x0,110,'wood',.3)
    for b in (62,86,110,134): c.rect(x0,b,x1-x0,2,'wood',.6);shelf_books(c,x0+1,x1-1,b,seed=b+x0)
  # desk
  c.rect(0,164,160,60,'wood',.35)
  c.bevel(0,160,160,6,'wood',.6,.25,.3)
  for x in range(0,160,22): c.rect(x,166,1,58,'wood',.2)
  c.rect(0,166,160,2,'black',.5)
  # items on desk (baseline 160)
  book_stack(c,108,160,[(30,6,'red',0),(26,5,'red',3),(28,5,'green',1),(22,4,'blue',4)])
  scroll(c,98,154,16); scroll(c,120,138,14)
  candle(c,58,154,22); candle(c,70,154,30); candle(c,46,154,14)
  # open book left
  c.shape(lambda x,y: (.8 - .3*abs(x-24)/14) if abs(x-24)<15 and 152<=y<160 and y>=152+abs(x-24)*0.12 else False,'parch',.8,box=(8,148,40,160))
  c.rect(24,152,1,8,'parch',.4)
  for y in (154,156): c.rect(12,y,9,1,'parch',.45);c.rect(27,y,9,1,'parch',.45)
  # inkpot & quill
  c.rect(88,154,6,6,'black',.6);c.rect(89,153,4,1,'iron',.5)
  c.shape(lambda x,y: .85 if abs((x-91)-(156-y)*0.45)<1.1 and 136<y<155 else False,'parch',.85,box=(88,134,102,156))
  # cat sleeping on desk
  cat(c,18,160)
  # rug/floor hint
  c.light(65,128,.8,80)
  return c.render()

# ---------------- wall banner 400x50 ----------------
def banner():
  c=C(400,50,amb=.32,seed=7)
  c.stones(0,0,400,50,bw=12,bh=7,v=.5)
  wins=[]
  for cx in (66,334):
    ins,_=c.lancet(cx,3,30,48,frame=2);wins.append(cx)
    r=random.Random(cx)
    for k in range(6):
      x=cx-12+r.randint(0,24);y=8+r.randint(0,26)
      if ins(x,y,2): c.px(x,y,'moon',.7,True)
    c.shape(lambda x,y,cx=cx,ins=ins: .45 if ins(x,y,2) and (abs(x-cx)<1 or (y>20 and (y-20)%11<1)) else False,'stone',.45,box=(cx-16,3,cx+16,48))
    c.shape(lambda x,y,cx=cx: .45 if 3.8<math.hypot(x-cx,y-12)<5 else False,'stone',.45,box=(cx-6,6,cx+6,18))
  c.shape(lambda x,y: .95 if math.hypot(x-71,y-16)<3.5 and math.hypot(x-73,y-15)>3 else False,'moon',.9,True,box=(66,11,76,21))
  # shelves
  for (x0,x1) in ((0,46),(90,310),(354,400)):
    c.rect(x0,0,x1-x0,50,'wood',.22)
    for b in (15,31,47): c.rect(x0,b,x1-x0,2,'wood',.6);c.rect(x0,b+2,x1-x0,1,'black',.5);shelf_books(c,x0+2,x1-2,b,seed=b*31+x0)
    c.rect(x0,0,2,50,'wood',.5);c.rect(x1-2,0,2,50,'wood',.4)
  # gap for chandelier in middle shelf: draw a stone pillar
  c.stones(186,0,214,50,bw=12,bh=7,v=.5);c.rect(186,0,1,50,'black',.5);c.rect(213,0,1,50,'black',.5)
  c.rect(199,0,1,10,'iron',.5)
  c.shape(lambda x,y: .55 if abs(((x-200)/11)**2+((y-14)/2.2)**2-1)<.3 else False,'iron',.55,box=(187,10,214,19))
  for x in (191,197,203,209): candle(c,x-1,13,3,holder=False,big=.55)
  # candles on shelves
  for (x,b) in ((120,31),(160,15),(250,47),(290,31),(20,31),(372,15)):
    c.rect(x-1,b-4,6,4,'parch' if x%2 else 'red',.5)
    candle(c,x,b-4,5,holder=False,big=.7)
  return c.render()

# ---------------- icon 32x32 ----------------
def icon():
  c=C(32,32,amb=.25,seed=5)
  c.stones(0,0,32,32,bw=8,bh=5,v=.5)
  ins,_=c.lancet(16,3,20,24,frame=2)
  c.shape(lambda x,y: .45 if ins(x,y,2) and abs(x-16)<.6 else False,'stone',.45,box=(5,3,27,24))
  c.shape(lambda x,y: .95 if math.hypot(x-20,y-9)<2.6 and math.hypot(x-21,y-8)>2.2 else False,'moon',.9,True,box=(16,5,24,13))
  c.px(10,8,'moon',.8,True);c.px(12,14,'moon',.6,True);c.px(21,16,'moon',.6,True)
  c.rect(0,24,32,8,'wood',.4);c.bevel(0,23,32,2,'wood',.6)
  c.bevel(19,19,11,3,'red',.55);c.bevel(20,16,9,3,'green',.55);c.rect(28,17,1,1,'parch',.7)
  c.rect(14,15,3,8,'wax',.8);c.rect(16,15,1,8,'wax',.55);c.px(15,14,'black',.5)
  for (dx,dy,v) in ((15,13,.95),(15,12,.8),(15,11,.5),(14,13,.4),(16,13,.4)): c.px(dx,dy,'flame',v,True)
  c.rect(12,23,7,1,'iron',.6)
  c.light(15,12,1.15,22)
  return c.render()

# ---------------- desk still life 120x40 ----------------
def still():
  c=C(120,40,amb=.35,seed=9)
  c.rect(0,0,120,40,'black',0)  # transparent later
  c.rect(0,30,120,10,'wood',.4);c.bevel(0,28,120,3,'wood',.65)
  book_stack(c,64,28,[(26,5,'red',0),(22,4,'green',3),(24,4,'blue',1)])
  cat(c,70,15)
  candle(c,34,24,14)
  c.rect(92,18,10,10,'teal',.55);c.rect(102,20,3,6,'teal',.4);c.rect(93,18,8,1,'wood',.5);c.rect(92,18,1,10,'teal',.75)
  scroll(c,6,24,18)
  c.rect(108,22,6,6,'black',.6)
  c.shape(lambda x,y: .85 if abs((x-111)-(23-y)*0.45)<1.1 and 6<y<23 else False,'parch',.85,box=(108,4,122,24))
  im=c.render().convert('RGBA');a=np.array(im);m=c.mat==MATS.index('black');m&=(c.val==0);a[m,3]=0
  return Image.fromarray(a)

if __name__=='__main__':
  out=sys.argv[1]
  splash().crop((0,0,160,172)).save(out+'/splash.png');banner().save(out+'/wall.png');icon().save(out+'/icon32.png');still().save(out+'/still.png')

def wood_tile():
  # seamless 64x32 tile of dark oak planks for the desk background
  c=C(64,32,amb=.62,seed=11)
  r=random.Random(4)
  for row in range(4):
    y0=row*8;off=(row*23)%64
    for j in range(y0,y0+8):
      for i in range(64):
        ii=(i+off)%64
        v=.5+.08*math.sin(ii*.35+row*2+math.sin(j*1.3)*1.2)+(r.random()-.5)*.06
        if j==y0: v=.25
        if j==y0+1: v+=.08
        if ii==0: v=.25
        c.px(i,j,'wood',v)
    for k in range(2):
      kx=(r.randint(4,60)+off)%64;c.px(kx,y0+4,'wood',.3);c.px(kx+1,y0+4,'wood',.33)
  return c.render()
if __name__=='__main__': wood_tile().save(sys.argv[1]+'/wood.png')
