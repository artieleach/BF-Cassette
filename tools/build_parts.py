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
('Adafruit 2700 • yellow 5 mm LEDs',1,4.95,ad(2700),'25-pack. Eight for the byte (128 to 1), one for rear PowerBlock LED +/−.'),
('Adafruit 4294 • 1 kΩ resistors',1,.75,ad(4294),'25-pack. Use nine, one in series with each LED including the status LED.'),
('Adafruit 2784 • 10 kΩ resistors',1,.75,ad(2784),'25-pack. Use for driver inputs and four sensor pull-ups.'),
('Adafruit 4786 • 5 × 7 cm protoboards',1,2.95,ad(4786),'Cut one 54 × 19 mm carrier per board. Wire panel LEDs directly.'),
('Adafruit 266 • female jumper leads',1,3.95,ad(266),'40-pack. For logic signals. Cut one end to solder to the boards.'),
('Adafruit 290 • 22 AWG hookup wire',1,2.95,ad(290),'25 ft. Label both ends if using a single color.'),
('Mr Circuit • 100 µF, 25 V capacitors',3,.79,'https://www.mrcircuittechnology.com/collections/electrolytic-capacitors/products/electrolytic-capacitor-100uf-25v-6-3x11mm-105c','One at each driver. Fit close to VMOT and GND.')]
power=[
('Adafruit 352 • 12 V, 5 A desktop adapter',1,24.95,ad(352),'60 W. Includes US cord. Center-positive 5.5 × 2.1 mm plug.'),
('Tensility 54-00526 • panel jack',1,7.64,'https://www.digikey.com/en/products/detail/tensility-international-corp/54-00526/27685459','5.5 × 2.1 mm, M14 thread. Split +12 V here, before the rocker.'),
('Konnected • 12 V to 5 V USB-C converter',1,16.95,'https://konnected.io/products/12v-to-5v-usb-power-converter?variant=31177730064457','3 A max. Connect the right-angle USB-C lead to the PowerBlock only.'),
('petrockblock • USB-C PowerBlock',1,18.40,'https://www.petrockblock.com/product/powerblock/','Mount on Pi 4B header pins 1–12. Install powerblockservice. See page 4.'),
('Würth 471017268143 • maintained DPST rocker',1,3.80,'https://www.digikey.com/en/products/detail/w%C3%BCrth-elektronik/471017268143/26249505','Unlit I/O, 10 A at 28 V DC resistive. Keyed 20.2 mm hole, 2.5 mm panel.'),
('Power wiring allowance',1,6,None,'18 AWG stranded wire, splices, heat shrink, ties and four 4.8 × 0.8 mm sockets.')]
frame=[
('PureBond 2915 • poplar plywood',1,13.06,hd(204853869),'½ in × 2 ft × 2 ft. Cut a 490 × 220 mm base. Save offcuts.'),
('Bambu Lab • 1 kg black PLA',1,17.99,'https://www.bhphotovideo.com/c/product/1940032-REG/bambu_lab_a00_k00_1_75_1000_spl_us_pla_basic_black.html/overview','Includes one spool for both print sets. Allow 600 g with test prints.'),
('Gorilla 42001 • clear epoxy',1,5.98,hd(100670610),'Bond the reel halves and drive roller. Avoid bearings and tires.'),
('Everbilt 801552 • #6 × ½ in screws',1,7.27,hd(204275068),'100-pack. For the deck and supports. Pilot-drill the plywood.'),
('Small hardware allowance',1,8,None,'Clips, opaque flags, ties and guards. See p. 3 for the four guides.')]
extras=[
('NETUM NT-5890T • receipt printer',1,39.99,'https://www.netum.net/products/nt-5890t-thermal-printer','Select USB and US plug. Use the printer’s own external power adapter.'),
('Watson • 2¼ in × 50 ft thermal paper',1,9.95,'https://www.target.com/p/-/A-1013654035','Five rolls. Check roll diameter against the printer before loading.'),
('Adafruit 1503 • momentary button',4,.95,ad(1503),'16 mm panel holes. Run, pause, single-step and reset.'),
('SparkFun • rotary encoder',1,4.95,sf('rotary-encoder-illuminated-rgb'),'Use quadrature contacts for speed. LED illumination is optional.'),
('SparkFun • clear 6 mm knob',1,1.10,sf('clear-plastic-knob'),'Fits the illuminated encoder shaft.'),
('Adafruit 5545 • PCF8574 I2C breakout',1,4.95,ad(5545),'Use 3.3 V and I2C for the four buttons and the encoder contacts.')]
def total(items):
 return round(sum(r[1]*r[2] for r in items),2)
optics=[
('First Surface Mirror • custom glass',1,52.21,'https://www.firstsurfacemirror.com/glass-first-surface-mirror/','Calculator in mm. Height 17, width 100, thickness 1.9, quantity 1.'),
('Pololu 2696 • M3 × 12 mm screws',1,2.38,pol(2696),'25-pack. One through each printed arm into the tray.'),
('Pololu 1069 • M3 hex nuts',1,2.97,pol(1069),'25-pack. Insert one nut in each pocket before mounting the tray.'),
('Everbilt 803518 • M3 flat washers',1,2.25,hd(204284512),'5-pack. Put one washer under each pivot screw head.'),
('Wired4Signs Mini3 • LED-301MT-W',2,.98,'https://www.wired4signsusa.com/products/mini3-led-sign-module-mini-series','Choose Ice White. Two 12 V modules, 0.24 W each. Price per module.'),
('OPTIX 11G0810A • clear acrylic',1,4.98,'https://www.lowes.com/pd/OPTIX-0-08-in-T-x-8-in-W-x-10-in-L-Clear-Acrylic-Sheet/3143395','8 × 10 × 0.080 in. Cut the cursor bridge, slit cover and rear power plate.'),
('Sharpie 30002 • red fine-tip marker',1,2.39,'https://www.staples.com/sharpie-permanent-marker-fine-tip-red-30002/product_498246','Draw two thin lines 7 mm apart on the underside of the bridge.')]
case=[
('Zoro Select 2XMG5 • white acetal rod',1,5.65,'https://www.zoro.com/zoro-select-white-acetal-homopolymer-rod-stock-1-ft-l-12-dia-2xmg5/i/G2986374/','½ in × 12 in. Cut four 68 mm lengths. Smooth and deburr the ends.'),
('Columbia PureBond 1727 • walnut plywood',1,32.60,hd(203552966),'¼ in × 2 ft × 4 ft. Actual 0.203 in (5.16 mm). Face the walnut veneer outward.'),
('Madison Mill 444506 • poplar cleats',2,2.44,'https://www.lowes.com/pd/Madison-Mill-Square-Wood-Poplar-Dowel-Actual-36-in-L-x-0-5-in-dia/3041503','½ in square × 36 in each. Cut short blocks for panel joints and arms.'),
('eStreetPlastics #2064 • smoke gray',1,8.09,'https://estreetplastics.com/product/1-8-x-11-75-x-19-gray-smoked-plexiglass-acrylic-sheet-cast-2064/','Transparent ⅛ in × 11¾ × 19 in. Cut a 390 × 150 mm reel window.')]
finish=[
('Edgemate 5032271 • walnut edge banding',1,11.49,hd(314095456),'13/16 in × 25 ft. Iron onto exposed plywood edges. Cool and trim flush.'),
('Varathane 9161H • clear satin polyurethane',1,10.98,hd(100276302),'8 oz, oil-based. Apply at least three coats to walnut. Cure before adding decals.'),
('Americana Decor ADSA01-98 • satin black enamel',1,5.87,hd(300953658),'8 oz. Paint the exposed 13 mm edges of the poplar deck.'),
('Bolt Depot 8673 • brass wood screws',4,.18,'https://boltdepot.com/Product-Details?product=8673','#6 × ½ in Phillips round head. Drill pilot holes for the four front screws.'),
('Vallejo 70.766 • Cream White acrylic',1,3.19,'https://www.hobbylinc.com/vallejo-18ml-bottle-cream-white-model-color-new-color-hobby-and-model-acrylic-paint-70766','18 ml. Paint only the front reel faces. Keep bores and the tape path clear.'),
('Printed vinyl decal allowance • DIY Printz',1,31,'https://diyprintz.com/products/custom-size-white-vinyl','Print the 490 × 287 mm art at 100% on 20 × 12 in opaque white matte vinyl.')]
base=total(motion+electronics+frame); additions=total(optics+case)
core=round(base+total(power)+additions+total(finish),2)

print('REVISED',total(optics),total(case),base,additions,core)

print('USD',[(total(rows),len(rows)) for rows in [motion,electronics,frame,power,extras,extras[:2],extras[2:]]],core,core+total(extras[:2]),core+total(extras))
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
def section(y,s,rows,row_height=26.5):
 rect(32,y,548,22,ink)
 t(40,y+15,s,10,'B',bg)
 for x,h in [(422,'BUY'),(500,'EACH'),(572,'TOTAL')]:t(x,y+15,h,9,'M',bg,'r')
 y+=22
 for name,qty,cost,url,note in rows:
  dy=(row_height-26.5)/2
  if url:link(40,y+11.6+dy,name,url,10.1)
  else:t(40,y+11.6+dy,name,10.1,'B')
  assert fm.stringWidth(note,'R',9.1)<360, note
  t(40,y+22.3+dy,note,9.1,'R',mid)
  t(422,y+17.5+dy,str(qty),10,'M',ink,'r')
  t(500,y+17.5+dy,money(cost),10,'M',mid,'r');t(572,y+17.5+dy,money(qty*cost),10,'M',ink,'r')
  y+=row_height
  rule(32,y,580,y)
 return y
def subtotal(y,s,val,x=32,w=548):
 rect(x,y,w,21,sea);t(x+8,y+14,s,10.3,'B',teal);t(x+w-8,y+14,money(val),10.5,'M',teal,'r')
 return y+21
def smalltitle(x,y,s): t(x,y,s,13,'T',teal)
head(1,'PURCHASE LIST','Cassette computer parts list','Click any underlined part for its listing. Quantities count packs where indicated. All prices are estimates in USD.')
for i,(s,price,txt) in enumerate([('Enclosed machine',core,'Includes optics and walnut finish'),('With receipt printing',core+total(extras[:2]),'Adds a printer and five rolls'),('All options',core+total(extras),'Also adds buttons and a dial')]):
 x=32+186*i
 rect(x,102,176,63,sea)
 t(x+9,118,s,10.2,'B',teal);t(x+9,141,money(price),18,'T');t(x+9,156,txt,8.7,'R',mid)
y=section(177,'01    Motors, reels and tension sensing',motion,25.5)
y=subtotal(y,'Motion subtotal',total(motion))
y=section(y+11,'02    Frame and printed parts',frame,25.5)
y=subtotal(y,'Frame subtotal',total(frame))
print(y)
y=para(32,y+16,548,'Assumes you own a Raspberry Pi 4B. All builds include the 12 V supply, converter, PowerBlock, rear rocker, status LED and the finish on page 3. Prices exclude tax, delivery, tools and assembly labor.',9.8,12.5)
y=para(32,y+4,548,'The controller runs the camera, eight byte LEDs and center motor. It still needs revised mark positions, reel control, tension sensing and panel functions. Use a revised 384-dot raster at 100% for the printer.',9.8,12.5)
assert y<754
c.showPage()
head(2,'PURCHASE LIST','Reader, power and controls','The rear rocker cuts motor and lamp power immediately and asks the Pi to shut down. See page 4 before wiring.')
y=section(100,'03A    Camera, byte display, status LED and electronics',electronics,25)
y=subtotal(y,'Electronics subtotal',total(electronics))
y=section(y+8,'03B    Single-cable power supply and shutdown control',power,25)
y=subtotal(y,'Power subtotal',total(power))
y=section(y+8,'04    Optional receipt printing     /     05    Optional front panel',extras,25)
subtotal(y,'Printing add-on',total(extras[:2]),32,272)
y=subtotal(y,'Panel add-on',total(extras[2:]),308,272)
assert y<754
c.showPage()
head(3,'NEW PURCHASES','Optics, enclosure and walnut finish','Upgrading the 5 A build? Replace the rocker, add the PowerBlock and use a spare LED and resistor from 03A.')
y=section(100,'06    Mirror, pivots and reader lighting',optics,25)
y=section(y+8,'07    Guides, panels and window',case,25)
y=subtotal(y,'Optics, guides and enclosure subtotal',additions)
y=section(y+8,'08    Walnut finish and front graphics',finish,25)
y=subtotal(y,'Finish subtotal',total(finish))
subtotal(y,'Enclosed machine before options',core,32,260)
y=subtotal(y,'As shown with controls, no printer',core+total(extras[2:]),296,284)
smalltitle(32,y+20,'Fit and finish')
y=para(32,y+35,548,'Test a 100 × 17 × 1.9 mm mirror blank before bonding the glass. Shim the 2.03 mm rear plate by 0.47 mm at the rocker. Without controls, fill the five holes and remove their markings in the artwork before printing. Hand-cut the two decals. Allow $25 for the sheet and $6 for matte lamination. Confirm both mirror and print quotes.',9.8,12.5)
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
rect(32,329,548,23,sea)
t(40,344,'490 × 300 mm face   /   180 mm body   /   220 mm at the base   /   1 m blank at each end',10.45,'B',teal)
def note(x,y,heading,desc):
 smalltitle(x,y,heading)
 return para(x,y+15,264,desc,9.8,12.2)
y=note(32,372,'Reel hubs','Fasten each 5 mm hub with four M3 × 8 screws from inside the reel. Check set screw access before bonding the barrel. Seat the set screw on the shaft flat.')
y=note(32,y+8,'Paper drive','Fit the O-ring roller shaft in two post bearings. Stack shaft two with a short spacer, bearing, long spacer, bearing and short spacer. Fit the 5 to 8 mm coupler. Shim the drive axis to 32 mm above the deck. Test 32 full steps per 8 mm.')
y=note(32,y+8,'Tension and tracking','Fit two bearings, two light springs and two sensors per roller. Fit flags and mounts. Swap reel roles on reversal. Stop on sustained limits or bad reads. Guard pinch points.')
left=y
y=note(316,372,'Threading','Wind print inward and face up under the camera. Leave 1 m blank at each end. On both sides go under a guide, over the sprung roller and under the next guide.')
y=note(316,y+8,'Reader alignment','Set the lens 62 mm above the paper. Place symbols 10 mm from the front edge and nine marks from 18 to 50 mm in 4 mm steps. Recalibrate before running the feed.')
y=note(316,y+8,'Feed and logic','Use common ground, 3.3 V logic and 350 mA motor limits. Feed STEP, DIR and EN use BCM 24, 23 and 22. Use BCM 17 for S2 status out and BCM 18 for S1 shutdown in. Power sensors from switched 5 V OUT with 3.3 V pull-ups.')
start=max(left,y)+8
left=note(32,start,'One rocker, two circuits','Split +12 V at the jack. Wire pole A to all three VMOT inputs and both lamps in parallel. Wire isolated pole B only across PowerBlock SWITCH as a dry contact. Keep 12 V off pole B. Feed the converter directly from the jack. Connect its 5 V USB-C lead only to the PowerBlock. The 2 × 6 header powers the Pi. Check voltage under load.')
y=note(316,start,'Shutdown and rear LED','Install and test powerblockservice. Fit the yellow LED between the rocker and jack, in series with 1 kΩ across PowerBlock LED + and − only. It pulses slowly at boot, glows steadily while running and pulses rapidly at OFF until the Pi shuts down and loses power. Wait for the LED to go dark. Unplug to disconnect standby power.')
print('notes end',left,y)
assert max(left,y)<665
rect(32,666,548,45,sea)
t(40,680,'Mirror adjustment',10.1,'B',teal)
para(40,693,529,'Space the arm faces 119 mm apart. Set the pivots 52.7 mm behind the front surface and 72.7 mm above the bottom. Face the coating toward the paper. Center the 7 mm cursor gap over the command and lock both pivots.',9.45,11.8)
t(32,724,'Dry fit before cutting the shell. Make the camera support, spring anchors, guards and reader bed from offcuts.',9.3,'R',mid)
link(32,742,'Motor driver setup',pol(1182),9.3)
link(137,742,'Hub drawing','https://www.pololu.com/file/0J665/1998-5mm-m3-hub-dimensions.pdf',9.3)
link(216,742,'Sensor pinout',ad(3986),9.3)
link(300,742,'Camera specs','https://www.welectron.com/mediafiles/productimg/arducam/Amazon/B0292_8MP_IMX219_Autofocus_USB_Camera_Datasheet.pdf',9.3)
link(385,742,'Bracket drawing','https://cdn-shop.adafruit.com/datasheets/1297dim.jpg',9.3)
link(482,742,'PowerBlock setup','https://www.petrockblock.com/powerblock-getting-started/',9.3)
c.showPage()
c.save()

# Editable import file for LibreOffice Calc, Excel or a shopping checklist.
import csv
with (out / 'Parts.csv').open('w',encoding='utf-8-sig',newline='') as f:
 writer=csv.writer(f)
 writer.writerow(['Group','Budget','Part','Buy','USD each','USD extended','Notes','Listing'])
 for group,budget,rows in [('01 Motion','Original',motion),('02 Structure','Original',frame),('03A Electronics','Original',electronics),('03B Power','Power',power),('04 Printing','Optional',extras[:2]),('05 Controls','Optional',extras[2:]),('06 Optics','Added',optics),('07 Enclosure and guides','Added',case),('08 Finish','Finish',finish)]:
  for name,q,price,uri,note in rows:
   writer.writerow([group,budget,name,q,f'{price:.2f}',f'{q*price:.2f}',note,uri or ''])
