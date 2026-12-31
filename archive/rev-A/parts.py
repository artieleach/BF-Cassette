from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from math import pi,cos,sin
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
for f,b in [('R','ibm-plex-sans/IBMPlexSans_400Regular'),('B','ibm-plex-sans/IBMPlexSans_700Bold'),('T','space-grotesk/SpaceGrotesk_700Bold'),('M','dm-mono/DMMono_400Regular')]:
 fm.registerFont(TTFont(f,'tools/fonts/'+b+'.ttf'))
ad=lambda n:f'https://www.adafruit.com/product/{n}'
pol=lambda n:f'https://www.pololu.com/product/{n}'
hd=lambda n:f'https://www.homedepot.com/p/{n}'
sf=lambda k:'https://www.sparkfun.com/'+k+'.html'
motion=[
('Adafruit 324 • NEMA 17 motor',3,14,ad(324),'12 V, 350 mA per phase, 200 full steps per turn.'),
('Adafruit 1297 • motor bracket',3,8.95,ad(1297),'Steel L mount with motor screws. Raise the two reel mounts.'),
('Pololu 1182 • A4988 driver',3,8.95,pol(1182),'One per motor. The included header strips need soldering.'),
('Pololu 1998 • 5 mm hub pair',1,11.49,pol(1998),'Two aluminum hubs with set screws. One per reel.'),
('Pololu 1076 • M3 × 8 mm screws',1,2.38,pol(1076),'25-pack. Use four per hub before bonding the halves.'),
('Adafruit 1176 • 5 to 8 mm coupler',1,4.95,ad(1176),'Only the center motor needs this flex coupling.'),
('Phidgets TRM4000 • four 8 mm shafts',1,17.12,'https://www.phidgets.com/?prodid=730','4 × 120 mm. Estimate includes $10 handling and four $1 cuts.'),
('PwnCNC • 608-ZZ bearings',1,4.99,'https://pwncnc.com/products/608-zz-ball-bearings-10pk','10-pack, 8 × 22 × 7 mm. Use eight. Keep two as spares.'),
('Danco 96726 • #9 O-rings',1,3.78,hd(100299667),'10-pack. Two form the tires on the center drive roller.'),
('Adafruit 3986 • optical slot sensor',4,2.95,ad(3986),'Two per tension roller to detect the limits of its normal range.'),
('Everbilt 24470 • assorted springs',1,5.97,hd(327599350),'For testing. Try four light extension springs, two per roller.')]
electronics=[
('Arducam B0292 • USB camera',1,34.99,'https://www.arducam.com/arducam-usb-autofocus-imx219-b0292.html','Autofocus. Try your own webcam first if it focuses close enough.'),
('Adafruit 2700 • yellow 5 mm LEDs',1,4.95,ad(2700),'25-pack. Use eight, labeled 128 through 1 from left to right.'),
('Adafruit 4294 • 1 kΩ resistors',1,.75,ad(4294),'25-pack. Fit one in series with each indicator LED.'),
('Adafruit 2784 • 10 kΩ resistors',1,.75,ad(2784),'25-pack. Use for driver inputs and four sensor pull-ups.'),
('Adafruit 4786 • 5 × 7 cm protoboards',1,2.95,ad(4786),'Three boards for soldered driver and display circuits.'),
('Adafruit 266 • female jumper leads',1,3.95,ad(266),'40-pack. For logic signals. Cut one end to solder to the boards.'),
('Adafruit 290 • 22 AWG hookup wire',1,2.95,ad(290),'25 ft. Label both ends if using a single color.'),
('Pololu 1774 • 12 V, 3 A adapter',1,21.95,pol(1774),'For the three motor drivers. Power the Pi separately.'),
('LLS1-3A • inline power switch',1,4.99,'https://www.propscenerylights.com/shop/p/inline-rocker-switch','5.5 × 2.1 mm barrel connectors. Put the cutoff within reach.'),
('Pololu 2449 • DC jack to terminals',1,2.95,pol(2449),'Center-positive input. Check polarity before connecting.'),
('Mr Circuit • 100 µF, 25 V capacitors',3,.79,'https://www.mrcircuittechnology.com/collections/electrolytic-capacitors/products/electrolytic-capacitor-100uf-25v-6-3x11mm-105c','One at each driver. Fit close to VMOT and GND.')]
frame=[
('PureBond 2915 • poplar plywood',1,13.06,hd(204853869),'½ in × 2 ft × 2 ft. Cut a base, risers and a camera support.'),
('Bambu Lab • 1 kg black PLA',1,17.99,'https://www.bhphotovideo.com/c/product/1940032-REG/bambu_lab_a00_k00_1_75_1000_spl_us_pla_basic_black.html/overview','Budget includes a full spool. Allow roughly 450 g for the parts.'),
('Gorilla 42001 • clear epoxy',1,5.98,hd(100670610),'Bond the reel halves and drive roller. Avoid bearings and tires.'),
('Everbilt 801552 • #6 × ½ in screws',1,7.27,hd(204275068),'100-pack. For the deck and supports. Pilot-drill the plywood.'),
('Small hardware allowance',1,8,None,'Shims, clips, smooth guides, opaque flags, wire ties and guard.')]
extras=[
('NETUM NT-5890T • receipt printer',1,39.99,'https://www.netum.net/products/nt-5890t-thermal-printer','Select USB and US plug. Verify the adapter and USB cable.'),
('Watson • 2¼ in × 50 ft thermal paper',1,9.95,'https://www.target.com/p/-/A-1013654035','Five rolls. Check roll diameter against the printer before loading.'),
('Adafruit 1503 • momentary button',4,.95,ad(1503),'16 mm panel holes. Run, pause, single-step and reset.'),
('SparkFun • rotary encoder',1,4.95,sf('rotary-encoder-illuminated-rgb'),'Use quadrature contacts for speed. LED illumination is optional.'),
('SparkFun • clear 6 mm knob',1,1.10,sf('clear-plastic-knob'),'Fits the illuminated encoder shaft.')]
def total(items):
 return round(sum(r[1]*r[2] for r in items),2)
core=total(motion+electronics+frame)
print('USD',[(total(rows),len(rows)) for rows in [motion,electronics,frame,extras,extras[:2],extras[2:]]],core,core+total(extras[:2]),core+total(extras))
def money(n):return '$'+format(n,'.2f')
out=Path('archive/rev-A')
c=Canvas(str(out/'Reel-to-Reel-Parts.pdf'),pagesize=(612,792))
c.setTitle('Three-motor Brainfuck machine | Parts and print list')
c.setAuthor('Paper tape workshop')
bg='#FFFFFF'; ink='#142A2B'; teal='#006857'; mid='#40575A'; sea='#E6F3F0'; grey='#A4B9B5'; line='#CFDBD8'; brown='#AD4B24'
def t(x,y,s,size=10,f='R',color=ink,a='l'):
 c.setFont(f,size);c.setFillColor(HexColor(color))
 {'r':c.drawRightString,'l':c.drawString,'c':c.drawCentredString}[a](x,792-y,s)
def rect(x,y,w,h,color):
 c.setFillColor(HexColor(color));c.rect(x,792-y-h,w,h,fill=1,stroke=0)
def rule(x,y,x1,y1,color=line,lw=.6):
 c.setStrokeColor(HexColor(color));c.setLineWidth(lw);c.line(x,792-y,x1,792-y1)
def dot(x,y,r,col):
 c.setFillColor(HexColor(col));c.circle(x,792-y,r,fill=1,stroke=0)
def para(x,y,w,s,fs=10.4,step=13.7,color=ink):
 for j,l in enumerate(simpleSplit(s,'R',fs,w)):t(x,y+j*step,l,fs,'R',color)
 return y+(j+1)*step
def link(x,y,s,url,fs=10.8):
 t(x,y,s,fs,'B',teal);size=fm.stringWidth(s,'B',fs)
 c.linkURL(url,(x,792-y-2,x+size,792-y+fs),relative=0,thickness=0)
 rule(x,y+1.6,x+size,y+1.6,'#91BCB2',.5)
def head(n,label,title,sub):
 t(32,31,'PAPER TAPE    /    '+label,9,'M',teal); t(580,31,'US PRICES    /    31 DEC 2026',9,'M',teal,'r')
 rule(32,39,580,39,teal,1)
 assert fm.stringWidth(sub,'R',10.3)<=548
 t(31,69,title,25,'T');t(32,87,sub,10.3,'R',mid)
 rule(32,754,580,754)
 t(32,771,'THREE MOTORS    /    58 MM PAPER    /    8 MM ROWS',8.9,'M',teal)
 t(580,771,f'{n:02}   /   03',9,'M',teal,'r')
def section(y,s,rows):
 rect(32,y,548,22,ink)
 t(40,y+15,s,10,'B',bg)
 for x,h in [(422,'BUY'),(500,'EACH'),(572,'TOTAL')]:t(x,y+15,h,9,'M',bg,'r')
 y+=22
 for name,qty,cost,url,note in rows:
  if url:link(40,y+11.6,name,url,10.1)
  else:t(40,y+11.6,name,10.1,'B')
  assert fm.stringWidth(note,'R',9.1)<360, note
  t(40,y+22.3,note,9.1,'R',mid)
  t(422,y+17.5,str(qty),10,'M',ink,'r')
  t(500,y+17.5,money(cost),10,'M',mid,'r');t(572,y+17.5,money(qty*cost),10,'M',ink,'r')
  y+=26.5
  rule(32,y,580,y)
 return y
def subtotal(y,s,val):
 rect(32,y,548,21,sea);t(40,y+14,s,10.3,'B',teal);t(572,y+14,money(val),10.5,'M',teal,'r')
 return y+21
def smalltitle(x,y,s): t(x,y,s,13,'T',teal)
head(1,'PURCHASE LIST','Three-motor paper transport','Click any underlined part for its listing. Quantities count packs where indicated. All prices are estimates in USD.')
for i,(s,price,txt) in enumerate([('Machine',core,'Includes filament and hardware'),('With receipt printing',core+total(extras[:2]),'Adds a printer and five rolls'),('With all options',core+total(extras),'Also includes buttons and dial')]):
 x=32+186*i
 rect(x,102,176,63,sea)
 t(x+9,118,s,10.2,'B',teal);t(x+9,141,money(price),18,'T');t(x+9,156,txt,8.7,'R',mid)
y=section(177,'01    Motors, reels and tension sensing',motion)
y=subtotal(y,'Motion subtotal',total(motion))
y=section(y+11,'02    Frame and printed parts',frame)
y=subtotal(y,'Frame subtotal',total(frame))
print(y)
para(32,y+19,548,'Assumes you have a Raspberry Pi with a 40-pin header, its own power supply, a USB host port, a desk lamp, tools and printing access. Excludes tax, shipping, paid printing and a finished enclosure. Reuse scrap for guides and guards.',10,13)
c.showPage()
head(2,'PURCHASE LIST','Reader, power and controls','Try your webcam first. If it captures the full strip and focuses on the marks, you can save $34.99.')
y=section(104,'03    Camera, eight indicator lights and electronics',electronics)
y=subtotal(y,'Electronics subtotal',total(electronics))
y=section(y+12,'04    Optional receipt printing',extras[:2])
y=subtotal(y,'Printing add-on',total(extras[:2]))
y=section(y+12,'05    Optional front panel',extras[2:])
y=subtotal(y,'Panel add-on',total(extras[2:]))
print(y)
para(32,y+18,548,'The existing Python controller handles the camera, LEDs and center drive. The reel motors, optical limits, buttons and dial require new control code. Start with the Letter-size strips on your Brother. Send the 384-dot image at actual size for receipt printing.',10,13.3)
c.showPage()
head(3,'FABRICATION NOTES','What to print and how it fits','Prototype design checked digitally. Test fit, spring tension and camera alignment on the bench.')
rect(32,101,548,132,sea)
for x in [100,512]:
 dot(x,165,48,teal);dot(x,165,44,'#BBDCD4');dot(x,165,25,teal);dot(x,165,8,ink);dot(x,165,3,bg)
 for i in range(6):dot(x+35*cos(i*pi/3),165+35*sin(i*pi/3),7,sea)
for x in [191,421]:
 dot(x,142,12,ink);dot(x,142,6.2,sea)
 for j in [-1,1]:dot(x+29*j,173,5,ink)
 rule(x,161,x,197,teal,1.3)
 for h in [161,197]:
  for side in [-1,1]:rule(x,h,x+side*3,h+(4 if h==161 else -4),teal,1.3)
# Schematic of the entire continuous path.
c.setStrokeColor(HexColor(brown));c.setLineWidth(2)
p=c.beginPath();p.moveTo(100,792-139)
p.curveTo(143,792-139,143,792-179,162,792-179)
p.curveTo(181,792-179,171,792-129,191,792-129)
p.curveTo(211,792-129,201,792-179,220,792-179)
p.lineTo(392,792-179)
p.curveTo(411,792-179,401,792-129,421,792-129)
p.curveTo(441,792-129,431,792-179,450,792-179)
p.curveTo(469,792-179,469,792-139,512,792-139)
c.drawPath(p)
dot(278,189,9.2,teal);dot(278,189,3,bg);dot(278,167,11,ink);dot(278,167,4,bg)
rect(314,129,34,16,ink);rect(321,145,20,7,teal);rect(309,182,44,3,mid)
rule(325,155,319,176,teal);rule(337,155,343,176,teal)
for x,y,a in [(100,226,'Left motor'),(512,226,'Right motor'),(191,118,'Tension roller'),(421,118,'Tension roller'),(278,213,'Center drive'),(331,120,'Camera')]:
 t(x,y,a,9.1,'B',ink,'c')
smalltitle(32,253,'Print list')
t(580,253,'STL   /   100% SCALE   /   MILLIMETERS',8.6,'M',mid,'r')
instructions=[
('2 × reel-male  +  2 × reel-female','One pair per reel. 118 mm flanges, 60 mm core and 60 mm clear width.'),
('1 × bearing-gauge','Check a 608 bearing first. Adjust the 22.2 mm seat in the source if needed.'),
('1 × capstan  +  2 × feed-post','Fit the #9 O-rings. Mount the posts with 68 mm between the inside faces.'),
('1 × center-spacer  +  2 × side-spacer','Separate the two upper pinch bearings. Both sit directly over O-rings.'),
('2 × dancer-roller  +  4 × dancer-post','Each tension roller sits between two posts with a 63 mm inside gap.')]
for i,(l,r) in enumerate(instructions):
 y=274+i*21
 rule(32,y-13,580,y-13);t(34,y,l,9.25,'M',teal);t(252,y,r,9.4)
 assert fm.stringWidth(r,'R',9.4)<330
rule(32,365,580,365)
def note(x,y,heading,desc):
 smalltitle(x,y,heading)
 return para(x,y+17,264,desc,10.1,13.15)
y=note(32,389,'Reel hubs','On each motor half, screw the Pololu hub to the outside through four holes on a 12.7 mm bolt circle. Install the screws from the inside. Check the set screw is reachable, then epoxy the two halves together. Tighten the hub against the motor shaft flat.')
y=note(32,y+13,'Center drive','Center and bond the capstan to one shaft. Seat one bearing in each feed post from the outside. Join the shaft to the middle motor with the coupler. On shaft two, slide on a short spacer, bearing, long spacer, bearing and short spacer. Lower it into the slots. Use light spring pressure if needed.')
y=note(32,y+13,'Reel control','One spring-loaded roller on each side absorbs slack. Put two bearings in each roller and use shafts three and four. Add smooth guides below the roller on both sides. Fit an opaque flag to each moving axle and align a sensor above and below its normal travel. Keep the flags clear of the paper.')
print('left end',y)
y=note(316,389,'Paper path','Mount both reels with at least 65 mm of clearance from each axis to the deck. Keep all four shafts parallel. Start with 0.8 m of blank paper at each end. Allow two wraps per reel plus the measured path to the reader. Trim only after threading. Start with the lens about 62 mm above the strip.')
y=note(316,y+13,'First motion test','The center roller sets the distance. Start near 32 full steps for each 8 mm row, then measure. The reels need about 8.5 steps at a bare 60 mm core. Vary their motion as the roll grows. Use both sensors on each side to correct slack and stop on persistent faults. Do not run all three in lockstep.')
y=note(316,y+13,'Power and safety','Use a common ground and 3.3 V driver logic. Set the current limit to 350 mA on each driver. Power the sensors at 5 V and pull each open-collector output up to 3.3 V only. Disconnect power before rewiring. Cover the roller pinch points. Use the printer’s own supply.')
print('right end',y)
rule(32,700,580,700)
t(32,715,'Fabricate the deck, risers, guides, spring anchors, sensor brackets, flags, camera mount and guards to suit the final layout.',9.3,'R',mid)
link(32,737,'Motor driver setup',pol(1182),9.3)
link(145,737,'Hub drawing','https://www.pololu.com/file/0J665/1998-5mm-m3-hub-dimensions.pdf',9.3)
link(235,737,'Sensor pinout',ad(3986),9.3)
link(334,737,'Camera specs','https://www.welectron.com/mediafiles/productimg/arducam/Amazon/B0292_8MP_IMX219_Autofocus_USB_Camera_Datasheet.pdf',9.3)
link(448,737,'Raspberry Pi GPIO','https://www.raspberrypi.com/documentation/computers/raspberry-pi.html',9.3)
c.showPage()
c.save()
