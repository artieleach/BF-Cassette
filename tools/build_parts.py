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
('Adafruit 1297 • motor bracket',3,8.95,ad(1297),'53–53.5 mm deep. Use the shim on the feed bracket only.'),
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
('Adafruit 4786 • 5 × 7 cm protoboards',1,2.95,ad(4786),'Cut one 54 × 19 mm carrier per board. Wire panel LEDs directly.'),
('Adafruit 266 • female jumper leads',1,3.95,ad(266),'40-pack. For logic signals. Cut one end to solder to the boards.'),
('Adafruit 290 • 22 AWG hookup wire',1,2.95,ad(290),'25 ft. Label both ends if using a single color.'),
('Pololu 1774 • 12 V, 3 A adapter',1,21.95,pol(1774),'For the three drivers and both Mini3 lights. Use the Pi’s own supply.'),
('LLS1-3A • inline power switch',1,4.99,'https://www.propscenerylights.com/shop/p/inline-rocker-switch','5.5 × 2.1 mm barrel connectors. Put the cutoff within reach.'),
('Pololu 2449 • DC jack to terminals',1,2.95,pol(2449),'Center-positive input. Check polarity before connecting.'),
('Mr Circuit • 100 µF, 25 V capacitors',3,.79,'https://www.mrcircuittechnology.com/collections/electrolytic-capacitors/products/electrolytic-capacitor-100uf-25v-6-3x11mm-105c','One at each driver. Fit close to VMOT and GND.')]
frame=[
('PureBond 2915 • poplar plywood',1,13.06,hd(204853869),'½ in × 2 ft × 2 ft. Cut a 490 × 220 mm base. Save offcuts.'),
('Bambu Lab • 1 kg black PLA',1,17.99,'https://www.bhphotovideo.com/c/product/1940032-REG/bambu_lab_a00_k00_1_75_1000_spl_us_pla_basic_black.html/overview','Includes one spool for both print sets. Allow 600 g with test prints.'),
('Gorilla 42001 • clear epoxy',1,5.98,hd(100670610),'Bond the reel halves and drive roller. Avoid bearings and tires.'),
('Everbilt 801552 • #6 × ½ in screws',1,7.27,hd(204275068),'100-pack. For the deck and supports. Pilot-drill the plywood.'),
('Small hardware allowance',1,8,None,'Clips, opaque flags, ties and guards. See p. 3 for the four guides.')]
extras=[
('NETUM NT-5890T • receipt printer',1,39.99,'https://www.netum.net/products/nt-5890t-thermal-printer','Select USB and US plug. Verify the adapter and USB cable.'),
('Watson • 2¼ in × 50 ft thermal paper',1,9.95,'https://www.target.com/p/-/A-1013654035','Five rolls. Check roll diameter against the printer before loading.'),
('Adafruit 1503 • momentary button',4,.95,ad(1503),'16 mm panel holes. Run, pause, single-step and reset.'),
('SparkFun • rotary encoder',1,4.95,sf('rotary-encoder-illuminated-rgb'),'Use quadrature contacts for speed. LED illumination is optional.'),
('SparkFun • clear 6 mm knob',1,1.10,sf('clear-plastic-knob'),'Fits the illuminated encoder shaft.')]
def total(items):
 return round(sum(r[1]*r[2] for r in items),2)
optics=[
('First Surface Mirror • custom glass',1,52.21,'https://www.firstsurfacemirror.com/glass-first-surface-mirror/','Calculator in mm. Height 17, width 100, thickness 1.9, quantity 1.'),
('Pololu 2696 • M3 × 12 mm screws',1,2.38,pol(2696),'25-pack. One through each printed arm into the tray.'),
('Pololu 1069 • M3 hex nuts',1,2.97,pol(1069),'25-pack. Insert one nut in each pocket before mounting the tray.'),
('Everbilt 803518 • M3 flat washers',1,2.25,hd(204284512),'5-pack. Put one washer under each pivot screw head.'),
('Wired4Signs Mini3 • LED-301MT-W',2,.98,'https://www.wired4signsusa.com/products/mini3-led-sign-module-mini-series','Choose Ice White. Two 12 V modules, 0.24 W each. Price per module.'),
('OPTIX 11G0810A • clear acrylic',1,4.98,'https://www.lowes.com/pd/OPTIX-0-08-in-T-x-8-in-W-x-10-in-L-Clear-Acrylic-Sheet/3143395','8 × 10 in, 0.080 in thick. Cut both the cursor bridge and slit cover.'),
('Sharpie 30002 • red fine-tip marker',1,2.39,'https://www.staples.com/sharpie-permanent-marker-fine-tip-red-30002/product_498246','Draw two thin lines 7 mm apart on the underside of the bridge.')]
case=[
('Zoro Select 2XMG5 • white acetal rod',1,5.65,'https://www.zoro.com/zoro-select-white-acetal-homopolymer-rod-stock-1-ft-l-12-dia-2xmg5/i/G2986374/','½ in × 12 in. Cut four 68 mm lengths. Smooth and deburr the ends.'),
('ProWood 708269 • birch plywood',1,14.04,'https://www.lowes.com/pd/ProWood-1-4-in-x-2-ft-x-4-ft-Birch-Plywood/5017541755','¼ in × 2 ft × 4 ft. The shell layout assumes a 5.6 mm actual thickness.'),
('Madison Mill 444506 • poplar cleats',2,2.44,'https://www.lowes.com/pd/Madison-Mill-Square-Wood-Poplar-Dowel-Actual-36-in-L-x-0-5-in-dia/3041503','½ in square × 36 in each. Cut short blocks for panel joints and arms.'),
('eStreetPlastics #2064 • smoke gray',1,8.09,'https://estreetplastics.com/product/1-8-x-11-75-x-19-gray-smoked-plexiglass-acrylic-sheet-cast-2064/','Transparent ⅛ in × 11¾ × 19 in. Cut a 390 × 150 mm reel window.')]
base=total(motion+electronics+frame); additions=total(optics+case)
core=round(base+additions,2)

print('REVISED',total(optics),total(case),base,additions,core)

print('USD',[(total(rows),len(rows)) for rows in [motion,electronics,frame,extras,extras[:2],extras[2:]]],core,core+total(extras[:2]),core+total(extras))
def money(n):return '$'+format(n,'.2f')
out=Path('docs')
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
 t(32,31,'PAPER TAPE    /    '+label,9,'M',teal); t(580,31,'REV B    /    US PRICES    /    31 DEC 2026',9,'M',teal,'r')
 rule(32,39,580,39,teal,1)
 assert fm.stringWidth(sub,'R',10.3)<=548
 t(31,69,title,25,'T');t(32,87,sub,10.3,'R',mid)
 rule(32,754,580,754)
 t(32,771,'THREE MOTORS    /    58 MM PAPER    /    8 MM ROWS',8.9,'M',teal)
 t(580,771,f'{n:02}   /   04',9,'M',teal,'r')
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
head(1,'PURCHASE LIST','Cassette computer parts list','Click any underlined part for its listing. Quantities count packs where indicated. All prices are estimates in USD.')
for i,(s,price,txt) in enumerate([('Enclosed machine',core,'Includes the optics and shell'),('With receipt printing',core+total(extras[:2]),'Adds a printer and five rolls'),('All options',core+total(extras),'Also adds buttons and a dial')]):
 x=32+186*i
 rect(x,102,176,63,sea)
 t(x+9,118,s,10.2,'B',teal);t(x+9,141,money(price),18,'T');t(x+9,156,txt,8.7,'R',mid)
y=section(177,'01    Motors, reels and tension sensing',motion)
y=subtotal(y,'Motion subtotal',total(motion))
y=section(y+11,'02    Frame and printed parts',frame)
y=subtotal(y,'Frame subtotal',total(frame))
print(y)
para(32,y+19,548,'Includes the $101.80 in additions on page 3. Assumes your Pi has a 40-pin header, USB host and its own supply. Prices exclude tax, delivery, tools, outsourced labor, paint and decorative labels. The printer stays outside the case.',10,13)
c.showPage()
head(2,'PURCHASE LIST','Reader, power and controls','Try your webcam first. If it captures the full strip and focuses on the marks, you can save $34.99.')
y=section(104,'03    Camera, eight indicator lights and electronics',electronics)
y=subtotal(y,'Electronics subtotal',total(electronics))
y=section(y+12,'04    Optional receipt printing',extras[:2])
y=subtotal(y,'Printing add-on',total(extras[:2]))
y=section(y+12,'05    Optional front panel',extras[2:])
y=subtotal(y,'Panel add-on',total(extras[2:]))
print(y)
para(32,y+18,548,'The existing controller runs the camera, eight LEDs and center motor. It still needs revised mark positions, reel control, tension sensing and any panel functions. Use a revised 384-dot raster at 100% for the receipt printer. See page 4.',10,13.3)
c.showPage()
head(3,'NEW PURCHASES','Cassette enclosure and optics','Already bought the original parts? These are the additional purchases. Each price is for the unit or pack listed.')
y=subtotal(103,'Original machine, including base, PLA and electronics',base)
y=section(y+12,'06    Mirror, pivots and reader lighting',optics)
y=subtotal(y,'Reader additions',total(optics))
y=section(y+12,'07    Guides, panels and window',case)
y=subtotal(y,'Transport and shell additions',total(case))
y=subtotal(y+9,'Total added in revision B',additions)
y=subtotal(y,'Enclosed machine before options',core)
smalltitle(32,y+24,'Included in the filament budget')
y=para(32,y+42,545,'Print one mirror tray and two arms for the adjustable mount, eight guide posts and one motor shim. These 12 new pieces use the PLA on page 1. The older $8 hardware allowance covers miscellaneous fixings. The rod supplies all four guides.',10.15,13.3)
smalltitle(32,y+14,'Before ordering custom glass')
y=para(32,y+32,547,'The mirror price is a calculator quote for the exact size. Confirm it at checkout. Try a 100 × 17 × 1.9 mm blank in the tray first. Check the fit of the pivot hardware, then check the view with a small mirror before bonding the glass.',10.15,13.3)
print('page 3 end',y)
assert y<754
c.showPage()
head(4,'FABRICATION NOTES' ,'Print and assembly notes','Prototype design checked digitally. Test fit, spring tension and camera alignment on the bench.')
t(32,116,'ORIGINAL PRINTS    /    17 PIECES INCLUDING THE GAUGE',9.7,'M',teal)
t(580,116,'100% SCALE    /    mm',9.1,'M',mid,'r')
instructions=[
('2 × reel-male  +  2 × reel-female','One pair per reel. 118 mm flanges, 60 mm core and 60 mm clear width.'),
('1 × bearing-gauge','Check a 608 bearing first. Adjust the 22.2 mm seat in the source if needed.'),
('1 × capstan  +  2 × feed-post','Fit the #9 O-rings. Mount the posts with 68 mm between the inside faces.'),
('1 × center-spacer  +  2 × side-spacer','Separate the two upper pinch bearings. Both sit directly over O-rings.'),
('2 × dancer-roller  +  4 × dancer-post','Each tension roller sits between two posts with a 63 mm inside gap.')]
for i,(l,r) in enumerate(instructions):
 y=138+i*21
 rule(32,y-13,580,y-13);t(34,y,l,9.25,'M',teal);t(252,y,r,9.4)
 assert fm.stringWidth(r,'R',9.4)<330
rule(32,230,580,230)
t(32,250,'REVISION B PRINTS    /    12 MORE PIECES',9.7,'M',teal)
for i,(l,r) in enumerate([
('8 × guide-post','Face the sockets inward with a 60 mm gap. Fit one rod per pair.'),
('1 × shim-1.50, 1.75 or 2.00','Measure first. Pick one height to align the motor and drive roller.'),
('1 × tray  +  2 × arm','Two M3 pivots adjust the mirror. See the placement notes below.')]):
 y=272+i*21
 rule(32,y-13,580,y-13);t(34,y,l,9.25,'M',teal);t(252,y,r,9.4)
rule(32,322,580,322)
rect(32,331,548,32,sea)
t(40,351,'490 × 300 mm face   /   180 mm body   /   220 mm at the base   /   1 m blank at each end',10.45,'B',teal)
def note(x,y,heading,desc):
 smalltitle(x,y,heading)
 return para(x,y+17,264,desc,10.1,13.15)
y=note(32,388,'Reel hubs','Fit each 5 mm hub outside the motor half with four M3 × 8 mm screws from inside. Confirm set screw access before joining the halves. Bond the barrel joint and seat the set screw on the shaft flat.')
y=note(32,y+10,'Paper drive','Use one shaft for the O-ring roller and two bearings in the posts. Stack the second shaft with a short spacer, bearing, long spacer, bearing and short spacer. Fit the 5 to 8 mm coupler. Shim the motor to 32 mm above the deck. Start near 32 full steps per 8 mm and measure.')
y=note(32,y+10,'Tension and tracking','Fit two bearings per tension roller on shafts three and four. Use four light springs and two sensors per roller. Make flags and sensor mounts to fit. Let the reels trade roles on reversal. Stop on a sustained limit or failed read.')
print('left',y);assert y<712
y=note(316,388,'Threading','Keep the printing inward on both reels and face up under the camera. Leave 1 m blank at both ends for two wraps and full roller travel. On each side go under a guide, over the sprung roller, then under the next guide.')
y=note(316,y+10,'Reader alignment','Start with the lens 62 mm above the paper. Set symbols 10 mm from the front edge and all nine marks at 18 to 50 mm in 4 mm steps. The new outer span is 32 mm. Recalibrate the old reader before running the feed.')
y=note(316,y+10,'Power and guards','Use common ground, 3.3 V logic and 350 mA motor limits. Power sensors at 5 V with 3.3 V pull-ups. Connect the two 12 V lights in parallel after the cutoff. Unplug before rewiring. Guard the pinch points. Give the printer its own supply.')
print('right',y);assert y<647
rect(32,646,548,45,sea)
t(40,660,'Mirror adjustment',10.1,'B',teal)
para(40,673,529,'Space the arm faces 119 mm apart. Set the pivots 52.7 mm behind the front surface and 72.7 mm above the bottom. Face the coating toward the paper. Center the 7 mm cursor gap over the command and lock both pivots.',9.45,11.8)

rule(32,700,580,700)
t(32,715,'Cut the shell only after a dry fit. Make the camera support, spring anchors, guards and reader bed from offcuts.',9.3,'R',mid)
link(32,737,'Motor driver setup',pol(1182),9.3)
link(145,737,'Hub drawing','https://www.pololu.com/file/0J665/1998-5mm-m3-hub-dimensions.pdf',9.3)
link(235,737,'Sensor pinout',ad(3986),9.3)
link(334,737,'Camera specs','https://www.welectron.com/mediafiles/productimg/arducam/Amazon/B0292_8MP_IMX219_Autofocus_USB_Camera_Datasheet.pdf',9.3)
link(448,737,'Bracket drawing','https://cdn-shop.adafruit.com/datasheets/1297dim.jpg',9.3)
c.showPage()
c.save()

# Editable import file for LibreOffice Calc, Excel or a shopping checklist.
import csv
with (out / 'Parts.csv').open('w',encoding='utf-8-sig',newline='') as f:
 writer=csv.writer(f)
 writer.writerow(['Group','Budget','Part','Buy','USD each','USD extended','Notes','Listing'])
 for group,budget,rows in [('01 Motion','Original',motion),('02 Structure','Original',frame),('03 Electronics','Original',electronics),('04 Printing','Optional',extras[:2]),('05 Controls','Optional',extras[2:]),('06 Optics','Added',optics),('07 Enclosure and guides','Added',case)]:
  for name,q,price,uri,note in rows:
   writer.writerow([group,budget,name,q,f'{price:.2f}',f'{q*price:.2f}',note,uri or ''])
