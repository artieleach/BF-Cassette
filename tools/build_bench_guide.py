from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import mm as u
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
import sys
sys.path.insert(0,"software")
import paper_tape as pt

for key, file in [('D','space-grotesk/SpaceGrotesk_700Bold'),('R','ibm-plex-sans/IBMPlexSans_400Regular'),('B','ibm-plex-sans/IBMPlexSans_700Bold'),('M','dm-mono/DMMono_400Regular')]:
 pm.registerFont(TTFont(key,'tools/fonts/'+file+'.ttf'))
c=Canvas('docs/bench/Brainfuck-Tape-Kit.pdf',pagesize=letter)
c.setTitle('Paper tape / Brainfuck reader and test strips')
c.setAuthor('Paper tape workshop')
W,H=letter
ink='#152426'; black='#000000'; mid='#425959'; faint='#A5B7B3'; teal='#006C65'; light='#E9F4F0'; pale='#F1F4F2'; copper='#AA421C'; white='#FFFFFF'; amber='#FFB443'
def text(x,y,s,size=10,font='R',color=ink,align='left'):
 c.setFillColor(HexColor(color)); c.setFont(font,size)
 fn={'left':c.drawString,'center':c.drawCentredString,'right':c.drawRightString}[align]
 fn(x*u,H-y*u,s)
def box(x,y,w,h,color,r=0):
 c.setFillColor(HexColor(color)); c.roundRect(x*u,H-(y+h)*u,w*u,h*u,r*u,stroke=0,fill=1)
def stroke(x,y,x1,y1,color=faint,size=.65,dash=None):
 c.setStrokeColor(HexColor(color)); c.setLineWidth(size)
 c.setDash(dash or [])
 c.line(x*u,H-y*u,x1*u,H-y1*u);c.setDash([])
def dot(x,y,r,color):
 c.setFillColor(HexColor(color)); c.circle(x*u,H-y*u,r*u,fill=1,stroke=0)
def body(x,y,w,s,size=10.4,dy=5,font="R",col=ink):
 lines=simpleSplit(s,font,size,w*u)
 for line in lines:
  text(x,y,line,size,font,col); y+=dy
 return y
def top(num,label,title):
 text(13,13,'PAPER TAPE    /    '+label,8.6,'M',teal)
 text(203,13,f'{num:02}    /    04',8.6,'M',teal,'right')
 stroke(13,16.2,203,16.2,teal,.9)
 text(12.5,27,title,24,'D')
def page_end():
 c.showPage()
def row(left,y,n,ch,scale=1,overlay=False):
 # 58 mm tape, 8 mm pitch
 for pos,m in zip(pt.POSITIONS,pt.marks(n,ch)):
  if m=='1':
   box(left+(pos-1.5)*scale,y-1.5*scale,3*scale,3*scale,black)
  elif overlay:
   box(left+(pos-1.5)*scale,y-1.5*scale,3*scale,3*scale,'#DBE8E4')
 for j,v in enumerate(pt.FONT[ch]):
  for k,b in enumerate(format(v,'05b')):
   if b=='1':
    box(left+(23-1.875+.75*k)*scale,y+(-2.625+.75*j)*scale,.755*scale,.755*scale,black)
def ruler(y):
 stroke(13,y,63,y,ink,1)
 for i in range(11):
  a=13+5*i; stroke(a,y- (2.5 if i%2==0 else 1.35),a,y,ink,.7)
 text(66,y,'50 mm',8.6,'M')
def cut(x,y,h):
 c.setDash([2,2]);c.setStrokeColor(HexColor(faint)); c.setLineWidth(.45); c.rect(x*u,H-(y+h)*u,58*u,h*u,fill=0,stroke=1);c.setDash([])
 for side in (0,58):
  for end in (0,h):
   xx=x+side; yy=y+end
   stroke(xx,yy,xx+(-1.7 if side==0 else 1.7),yy,mid,.6)
   stroke(xx,yy,xx,yy+(-1.7 if end==0 else 1.7),mid,.6)
def lamps(x,y,val,spacing=10):
 for k in range(8):
  lit=val&(128>>k); xx=x+spacing*k
  dot(xx,y,3,'#35484A')
  dot(xx,y,2.22,amber if lit else '#60716F')
  text(xx,y+7,str(128>>k),8,'M',white,'center')
def code(x,y,w,caption):
 assert pm.stringWidth(caption,'M',9)/u < w-4,caption
 box(x,y,w,9,pale,1)
 text(x+2.5,y+5.8,caption,9,'M')
def section(x,y,s):
 text(x,y,s,13.5,'D',teal)
def link(x,y,caption,url):
 text(x,y,caption,8.6,'B',teal)
 c.linkURL(url,(x*u,H-(y+1)*u,x*u+pm.stringWidth(caption,'B',8.6),H-(y-3)*u),relative=0,thickness=0)
top(1,'BENCH GUIDE','A paper-tape Brainfuck machine')
body(13,35,189,'The paper supplies one instruction at a time. The Pi stores the data cells. Each time a loop repeats, the paper runs backward until the reader finds the opening bracket.',11.3,5.1)
# Reader field, with an enlarged symbol and companion panel
box(13,47,91,42,light,2); box(109,47,94,42,ink,2)
text(18,54,'WHAT THE CAMERA READS',8.6,'M',teal)
box(17,58,83,13,white,.6)
row(17.6,64.5,1,'+',1.41,True)
for x,cap in [(28.18,'Align'),(37.35,'Phase'),(50,'Symbol'),(71.18,'Command'),(88.8,'Align')]:
 stroke(x,69,x,73,teal,.5)
 text(x,76.2,cap,7.7,'R',ink,'center')
text(18,84,'S is row 0. This + is row 1.',9.6,'B')
text(114,54,'WHAT THE LIGHTS SHOW',8.6,'M','#B2EBDD')
lamps(120.6,64,6)
text(114,83.7,'Cell 1 holds 6. The 4 and 2 lights are on.',9.8,'B',white)
# Guide sections
section(13,100,'01    Print and cut')
y=body(13,107,90,'Print page 2 on US Letter at actual size, single-sided. Check the 50 mm line with a ruler. Cut out strip A along the dashed line and keep both blank ends.',10.3,4.85)
section(13,134,'02    Try a virtual run')
code(13,138,91,'python3 paper_tape.py --demo transfer --trace')
y=body(13,154,90,'Run this in the folder containing the script. Only Python 3 is needed. The trace shows every row. During a search, the byte stays put.',10.3,4.85)
section(13,176,'03    Read strip A by hand')
code(13,180,91,'python3 paper_tape.py --camera 0')
y=body(13,196,90,'Use a USB webcam and desktop OpenCV. On Raspberry Pi OS, install python3-opencv. Aim straight down with the letters upright. Adjust the height until both outside marks on S fit the gold boxes.',10.3,4.85)
y=body(13,y+2,90,'Press Space once per accepted row. Slide the strip by one row in the direction shown. R resets the run and Q quits. Stop at E. The display should read 6.',10.3,4.85)
print('first col end',y)
section(111,100,'04    Connect eight lights')
y=body(111,107,92,'Optional on a Pi with GPIO Zero. Unplug first. Use eight yellow LEDs, each with its own 1 kΩ resistor. Wire each GPIO through its resistor to the long leg. Connect the short leg to ground.',10.3,4.85)
text(111,132,'Example using BCM numbers, left to right',9.4,'B')
code(111,135,92,'--leds '+' '.join(map(str,pt.BYTE_PINS)))
y=body(111,150,92,'Append this option to the camera command only if these pins are free and wired as shown. The lights update on a data move as well as on a write.',10.3,4.85)
section(111,176,'05    Add the drive later')
y=body(111,183,92,'Start with a stepper, a suitable motor driver and a rubber roller pressed against a free idler. Keep the paper loose on both sides. The roller sets the feed distance. The printer stays separate.',10.3,4.85)
y=body(111,y+2,92,'The drive on page 4 advances 8 mm per row. The reader checks three matching frames and two black marks out of five command positions. A four-row slip can escape the repeating phase check.',10.3,4.85)
print('second col end',y)
stroke(13,246,203,246)
text(13,252,'TAPE FORMAT',8.4,'M',teal)
text(43,252,'58 mm paper    /    8 mm row spacing    /    3 mm black squares    /    8-bit wrapping cells',8.5,'M')
text(13,260,'References',8.5,'B',mid)
link(34,260,'Brainfuck commands','https://www.brainfuck.org/brainfuck.html')
link(74,260,'GPIO Zero wiring','https://gpiozero.readthedocs.io/en/stable/api_output.html#led')
link(108,260,'Pi motor control','https://projects.raspberrypi.org/en/projects/physical-computing/5')
link(142,260,'Two-state Busy Beaver','https://wiki.bbchallenge.org/wiki/Introduction_to_the_Busy_Beaver_Function')
page_end()

X=(13,79,145)
top(2,'TEST STRIPS','First runs')
text(13,34,'Print at 100% on US Letter. Cut three separate strips. Keep the blank ends and feed S first.',10.6,'R')
for x,lettercode,label,name,result in zip(X,'ABC',['Transfer','Nested loops','Byte counter'],['transfer','nested','counter'],['Cell 1 ends at 6.','Both cells end at 0.','Counts up to 255, then 0.']):
 src=pt.DEMOS[name]; strip='S'+src+'E'
 cut(x,42,211)
 text(x+5,51,lettercode+'   /   '+label,12.4,'D',teal)
 text(x+5,57.5,src,10,'M')
 first=147.5-4*(len(strip)-1)
 for i,ch in enumerate(strip):row(x,first+i*8,i,ch)
 text(x+5,235.5,result,9.5,'B')
 r=pt.demo(src)
 text(x+5,242.2,f'{r.executed} commands',8.6,'M',mid)
 text(x+5,247.1,f'{r.moves:,} row moves',8.6,'M',mid)
ruler(264)
text(203,264,'Moves include S to the first command and the last command to E.',8.9,'R',mid,'right')
page_end()

top(3,'TWO-STATE BUSY BEAVER','The Busy Beaver strip')
text(13,34,'Cut both strips. Butt the bottom of part 1 against the top of part 2. Tape the back with no gap or overlap.',10.6)
x1,x2,x3=X
strip='S'+pt.DEMOS['bb2']+'E'
cut(x1,42,219)
cut(x2,42,219)
text(x1+5,51,'D   /   Part 1',12.4,'D',teal)
text(x1+5,58,'Begin at S.',9.5,'R')
for i,ch in enumerate(strip):
 if i<24: row(x1,261-(24-i)*8+4,i,ch)
 else: row(x2,42+(i-24)*8+4,i,ch)
text(x2+5,241,'D   /   Part 2',12.4,'D',teal)
text(x2+5,247,'Stop at E.',9.5,'R')
text(x1+29,266,'JOIN 1 TO 2',8.6,'M',teal,'center')
text(x2+29,40,'JOIN 1 TO 2',8.6,'M',teal,'center')
section(x3,48,'A six-step run')
y=body(x3,55,58,'This 45-command Brainfuck program simulates the two-state, two-symbol Busy Beaver on a blank tape.',10.2,4.8)
y=body(x3,y+3,58,'Each simulated square uses three bytes. The first holds its symbol, the second is a flag and the third stays zero.',10.2,4.8)
text(x3,111,'STATE',8.5,'M',mid)
text(x3+28,111,'READ 0',8.5,'M',mid,'center')
text(x3+49,111,'READ 1',8.5,'M',mid,'center')
for off,q,a,b in [(0,'A','1 R B','1 L B'),(9,'B','1 L A','1 R H')]:
 stroke(x3,114+off,203,114+off)
 text(x3+1,120.2+off,q,10.2,'B')
 text(x3+28,120.2+off,a,10.2,'M',ink,'center')
 text(x3+49,120.2+off,b,10.2,'M',ink,'center')
stroke(x3,132,203,132)
y=body(x3,138,58,'Read each entry as write, move, next state. Start in A. H means halt.',9.7,4.6)
section(x3,164,'What to check')
for i,(key,v) in enumerate([('TM transitions','6'),('BF commands','86'),('Row moves','210'),('Final byte','1')]):
 y=173+i*7.7
 text(x3,y,key,10,'R')
 text(202,y,v,10,'M',teal,'right')
y=body(x3,207,58,'The four 1s land at byte offsets −6, −3, 0 and +3. The pointer returns to 0. All flags clear.',10.2,4.8)
text(x3,233,'THERMAL EXPORT',8.4,'M',teal)
body(x3,239,58,'With Pillow installed, add these options to the Python command for a 384-dot PNG at 8 dots/mm.',9.3,4.35)
text(x3,258,'--demo bb2 --bitmap bb2.png',8.4,'M',ink)
page_end()

top(4,'OPTIONAL MOTOR DRIVE','Reversible paper feed')
text(13,34,'Bench layout for a guarded, low-speed prototype. Use the same camera and strips as in the hand-fed test.',10.5)
box(13,41,190,51,light,2)
text(18,48,'SIDE VIEW    /    CONCEPT ONLY',8,'M',teal)
# side view, paper and drive
box(80,71,61,3,'#ABC6BE',.7)
stroke(21,70,195,70,ink,1.45)
dot(63,61.7,8,mid); dot(63,61.7,5.7,'#C4D5CF'); dot(63,61.7,1.45,mid)
dot(63,78.3,8,teal);dot(63,78.3,5.7,white);dot(63,78.3,1.7,teal)
stroke(42,56.4,53,56.4,mid);stroke(53,56.4,56.6,60.0,mid)
text(41,57.5,'Free idler',9.4,'B',ink,'right')
stroke(47,80,55,80,mid)
text(45,81,'Drive roller',9.4,'B',ink,'right')
box(101,45,18,8,ink,1.2);box(105,52,10,3,mid,.6)
box(102.8,54.5,14.4,2,teal,.5)
stroke(106,56.5,104,69,teal,.75,[2,2]);stroke(114,56.5,116,69,teal,.75,[2,2])
stroke(106,69.5,114,69.5,copper,2.35)
text(123,50,'USB camera',9.3,'B')
text(123,55,'Diffuse white light',8.7,'R',mid)
text(110,81,'Flat reading surface',9.2,'B',ink,'center')
stroke(155,64.5,188,64.5,teal,1.1)
for sign in (-1,1):
 for x,d in ((155,1),(188,-1)):
  stroke(x,64.5,x+d*2.4,64.5+sign*1.6,teal,1.1)
text(171.5,60.8,'58 mm paper',9.2,'B',ink,'center')
text(171.5,79,'Loose ends',9.2,'B',ink,'center')
text(171.5,84,'No reels required',8.7,'R',mid,'center')
# drive and electrical
section(13,102,'Roller and camera')
y=body(13,109,90,'Try a 16 mm rubber drive roller directly on a 200-step motor in full-step mode. Set the nip about 20 mm from the read line. Add edge guides and a light spring on the idler. Guard the pinch point.',10.1,4.75)
y=body(13,y+2,90,'A row takes about 32 pulses. Multiply the pulses per revolution by 8 mm, then divide by the roller circumference. Measure under load and round to the nearest pulse.',10.1,4.75)
print('roller ends',y)
section(13,158,'Example driver connections')
text(13,165,'Pololu A4988 carrier #1182   /   BCM numbering',9.2,'B',mid)
step,direction,enable,_=pt.BENCH_DRIVE
for i,(key,val) in enumerate([('STEP / DIR',f'GPIO {step} / {direction}, each with 10 kΩ to GND'),('EN',f'GPIO {enable} with 10 kΩ to 3.3 V'),('VDD / GND','Pi 3.3 V / common ground'),('RST / SLP','Join RST to SLP on this carrier'),('MS1–MS3','Leave open for full steps'),('1A / 1B','First motor coil'),('2A / 2B','Second motor coil'),('VMOT / GND','Switched 12 V / common GND')]):
 y=170+i*7.2
 stroke(13,y,104,y,'#BFCFCA',.5)
 text(13,y+4.9,key,8.5,'M',teal)
 text(33.5,y+4.9,val,9,'R')
stroke(13,227.6,104,227.6)
section(111,102,'Power and current limits')
y=body(111,109,92,'Unplug before wiring. Split one 12 V supply. One rocker pole switches the motor and lamps. The other connects only to the PowerBlock switch input. Feed the 5 V converter before the rocker and plug its USB-C lead into the PowerBlock only.',10.1,4.75)
y=body(111,y+2,92,'Keep 12 V off GPIO. Fit a 100 µF, 25 V capacitor at the driver, + to VMOT and − to GND. Set the motor current limit before use. Never unplug a powered motor.',10.1,4.75)
assert y < 155
print('power ends',y)
section(111,158,'First powered run')
code(111,162,92,'--drive '+' '.join(map(str,pt.BENCH_DRIVE)))
y=body(111,177,92,'Append to the camera command for STEP, DIR, EN and pulses per row. Confirm that these pins are free. Align S on strip A. Press Space once. The first + should move up to the read line. If it goes the wrong way, quit, return to S and add --reverse.',10.1,4.75)
y=body(111,y+2,92,'Step through the first reversal before pressing G to run. P pauses and Q quits after the current move. If no valid next row appears within three seconds, the program stops. Check focus, grip and pitch before restarting at S.',10.1,4.75)
print('powered ends',y)
box(13,234,190,18,pale,1.4)
text(16,240,'PowerBlock',9.4,'B',teal)
y=body(43,240,156,'Install the PowerBlock driver. Reserve BCM 17 for status and BCM 18 for shutdown. Wire the status LED to the PowerBlock LED pins. It blinks slowly at boot and stays lit while running. Switch off to shut down the Pi. Wait for the fast blinking to stop and the LED to go dark before unplugging.',9.2,4.2)
assert y < 253
link(13,260,'A4988 wiring and limits','https://www.pololu.com/product/1182')
link(54,260,'A4988 data sheet','https://www.pololu.com/file/0J450/a4988_DMOS_microstepping_driver_with_translator.pdf')
link(85,260,'Pi GPIO reference','https://www.raspberrypi.com/documentation/computers/raspberry-pi.html')
link(116,260,'PowerBlock driver','https://github.com/petrockblog/PowerBlock')
text(203,260,'Simulated only. Verify on the bench.',8.4,'R',mid,'right')
page_end()
c.save()
