from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor as hx
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
from math import *
import xml.etree.ElementTree as ET
from shell import T, BAND, PANELS, SCREW_X, SIDE_HEIGHT, UPPER_IN, LOWER_IN
import sys
sys.path.insert(0,'software')
import paper_tape as pt
for f,b in [('R','ibm-plex-sans/IBMPlexSans_400Regular'),('B','ibm-plex-sans/IBMPlexSans_700Bold'),('T','space-grotesk/SpaceGrotesk_700Bold'),('M','dm-mono/DMMono_400Regular')]:
 fm.registerFont(TTFont(f,'tools/fonts/'+b+'.ttf'))
W,H=1440,960
c=Canvas('docs/Cassette-Cutaway.pdf',pagesize=(W,H),invariant=True)
c.setTitle('TURING 01  /  Cutaway of a paper-tape computer')
c.setAuthor('Paper tape workshop')
ink='#242B2B';mid='#52605C';g='#88958C';brown='#886A4D';br='#AE8A61';cr='#F6E9CC';iv='#FFFAEB';bkg='#FBF6E9';red='#B23919';o='#E54F16';gold='#F0AB26';te='#056A67';t2='#57ABA3';pal='#D7ECE3';tau='#D1C7AF';rule='#C5B9A0';grey='#7C8783';blue='#374950'
walnut='#724128';espresso='#282422';brass='#CBA269';black='#19181A'
front_screws=(SCREW_X,490-SCREW_X)
def style(fill,edge,lw):
 if fill:c.setFillColor(hx(fill))
 if edge:c.setStrokeColor(hx(edge));c.setLineWidth(lw)
 return {'fill':bool(fill),'stroke':bool(edge)}
def rect(x,y,w,h,r=0,f=None,s=None,lw=1):
 kw=style(f,s,lw)
 if r:c.roundRect(x,y,w,h,r,**kw)
 else:c.rect(x,y,w,h,**kw)
def dot(x,y,r,f=None,s=None,lw=1):c.circle(x,y,r,**style(f,s,lw))
def text(x,y,a,fs=18,f='R',color=ink,align='l'):
 c.setFillColor(hx(color));c.setFont(f,fs)
 {'l':c.drawString,'c':c.drawCentredString,'r':c.drawRightString}[align](x,y,a)
def line(x,y,xx,yy,color=ink,th=1,dash=[]):
 c.setStrokeColor(hx(color));c.setLineWidth(th);c.setDash(dash);c.line(x,y,xx,yy);c.setDash([])
def poly(pts,f=None,s=None,lw=1,close=True,dash=[]):
 c.setDash(dash);p=c.beginPath();p.moveTo(*pts[0])
 for xy in pts[1:]:p.lineTo(*xy)
 if close:p.close()
 c.drawPath(p,**style(f,s,lw));c.setDash([])
def wire(pts,col=ink,w=1,dash=[]):poly(pts,None,col,w,False,dash)
def para(x,y,width,content,fs=18,leading=23,font='R',col=mid):
 lines=simpleSplit(content,font,fs,width)
 for i,ln in enumerate(lines):text(x,y-i*leading,ln,fs,font,col)
 return len(lines)
def arrow(x,y,xx,yy,col=ink,th=1.6,sz=7,shaft=True):
 a=atan2(yy-y,xx-x);d=cos(a)*sz;e=sin(a)*sz
 if shaft:line(x,y,xx-d*.6,yy-e*.6,col,th)
 poly([(xx,yy),(xx-d-.44*e,yy-e+.44*d),(xx-d+.44*e,yy-e-.44*d)],col,None)
def screw(x,y,r=3,col=ink,head='#F3E8D2'):
 dot(x,y,r,'#A49782',col,.5);dot(x-.15,y+.3,r*.8,head,col,.25)
 for a in [pi/7,pi/7+pi/2]:
  u=cos(a)*r*.57;v=sin(a)*r*.57
  line(x-u,y-v,x+u,y+v,col,r*.23)
def bubble(x,y,num,r=8.5,bg=ink):
 dot(x,y,r,bg,iv,r*.095);text(x,y-.388*r,str(num),r*1.07,'T',iv,'c')
def head(pg,title,caption):
 c.setLineCap(1);c.setLineJoin(1)
 rect(0,0,W,H,f=bkg)
 rect(50,887,37,38,4,None,ink,2.6);text(68.5,896,'A',27,'T',ink,'c')
 text(100,895,'TURING',32,'T')
 for j,col in enumerate([gold,o,red]):rect(244,891+j*10,124,10,0,col)
 text(389,899,'PAPER TAPE COMPUTER     /     REVISION B',16,'M',mid)
 text(W-50,899,caption+'     '+pg+' / 04',16,'M',mid,'r')
 line(50,871,W-50,871,ink,1.8)
 text(48,808,title,49,'T')
def footer(l,r):
 line(50,61,1390,61,ink,1.5)
 text(50,28,l,14.8,'M',mid);text(1390,28,r,14.8,'M',mid,'r')
def start(x,y,k=1):
 c.saveState();c.translate(x,y);c.scale(k,k)
def end():c.restoreState()
def coil(x,lo,hi):
 a=lo+2;b=hi-2
 line(x,lo,x,a,ink,.8);line(x,b,x,hi,ink,.8)
 wire([(x,a)]+[(x+(-1)**i*2.4,a+(b-a)*(i+.5)/17) for i in range(17)]+[(x,b)],mid,.85)
def shell():
 rect(1.8,-3,490,300,0,'#C7BBA2')
 rect(0,0,490,300,0,walnut,ink,1)
 rect(T,13,490-2*T,SIDE_HEIGHT,0,'#F0E8D6',brown,.7)
 rect(0,0,490,13,0,black,ink,.5)
 for i in range(13):
  x=18+i*37.4
  for j in range(8):
   y=19+j*37.4
   line(x-1,y,x+1,y,'#B2A892',.35);line(x,y-1,x,y+1,'#B2A892',.35)
 for x in front_screws:
  for y,h,pilot in [(13,58,22),(300-T-60,60,288)]:
   rect(x-6.35,y,12.7,h,0,'#EBD7B4',brown,.55)
   dot(x,pilot,1.2,brown,ink,.25)
def motor(x,y,r=21):
 rect(x-r,y-r,2*r,2*r,4,mid,ink,.7)
 rect(x-r+1.8,y-r+1.8,2*r-3.6,2*r-3.6,3,'#A8ABA2',ink,.55)
 for i in [-1,1]:
  for j in [-1,1]:screw(x+15.5*i,y+15.5*j,2.1)
 dot(x,y,10.8,mid,ink,.8);dot(x,y,6,'#C3C6BA',ink,.5)
def roller(x,y,r,col=mid,core=3):
 dot(x+.4,y-1,r,'#B4AB98');dot(x,y,r,col,ink,.65)
 dot(x,y,r-.95,None,iv,.4);dot(x,y,r*.69,'#AFB1A5',ink,.55)
 dot(x,y,r*.56,'#E8E7D9',mid,.45)
 dot(x,y,core,ink,ink,.5);dot(x-.3,y+.4,core*.67,'#B3B4A9')
def reel(x,y,r,phase):
 dot(x+1.5,y-2,59,'#BAAF97')
 dot(x,y,59,'#D0B382',ink,1)
 dot(x,y,57.6,'#F5E5C3',iv,1.1)
 dot(x,y,55.4,None,br,.5)
 for i in range(6):
  a=i*pi/3+phase;u=x+44.5*cos(a);v=y+44.5*sin(a)
  dot(u,v-.6,9.8,iv);dot(u,v,9.6,'#78654D',ink,.5);dot(u,v-.7,8.4,'#AC9E83')
  dot(u,v-.9,7.75,'#D2C5A9')
 for j in range(round((r-30)/.6)+1):
  dot(x,y,r-j*.6,'#FFFCF2',br,.19)
 dot(x,y,r,None,o,1.05)
 dot(x,y,30,'#AB8C68',ink,.7);dot(x,y,28.7,'#E4CDA1',iv,.6)
 dot(x,y,23.3,'#F0DFBD',brown,.45)
 # Rear hub and simplified metal shaft nose
 dot(x,y,13.2,mid,ink,.6);dot(x,y,10.6,'#C2C2B7',ink,.7)
 for i in range(4):
  a=phase+i*pi/2
  screw(x+6.35*cos(a),y+6.35*sin(a),1.8)
 dot(x,y,3.3,ink);dot(x,y,2.45,'#E8E2CF')
 pts=[(x+18.3*cos(radians(a)),y+18.3*sin(radians(a))) for a in range(19,151,2)]
 wire(pts,brown,.9);arrow(*pts[-4],*pts[-1],brown,1,4.7,False)
def spring_roller(x):
 rect(x-12,40,24,82,2,'#CEBC99',mid,.6)
 rect(x-26,40,52,6,1,'#C7B18C',mid,.65)
 for k in [-1,1]:screw(x+20*k,43,1.9)
 rect(x-4.4,55.7,8.8,45.6,4.4,ink,brown,.5)
 rect(x-1.8,60,3.6,37,1.8,'#AAAB9A')
 for h in (64,95):
  rect(x+13,h-3.5,10,7,1,te,ink,.55)
  rect(x+12,h-1.5,6,3,0,'#F0E8D6')
 coil(x,91,115);screw(x,117,2)
 roller(x,79,14,te,4)
 arrow(x-18,85,x-18,99,te,.9,4)
 arrow(x-18,75,x-18,61,te,.9,4)
def circuit():
 for x,target in [(63,133),(245,164),(427,357)]:
  for i,col in enumerate([te,brown,red,ink]):
   off=i*1.8
   xp=x-19+off
   wire([(xp,272),(xp,277+off),(target+off,277+off),(target+off,191 if x!=245 else 46)],col,.92)
 for i in range(5):
  wire([(253+i*1.8,254),(253+i*1.8,228),(275+i*1.8,212),(275+i*1.8,142),(253+i*1.8,132),(253+i*1.8,123)],mid if i%2 else brown,.65)
 for x,n in [(63,'M1'),(245,'M2'),(427,'M3')]:
  rect(x-27,257,54,19,2,ink,ink,.65)
  rect(x-26,258,52,17,1,'#40766C')
  text(x-22,264,n,7,'M',iv)
  rect(x-7,260,23,13,1,'#A4B994',ink,.4)
  rect(x,263,9,7,1,ink)
  for i in range(8):
   for j in [261.1,271.8]:dot(x-5+i*2.7,j,.58,iv)
  dot(x+21,266.5,3.9,ink);dot(x+21,266.5,3,'#C0C5B5')
  line(x+19,266.5,x+23,266.5,mid,.55)
 # Pi
 x=202.5;y=193
 rect(x+1,y-1,85,56,3,'#ADA58F')
 rect(x,y,85,56,3,'#427A69',ink,.8)
 for i in range(6):
  wire([(x+8,y+12+i*1.05),(x+15,y+12+i*1.05),(x+19+i*1.05,y+16+i*1.05),(x+19+i*1.05,y+30)],'#97AD88',.42)
 rect(x+6,y+46,54,6,1,ink)
 for i in range(20):
  for j in [47.7,50.3]:dot(x+8+i*2.62,y+j,.66,'#D8B572')
 for i in [3,20,37]:
  rect(x+68,y+i,17.2,13.8,.7,'#BCC4B4',ink,.5)
  line(x+71,y+i+2,x+71,y+i+11,iv,.45)
 for i in [11,25,40]:
  rect(x+i,y-.2,11,6,.6,'#C1C4B7',ink,.45)
 for i,j in [(4,4),(62,4),(62,52),(4,52)]:screw(x+i,y+j,1.95)
 rect(x+26,y+16,25,21,1.5,ink,iv,.5)
 text(x+38.5,y+23,'Pi',10,'T',iv,'c')
 rect(x+5,y+23,9,9,.6,ink)
 for k in range(4):rect(x+56,y+10+k*7,7,4,.5,'#1F4740')
 rect(197,157,96,21,4,ink,brown,.65)
 rect(199,159,92,17,3,'#433929',grey,.5)
 for i in range(8):
  X=206.5+i*11
  dot(X,167.5,4.4,ink,'#AC8447',.5)
  dot(X,167.5,3.3,'#F89917' if i==7 else '#6B3926')
  dot(X-.68,168.5,1.4,'#FFF4A8' if i==7 else '#A25426')
  text(X,160.45,str(128>>i),2.55,'M',cr,'c')

def run():
 a=[(133,191,33),(38,59.35,6.35),(83,79,-14),(128,59.35,6.35),(362,59.35,6.35),(407,79,-14),(452,59.35,6.35),(357,191,31.6)]
 points=[];segments=[]
 for (x,y,r),(u,v,s) in zip(a[:-1],a[1:]):
  ang=atan2(v-y,u-x)-asin((s-r)/hypot(u-x,v-y))
  p=(x+r*sin(ang),y-r*cos(ang));q=(u+s*sin(ang),v-s*cos(ang))
  if points:
   t=atan2(points[-1][1]-y,points[-1][0]-x)
   z=atan2(p[1]-y,p[0]-x)
   sweep=(z-t)%(2*pi) if r>0 else -((t-z)%(2*pi))
   assert abs(sweep)<pi
   points.extend([(x+abs(r)*cos(t+sweep*j/28),y+abs(r)*sin(t+sweep*j/28)) for j in range(1,28)])
  points.extend([p,q]);segments.append((p,q))
 wire(points,iv,3.75);wire(points,red,2.55);wire(points,'#F25D18',1.58)
 for idx,pix in [(0,.61),(3,.27),(3,.78),(6,.41)]:
  (x,y),(u,v)=segments[idx];dx=u-x;dy=v-y
  X=x+dx*pix;Y=y+dy*pix
  arrow(x,y,X,Y,red,1,8.3,False)
 for idx in (0,6):
  (x,y),(u,v)=segments[idx]
  for j in range(6):
   x1=x+(u-x)*j/6;y1=y+(v-y)*j/6
   assert abs(hypot(x1-245,y1-192))>75
def front():
 head('01','Inside the cassette','FRONT CUTAWAY')
 text(1390,815,'Faceplate removed   /   Busy Beaver, command 12',18,'R',mid,'r')
 start(53,163,2.015)
 shell();circuit()
 reel(133,191,33,pi/6);reel(357,191,31.6,pi/6+.34)
 for xx in [83,407]:spring_roller(xx)
 for xx in [38,128,362,452]:
  rect(xx-9,13,18,46.35,.3,'#CFBF9E',mid,.49)
  dot(xx,59.35,9,'#CFBF9E',mid,.5)
  dot(xx,59.35,6.35,iv,ink,.56)
  dot(xx,59.35,4.75,None,tau,.48)
  rect(xx-9,13,18,5.2,.25,'#AE9879',mid,.4)
 motor(164,45)
 rect(138,13,52,6,1,br,ink,.55)
 rect(152,19,24,55,2,'#DDC599',ink,.5)
 roller(164,45,8,ink);roller(164,64,11)
 # Bed, mirror and optics
 rect(191,45,108,6,1.5,mid,ink,.45);rect(191,51,108,1.7,0,'#FFFCF5',mid,.4)
 rect(198,22,5,23,.6,'#C4AB80',mid,.55);rect(287,22,5,23,.6,'#C4AB80',mid,.55)
 rect(191,18,108,5,.6,'#D6BD95',mid,.55)
 for X in [181,304.5]:rect(X,54.4,4.5,29.3,.5,mid,ink,.45)
 rect(185.5,64,119,18,1.2,ink,ink,.5)
 for X in [190,300]:screw(X,72.7,2.6)
 rect(181,55.6,128,2,.35,'#CCE9E2',te,.38)
 for X in (241.5,248.5):line(X,55.7,X,57.5,red,.75)
 rect(195,65,100,16,1.2,ink,ink,.5)
 rect(196,67,98,12,.5,'#B7D7D4',mid,.5)
 rect(209,68.4,72,9.2,.5,iv)
 for i,j in enumerate(snippet):text(245+(i-4)*8,70.1,j,8.2,'M',ink,'c')
 for i in [-1,1]:line(245+i*3.5,68.3,245+i*3.5,77.7,red,.9)
 rect(224,129,42,2,1,'#37584F',ink,.6)
 rect(231,123,28,6,1,mid,ink,.55)
 rect(237,115,16,8,1,ink,ink,.5)
 rect(236,114,18,2,1,te,ink,.5)
 for i in range(3):line(237,117+i*2,253,117+i*2,'#7C8F88',.55)
 for side in [-1,1]:line(245+side*3,113,245+side*13,82,te,.65,[2,2])
 # Section ticks
 for y in [142,28]:
  line(245,y-5,245,y+5,te,.8)
  arrow(256,y,244,y,te,.9,4)
  text(258,y-2.6,'B',8,'T',te)
 run()
 # Integrated labels
 for X,V,N in [(133,112,'SUPPLY'),(357,112,'TAKE-UP')]:
  text(X,V,N,7.3,'M',mid,'c')
 for X,Y,V in [(86,226,1),(38,103,2),(183,84,3),(211,105,4),(291,95,5),(286,233,6)]:
  bubble(X,Y,V,8.7,te if V in [4,5] else ink)
 
 
 # Labels beneath parts
 for xx,s in [(83,'TENSION'),(407,'TENSION')]:
  text(xx,25,s,6.9,'M',mid,'c')
 
 end()
 for k,(title,desc) in enumerate([
 ('Reel motors','Each reel has its own motor behind its hub. Wind the paper printed side in on both reels.'),
 ('Tension rollers','Go under each white guide and over each spring roller. Cut four 68 mm guides from the acetal rod.'),
 ('Paper drive','A third motor turns the lower roller. The top roller presses the paper against it.'),
 ('Camera','The lens looks down at the marks beside the symbols. Both are on the upper face.'),
 ('Viewing mirror','Two M3 pivots tilt the mirror. Align the command between the red lines in the front slit.'),
 ('Raspberry Pi','The Pi drives the eight LEDs, here showing a cell value of 1. The three motor drivers sit up top.')]):
  x=1082;y=751-104*k
  bubble(x,y+4,k+1,15.1,te if k in (3,4) else ink)
  text(x+24,y-2,title,21.5,'T')
  cnt=para(x+24,y-27,290,desc,16.7,20.4)
  assert cnt<=3,(title,cnt)
  if k<5:line(x+24,y-83,1390,y-83,rule,.8)
 # Bottom note
 arrow(53,108,108,108,o,4.3,17)
 text(126,101,'PAPER PATH',17.6,'M',red)
 text(283,101,'Leave 1 m blank at each end. Step 8 mm right per command. On a backward jump, reverse all three motors.',18.7,'R',ink)
 footer('WALNUT SHELL    /    490 × 300 mm INCLUDING BASE    /    Ø118 mm REELS','NEAR SUPPORTS AND REEL FLANGES CUT AWAY FOR CLARITY')
 c.showPage()
snippet=pt.DEMOS['bb2'][7:16][::-1]
front()
def dim(x1,y1,x2,y2,s,side=1,fs=3.55,colour=mid):
 start(x1,y1);c.rotate(degrees(atan2(y2-y1,x2-x1)))
 L=hypot(y2-y1,x2-x1)
 for xp in [0,L]:line(xp,-1.55,xp,1.55,colour,.18)
 line(0,0,L,0,colour,.22)
 arrow(4,0,0,0,colour,.22,1.85,False)
 arrow(L-4,0,L,0,colour,.22,1.85,False)
 text(L/2,1.55 if side>0 else -1.5-fs*.8,s,fs,'M',colour,'c')
 end()
def glyph(x,y,j,k,col=ink):
 start(x,y,k)
 if j in '<>':
  d=1 if j=='>' else -1
  wire([(-1.38*d,2.05),(1.38*d,0),(-1.38*d,-2.05)],col,.74)
 elif j in '+-':
  line(-1.8,0,1.8,0,col,.76)
  if j=='+':line(0,-1.8,0,1.8,col,.76)
 elif j in '[]':
  d=1 if j==']' else -1
  wire([(-d*.92,2.3),(.92*d,2.3),(.92*d,-2.3),(-d*.92,-2.3)],col,.77)
 end()
def optics():
 head('02','How the mirror works','SECTION B')
 text(1390,815,'Side view   /   Front at left   /   Paper moves out of the page',18,'R',mid,'r')
 # This is the section looking from the machine's right, with depth to the right.
 # With the viewer at +x the forward physical motion is OUT of the page.
 rect(50,270,816,495,11,'#F3EBD9',rule,1.2)
 rect(896,270,494,495,11,'#FAF1DE',rule,1.2)
 text(74,731,'B   /   READER CROSS-SECTION',16.6,'M',mid)
 text(799,731,'REAR',15.5,'M',mid,'r');arrow(809,736,841,736,mid,1.8,8)
 text(918,731,'TAPE FROM ABOVE',16.6,'M',mid)
 arrow(1277,737,1362,737,o,3.2,13)
 start(230,104,5.0)
 # Front shell and aperture
 for a,b in [(35,64),(82,122)]:
  rect(0,a,T,b-a,0,'#DDC198',ink,.4)
  for y in range(a+2,b-1,3):
   line(.2,y-1.5,T-.2,y+1.5,br,.2)
  line(0,a,0,b,walnut,.52)
 for a,b in [(35,64),(82,92)]:rect(-.13,a,.13,b-a,0,espresso)
 rect(-.28,101,.28,21,0,cr)
 for a in [62,82]:rect(-1.44,a,1.44,2,0,espresso,brass,.22)
 rect(T,58,2.03,30,.1,'#C1E3DA',te,.23)
 for y in [65,76,78]:line(T+.3,y,T+1.83,y+2,iv,.32)
 # Eye looking through transparent bezel
 def eye(x,y):
  p=c.beginPath();p.moveTo(x-9,y);p.curveTo(x-3,y+6.7,x+4,y+6.7,x+10,y);p.curveTo(x+4,y-6.7,x-3,y-6.7,x-9,y)
  c.drawPath(p,**style(iv,ink,.43));dot(x+2,y,4.05,'#9FBAB2',ink,.35);dot(x+2,y,2.35,ink);dot(x+3.3,y+1.2,.76,iv)
  p=c.beginPath();p.moveTo(x-10,y+2);p.curveTo(x-4,y+9.6,x+4,y+9,x+10,y+1.7);c.drawPath(p,**style(None,ink,.31))
 eye(-22,73)
 text(-22,62.4,'Viewer',3.75,'B',ink,'c')
 text(-4,46.7,f'{T:g} mm face',3.3,'B',walnut,'r')
 wire([(-6,45.2),(-6,42.5),(T/2,42.5)],walnut,.28)
 dot(T/2,42.5,.47,walnut)
 text(-15.5,110.4,'Front slit',3.75,'B',ink,'c')
 wire([(-15,108),(-15,93),(-5,80.5),(1,80.5)],mid,.29);dot(1,80.5,.55,mid)
 # Reader bed and paper
 rect(38,46,68,5.7,.8,'#BAB29C',mid,.35)
 rect(39.5,46.3,65,3.1,.2,'#D7D2B9')
 for i in range(41):line(40+i*1.56,46.6,41.3+i*1.56,49.1,'#939784',.19)
 rect(38,50.7,68,1.3,.15,grey,ink,.22)
 rect(43,52,58,1,0,iv,ink,.27)
 rect(43,52.2,58,.5,0,o)
 rect(50.6,52.88,4.8,.46,0,ink)
 for z in range(61,94,4):rect(z-1.4,52.91,2.8,.42,0,ink)
 # Lamp pockets use frosted offcuts. Show light beams behind optical rays.
 poly([(22,59),(22,55),(58,53.4),(46,53.4)],'#FADBA5')
 poly([(103,77),(107,72),(94,53.5),(64,53.5)],'#F8D39B')
 for x,y,tilt in [(17,58,-7),(107,78,-138)]:
  start(x,y);c.rotate(tilt)
  rect(-4,-3.15,6,6.3,.3,ink,ink,.3)
  rect(-2.8,-2.6,4.8,5.2,.3,'#F5BE46',ink,.25)
  rect(2,-1.9,.7,3.8,.2,iv)
  rect(3.6,-4.25,1.9,8.5,.25,'#FFF9CF',brown,.27)
  end()
 text(15,50,'LED',3,'B',brown,'c')
 text(105.5,69,'LED',3,'B',brown,'c')
 # optical fields
 poly([(59.5,53.35),(94.5,53.35),(77,115)],'#BBDDD2')
 for z in [59.5,94.5]:line(z,53.35,77,115,te,.35)
 for z in range(61,94,4):line(z,53.35,77,115,'#85BCB1',.17)
 line(77,53.35,77,115,te,.34,[1.6,1.25])
 # Lens aimed at the rear band, same x
 rect(58,128,38,1.6,.2,te,ink,.32)
 rect(69,125.8,16,2.2,.15,grey,ink,.29)
 rect(67,121.2,20,5.2,.25,mid,ink,.33)
 rect(69.5,116,15,5.4,.5,ink)
 for y in [117,118.4,119.8]:line(69.6,y,84.3,y,grey,.32)
 rect(68.7,115.2,16.6,1,.25,blue,ink,.3)
 rect(71,114.7,12,.7,.27,t2,ink,.2)
 for x in [61,90,92,95]:rect(x,126.45,1.5,1.55,.2,ink)
 text(51.5,119.3,'USB camera',4.2,'B',ink,'r');wire([(54,120.5),(64,120.5),(67,123)],mid,.28)
 dot(67,123,.55,mid)
 text(98.8,91,'Code marks',3.55,'B',te,'c')
 wire([(98.5,89.5),(98.5,72),(91.5,53.5)],te,.3);dot(91.5,53.5,.47,te)
 line(102,53,115,53,g,.23,[1,1]);line(86,115,115,115,g,.23,[1,1]);dim(113,53,113,115,'~62 mm',-1)
 dim(43,42.5,101,42.5,'58 mm paper',-1)
 # Reflection. Surface y+z=126. Near edge z=47, y=79. Far edge z=59, y=67.
 poly([(47,79),(59,67),(60.4,68.4),(48.4,80.4)],'#B9D4D7',ink,.3)
 line(47,79,59,67,ink,.85);line(47,79,59,67,'#75CCBD',.38)
 start(53,73);c.rotate(-45)
 rect(-10,1.9,20,1.7,.06,mid,ink,.19)
 for xx in [-10,8.8]:rect(xx,.4,1.2,2.65,.05,mid,ink,.18)
 end()
 wire([(53.3,89.0),(55,89.0),(55,75.8)],mid,.28)
 text(52.7,88.2,'Tilt tray',3.15,'B',mid,'r')
 start(53,73)
 line(0,0,10.3,0,mid,.23,[.6,.8])
 arc=[(9.15*cos(radians(q)),9.15*sin(radians(q))) for q in range(-45,1)]
 wire(arc,mid,.23)
 
 end()
 # Project the red cursor through a clear bridge, high enough to avoid contact
 rect(48,55.65,10,2.03,.1,'#C9E4DD',te,.18)
 rect(49.5,55.4,7,.38,.04,red)
 for j in [50.75,55.25]:
  wire([(j,55.2),(j,126-j),(-9,126-j)],'#DD9E45',.22,[1.1,1])
 wire([(53,53.4),(53,73),(-10,73)],o,.76)
 arrow(53,56,53,66,o,.7,3.4,False);arrow(30,73,18,73,o,.7,3.65,False)
 arrow(-5,73,-12,73,o,.7,3.1,False)
 dot(53,73,.86,o)
 text(24.4,78.9,'Reflected light',3.83,'B',red,'c')
 text(28,99.8,'45° mirror',4.7,'T',ink,'c')
 text(28,94.6,'Reflective face below',3.4,'R',mid,'c')
 wire([(28,92.4),(28,87),(35,87),(49.2,77.1)],mid,.31)
 dot(49.2,77.1,.55,mid)
 text(34.4,60.5,'Cursor',3.65,'B',red,'c')
 wire([(41,61.3),(44,61.3),(49.5,55.6)],red,.3)
 dot(49.5,55.6,.45,red)
 text(20,43.9,'Symbol',3.86,'B',ink)
 wire([(34.3,45),(36,45),(36,53.3),(50.65,53.3)],ink,.28)
 dot(50.65,53.3,.42,ink)
 end()
 # Actual B(2) track at steps 16 through 8 in reverse storage order
 start(935,348,5.78)
 rect(0,-.6,72,58,0,'#CBBB9D')
 rect(0,0,72,58,0,iv,mid,.2)
 rect(.1,15.95,71.8,36.3,0,'#D9E9DF')
 rect(.1,5.9,71.8,8.2,0,'#F9D9B9')
 for i in range(1,9):line(8*i,.1,8*i,57.9,'#A9A697',.11,[.85,.7])
 rect(32,1,8,56,.3,None,red,.42)
 for ix,ch in enumerate(snippet):
  t=16-ix
  assert pt.DEMOS['bb2'][t-1]==ch
  X=4+8*ix
  glyph(X,10,ch,1)
  for n,p in enumerate(pt.marks(t,ch)):
   if p=='1':rect(X-1.45,18+4*n-1.45,2.9,2.9,0,ink)
 for xx in [32.45,39.55]:line(xx,6,xx,14,red,.54)
 for z in [0,58]:line(0,z,72,z,mid,.28)
 text(1,54,'BACK',2,'M',mid)
 text(1,1.85,'FRONT',2,'M',mid)
 poly([(36,57),(35,58.9),(37,58.9)],red)
 poly([(36,1),(35,-.9),(37,-.9)],red)
 end()
 text(1143,696,'CURRENT COMMAND',14.4,'M',red,'c')
 rect(921,299,13,13,2,te);text(945,299,'Camera marks',16.8,'B',te)
 rect(1100,299,13,13,2,o);text(1124,299,'Symbols',16.8,'B',red)
 text(1368,299,'8 mm pitch',16,'M',mid,'r')
 # Lower explanation
 text(51,229,'VIEW THROUGH THE FRONT SLIT',16,'M',mid)
 rect(50,114,419,92,0,espresso)
 rect(66,132,386,56,10,black,brass,1.4)
 rect(72,138,374,44,6,iv,br,1.25)
 for ix,ch in enumerate(snippet):glyph(259+(ix-4)*39.6,160,ch,5.35)
 for x in [241.5,276.5]:line(x,139,x,181,red,3)
 text(511,228,'One mirror, one turn',22,'T')
 assert para(511,198,395,'Set the mirror pivot 52.7 mm behind the front and 72.7 mm above the base bottom. Light the paper with two white LED modules through frosted offcuts. Keep the red cursor just above the paper.',18.5,24)<=5
 text(952,228,'One command, two views',22,'T')
 assert para(952,198,434,'Measure from the front edge of the strip. Center the symbols at 10 mm and the nine code lanes at 18 to 50 mm, spaced 4 mm apart. Update the print template and reader to match.',18.5,24)<=5
 footer('FRONT-SURFACE GLASS    /    100 × 17 × 1.9 mm','BRIDGE    /    128 × 10 × 2.03 mm    /    PRINTED SIDE UP')
 c.showPage()
optics()
def motor_profile(z,y):
 # 40 mm illustrative body allowance
 rect(z-2,y-11,3,22,.6,mid,ink,.36)
 rect(z,y-21,40,42,1.45,grey,ink,.42)
 rect(z+.6,y-20,39,40,1,'#B1B4AA',ink,.22)
 rect(z+7,y-21,26,42,.2,'#35423F',ink,.28)
 for i in range(18):line(z+7.5+i*1.42,y-20.4,z+7.5+i*1.42,y+20.4,'#68726B',.17)
 line(z+7.5,y+16.4,z+32.5,y+16.4,'#929B90',.35)
 line(z+7.5,y-16.4,z+32.5,y-16.4,'#141D1C',.46)
 for s in [-1,1]:
  for k in [3,37]:screw(z+k,y+16.5*s,1.52)
 rect(z-24,y-2.5,24,5,.32,'#B1BAB9',ink,.34)
 line(z-23.5,y+1.6,z-3,y+1.6,iv,.53)
 for a in range(3):wire([(z+36+a,y+21),(z+36+a,y+28+a),(z+29,y+28+a)],(te,brown,red)[a],.44)
def body():
 hull=[(0,0),(0,300),(180,300),(180,88),(220,88),(220,0)]
 poly(hull,walnut,ink,.78)
 poly([(T,13),(T,300-T),(UPPER_IN,300-T),(UPPER_IN,88-T),
       (LOWER_IN,88-T),(LOWER_IN,13)],'#EFE4C9',brown,.65)
 line(T+1,299-T,UPPER_IN-1,299-T,iv,.6)
 # at reel
 rect(-1.5,118,6.5,146,.5,ink,ink,.6)
 rect(.2,120,2.6,142,.4,'#C0B28F',ink,.35)
 rect(0,126,T,130,.4,'#7A8780',ink,.3);rect(T,116,3.175,150,.4,'#4B5F60',ink,.28)
 for y in [140,146,218,240]:line(.15,y,T,y+5,'#DBECDB',.4)
 rect(-3,246,7.5,1,0,brown)
 for i in range(13):
  for y in [8,266]:line(.25,y+1.84*i,4,y+1.84*i,'#947851',.36)
 
 # reel cross-section
 rect(38.8,132,3.2,118,.55,cr,ink,.55);rect(102,132,3.2,118,.55,cr,ink,.55)
 rect(42,161,60,60,.3,'#FFFAEF',brown,.45)
 for i in [-1,1]:
  y=191+i*28.8
  rect(42,y-1.2,60,2.4,0,br,ink,.35)
  for n in range(6):
   line(43,191+i*(30.3+n*.5),101,191+i*(30.3+n*.5),o if n==5 else br,.34)
  rect(105.2,191+6.35*i-1.5,5,3,.1,grey,ink,.4)
  rect(99.5,191+6.35*i-1.5,5.7,3,.1,mid,ink,.32)
 rect(105.2,181.5,5,19,.25,'#AAAEA2',ink,.28)
 rect(110.2,184,5,14,.25,'#AAAEA2',ink,.28)
 rect(116,160.75,3,51.25,.3,mid,ink,.32)
 rect(116,160.75,53.5,3,.2,mid,ink,.32)
 rect(113,151,57,9.75,.3,br,mid,.26)
 motor_profile(119,191)
 line(21,191,162,191,mid,.25,[3,1.2,.4,1.2])
 text(71.8,237.5,'REEL',7.6,'M',ink,'c')
 text(72,202,'Ø60 core',6.8,'M',mid,'c')
 text(72,169.5,'Paper',6.85,'B',red,'c')
 wire([(72,167.5),(72,159.5)],red,.4)
 dot(72,159.2,1,red)
 for xp in [38.8,105.2]:line(xp,253,xp,269,g,.35,[1,1])
 dim(38.8,266,105.2,266,'66.4 mm',1,6.45)
 # rear case return
 
 # feed away from edge
 feed_details()
 rect(0,0,220,13,0,black,ink,.5)
 line(2,11,218,11,mid,.4)
 text(74,112.8,'Paper drive below',7.3,'B',ink,'c')
 arrow(74,107,74,91,mid,.5,4)
 # main width dimension
 for i in [0,180]:line(i,301,i,313,g,.3)
 dim(0,310,180,310,'180 mm body',1,7.5)
 for i in [0,220]:line(i,-1,i,-12,g,.3)
 dim(0,-10,220,-10,'220 mm overall',-1,7.4)
 for i in [180,220]:line(i,90,i,105,g,.3)
 dim(180,101,220,101,'40 mm',1,6.2)
def feed_details():
 # two 120 mm shafts, centered 72 mm from the front
 for z in [28,106]:
  rect(z,13,10,61,.35,'#DCBF93',brown,.33)
  for a in range(14):line(z+.5,14+a*4,z+9.5,18+a*4,'#A78558',.22)
  rect(z,58,10,16,.2,'#EADBC3',brown,.27)
 rect(12,60,120,8,.42,'#9FA8A3',ink,.35)
 line(12.4,66.9,131.4,66.9,iv,.65)
 for x,n in [(38.5,10),(55.5,33),(95.5,10)]:rect(x,58.2,n,11.6,.25,cr,ink,.33)
 for z in [48.5,88.5]:
  rect(z,53,7,22,.43,grey,ink,.35)
  line(z+.6,73.8,z+6.4,73.8,iv,.46);line(z+.6,55,z+6.4,55,mid,.48)
  rect(z+1.1,57.1,4.8,13.8,.25,'#BAC3C0',mid,.25)
  line(z+1,64,z+6,64,'#E8E4D7',.5)
 rect(12,41,120,8,.4,'#A7B1AE',ink,.35);line(12.4,47.7,131.5,47.7,iv,.63)
 for z in [28,109]:
  rect(z,34,7,22,.4,grey,ink,.32)
  rect(z+.65,36.4,5.7,17.2,.35,'#BCC3BC',ink,.24)
  line(z+.9,53.2,z+6,53.2,iv,.34)
 rect(45,37.95,54,14.1,.45,'#427A70',ink,.35)
 line(45.4,49.7,98.6,49.7,'#76A897',.5)
 for z in [52,92]:rect(z-2.1,37,4.2,16,1.8,ink,ink,.35)
 line(43,53,101,53,iv,.94);line(43,53,101,53,o,.59)
 rect(155,14.75,3,51.25,0,mid,ink,.25)
 rect(155,14.75,53.5,3,.25,mid,ink,.25)
 rect(155,13,53.5,1.75,.15,gold,red,.19)
 motor_profile(158,45)
 # flex coupling is 25 x 18 mm, 2 mm shaft gap
 rect(120.5,36,25,18,.68,'#A7B3B0',ink,.42)
 line(121.5,52.5,144.3,52.5,iv,.38)
 for zz in [128,131,134]:line(zz,36.6,zz+4,53.35,mid,.72)
 for zp in [124,142]:screw(zp,45,1.77)
 line(9,45,151,45,ink,.17,[2.6,.8,.3,.8])
def depth():
 head('03','Where the motors fit','SIDE PROFILE')
 text(1390,815,'Front at left   /   Proposed clearances in millimeters',18,'R',mid,'r')
 start(84,143,1.94)
 body()
 end()
 # Feed section detail
 rect(562,363,828,400,11,'#F3EBD9',rule,1.2)
 text(588,732,'LOWER DRIVE    /    VIEW ALONG THE PAPER PATH',16.3,'M',mid)
 start(564,346,3.89)
 feed_details()
 for z in [12,132]:line(z,69,z,88,g,.24,[1.2,.9])
 dim(12,86,132,86,'120 mm shaft',1,4.15)
 for z in [120.5,145.5]:line(z,36,z,15,g,.26,[1.2,.9])
 dim(120.5,17,145.5,17,'25 mm',-1,4.15)
 text(72,71,'Pinch bearings',3.5,'B',ink,'c')
 for v in [52,92]:wire([(72+copysign(14.9,v-72),72),(v,78),(v,75.2)],mid,.29)
 text(72,23.7,'Rubber tires',4.45,'B',ink,'c')
 for x in [52,92]:
  wire([(x,37),(x,25),(x+copysign(5,72-x),25)],ink,.3)
  dot(x,37, .59,ink)
 text(72,16.9,'on the drive roller',4.3,'R',mid,'c')
 text(133,25.4,'Coupler',4.3,'B',ink,'c')
 line(133,30,133,36,mid,.35)
 text(181,6.6,'1.5–2 mm shim',4.32,'B',red,'c')
 wire([(199,8.2),(202,8.2),(202,13.8)],red,.32);dot(202,13.8,.47,red)
 text(177,82.7,'Drive motor',4.65,'B',ink,'c')
 wire([(177,80.9),(177,66.3)],mid,.34);dot(177,66.3,.56,mid)
 text(13,23.7,'Front',4.25,'M',mid,'c');text(13,18.2,'post',4.25,'M',mid,'c')
 wire([(20.5,24.8),(25,24.8),(29,29)],mid,.27);dot(29,29,.6,mid)
 end()
 line(563,331,1390,331,rule,1)
 text(563,294,'Allow for the bracket feet',23.5,'T')
 text(994,294,'Set the shaft height',23.5,'T')
 n=para(564,257,385,f'The 53.5 mm feet leave {UPPER_IN-169.5:.2f} mm at the upper back and {LOWER_IN-208.5:.2f} mm at the lower cover. The inner walls sit at depths {UPPER_IN:g} and {LOWER_IN:g} mm. Keep wires and cleats clear. Leave the cover removable.',19.2,25)
 p=para(995,257,391,'Measure from the mounting surface to the shaft center. Subtract that from 32 mm and fit one shim. The drawing shows 1.75 mm under the bracket. Check alignment before tightening.',19.2,25)
 assert max(n,p)<7,(n,p)
 line(564,131,1390,131,rule,1)
 text(564,98,'The side profile combines two sections. The drive is 31 mm inboard of the left reel.',18.5,'B',mid)
 footer('180 mm UPPER BODY    /    40 mm REAR STEP    /    220 mm BASE','MOTOR BODY ALLOWANCE    /    42 × 42 × 40 mm')
 c.showPage()
depth()
def decals():
 # Reuse the actual 1:1 path outlines from the assembly, including the dial scale.
 # The SVG generator uses M followed by straight segments and Z on each ring.
 art=ET.parse('docs/assembly/Turing-01-Walnut.svg')
 for layer in art.findall('{http://www.w3.org/2000/svg}path'):
  path=c.beginPath()
  for ring in layer.get('d').strip('Z').split('Z'):
   for i,point in enumerate(ring.removeprefix('M').split()):
    x,y=map(float,point.split(','))
    (path.lineTo if i else path.moveTo)(x,300-y)
   path.close()
  c.setFillColor(hx(layer.get('fill')))
  c.drawPath(path,fill=1,stroke=0,fillMode=0)

def panel():
 head('04','The walnut enclosure','PANEL LAYOUT')
 text(1390,815,'All sizes in mm   /   Measure stock and allow for the saw kerf',18,'R',mid,'r')
 start(82,294,1.48)
 rect(1.7,-2,490,300,0,'#C2AA83')
 rect(0,0,490,300,0,walnut,ink,1)
 for i in range(1,143):
  y=13+2*i
  grain=[(x,y+.45*sin(x*.021+i*.32)+.3*cos(x*.041+i*.24)) for x in range(1,490,4)]
  wire(grain,['#91583A','#5C301F','#824828'][i%3],.25+.15*sin(i))
 rect(0,0,490,13,0,black,ink,.5)
 decals()
 rect(59.33,122.33,371.34,137.34,68.67,brass)
 rect(59.9,122.9,370.2,136.2,68.1,black)
 rect(63,126,364,130,65,'#342C26',espresso,.5)
 for X,ph in [(133,30),(357,30+degrees(.34))]:
  dot(X,191,59,'#DEC59A',black,.6)
  dot(X,191,56.5,None,brown,.55)
  dot(X,191,19.5,None,brown,.6)
  dot(X,191,2.8,black)
  for n,op in enumerate('[>+<-]'):
   a=radians(ph-60*n)
   dot(X+44.5*cos(a),191+44.5*sin(a),9.6,'#594635',walnut,.5)
   start(X,191);c.rotate(ph-60*n)
   rect(-7.1,37.4,14.2,14.2,2.6,'#B4976F')
   glyph(0,44.5,op,1.52,cr)
   end()
 rect(197,157,96,21,3,black,brown,.5)
 for i in range(8):
  X=206.5+11*i
  dot(X,167.5,3.5,('#765539' if i<7 else gold),br,.7)
  text(X,160,str(128>>i),2.8,'M',iv,'c')
 for x in front_screws:
  for y in (22,288):screw(x,y,4.3,head=brass)
 # Openings and mounting datums
 rect(207,62,76,22,5,black,brass,.7)
 rect(209,64,72,18,3,iv)
 for ix,ch in enumerate(snippet):glyph(245+7.7*(ix-4),73,ch,1.2)
 for X in [241.5,248.5]:line(X,65.5,X,80.5,red,.64)
 for n,x in enumerate((75,97,119,141)):
  dot(x,37,9.65,black);dot(x,37,8.5,None,brass,.55)
  dot(x,37,7.5,'#BF311B' if n==3 else '#4A3E37')
  if n in (0,2):
   a=x-(.9 if n==2 else 0)
   poly([(a-2,34),(a+3,37),(a-2,40)],cr)
  if n==1:
   for a in [x-2.5,x+.75]:rect(a,34.35,1.75,5.3,0,cr)
  if n==2:rect(x+2.65,34,1.05,6,0,cr)
  if n==3:rect(x-2.5,34.5,5,5,0,cr)
 dot(371,37,11,black,mid,.5);line(371,37,375.6,45.5,cr,1.2)
 dim(0,314,490,314,'490',1,8)
 dim(-9,0,-9,300,'300',1,8)
 for X,Y,V in [(36,194,1),(297,73,2),(52,37,3)]:bubble(X,Y,V,8,ink)
 end()
 text(82,264,f'BRASS SCREWS    /    X = {SCREW_X:g} AND {490-SCREW_X:g}    /    HEIGHTS 22 AND 288',14.5,'M',mid)
 text(82,241,'LOWER BACK    /    100 × 34 OPENING, R4    /    FRONT-VIEW CENTER (333, 48)',14.5,'M',mid)
 tx=854
 text(tx,747,'Walnut plywood cut list',25,'T')
 text(tx,717,f'One 2 × 4 ft sheet at {T:g} mm. First dimension follows the grain.',17,'R',mid)
 for x,title,align in [(tx,'Part','l'),(1120,'Saw blank','r'),(1282,'Finished','r'),(1390,'Band edges','r')]:
  text(x,680,title,16.5,'B',mid,align)
 for k,(key,label) in enumerate([('front','Front'),('upper','Upper back'),('lower','Lower back'),
                                 ('return','Step return'),('lid','Lid'),('left','Sides × 2')]):
  part=PANELS[key]
  w,h=part.blank
  Y=649-31*k
  line(tx,Y+21,1390,Y+21,rule,.75)
  text(tx,Y,label,16.5,'B')
  text(1120,Y,f'{w:g} × {h:g}',15.3,'M',te,'r')
  text(1282,Y,f'{part.length:g} × {part.cross:g}',15.3,'M',ink,'r')
  text(1390,Y,{3:'L, R, top',2:'L, R',0:'None'}[part.bands],16,'R',mid,'r')
 line(tx,482,1390,482,rule,.75)
 text(tx,450,'Band the exposed edges',21,'T')
 assert para(tx,424,536,f'Allow {BAND:.2f} mm per banded edge. Fit left and right ends first, then the top where shown. Measure a bonded sample and adjust saw sizes to keep finished dimensions.',17,21)<=3
 assert para(tx,350,536,'Mirror the sides. Cut a 40 deep × 212 high notch from each upper rear corner. Screw the lower back to short cleats for service access.',17,21)<=3
 text(tx,295,'Base and reference points',21,'T')
 assert para(tx,269,536,'Cut a 490 × 220 poplar base. Set the deck top 13 above the bottom. Measure all centers from the lower left of the assembled case.',17,21)<=2
 line(49,224,1390,224,rule,1.3)
 for j,(title,txt) in enumerate([('Reel window','Center the 364 × 130 opening at (245, 191). Cut R65 ends. Fit a 390 × 150 smoke panel behind it. Keep glue out of the viewing area.'),('Instruction slit','Center the 72 × 18 slit at (245, 73). Cut R3 corners. Fit a 100 × 30 clear cover behind it. The arms hold the 128 × 10 cursor bridge.'),('Optional controls','Drill four 16 mm holes at height 37 and x = 75, 97, 119, 141. Fit the dial at (371, 37). Verify the encoder bushing before drilling.')]):
  X=50+j*454
  bubble(X+14,188,j+1,14.3,ink);text(X+36,181,title,21.6,'T')
  assert para(X,151,422,txt,17.2,21.5)<=4
 footer('SATIN WALNUT    /    BLACK BASE EDGE    /    TWO VINYL DECALS','CHECK THE FIT BEFORE CUTTING    /    SEE Cut-List.csv')
 c.showPage()
panel()
c.save()
