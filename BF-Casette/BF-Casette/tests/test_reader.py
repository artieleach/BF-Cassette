import sys
sys.path.insert(0, "software")
import paper_tape as p
from PIL import Image
import numpy as np, fitz, cv2, os
from gpiozero import Device, LED
from gpiozero.pins.mock import MockFactory
from pathlib import Path
import tempfile
Device.pin_factory=MockFactory()
pins=[5,6,13,19,26,16,20,21]
lamps=[LED(j) for j in pins]
f=fitz.open('docs/bench/Brainfuck-Tape-Kit.pdf')
pages=[]
for page in f:
 out=page.get_pixmap(matrix=fitz.Matrix(8*25.4/72,8*25.4/72),colorspace=fitz.csGRAY)
 pages.append(np.array(Image.frombytes('L',(out.width,out.height),out.samples)))
def camera_frame(im,x,y,width=640,dx=0,dy=0,angle=0):
 # units in mm, 8 samples per mm. Camera view covers 43/.6 mm.
 scale=width*.6/(43*8)
 r=cv2.getRotationMatrix2D((8*x,8*y),angle,scale)
 r[0,2]+=width/2-8*x+dx
 r[1,2]+=round(width*3/4)/2-8*y+dy
 frame=cv2.warpAffine(im,r,(width,round(width*3/4)),borderValue=230)
 return frame
expected=[(18,26,1,{1:6}),(13,31,0,{}),(512,1021,0,{}),(86,210,0,{-6:1,-3:1,0:1,3:1})]
for k,(n,src) in enumerate(p.DEMOS.items()):
 strip="S"+src+"E"
 if k<3:
  im=pages[1][:,8*(13+66*k):8*(71+66*k)]
  start=147.5-4*(len(strip)-1)
 else:
  im=np.vstack((pages[2][8*42:8*261,8*13:8*71],pages[2][8*42:8*261,8*79:8*137]))
  start=31
 with tempfile.TemporaryDirectory() as d:
  path=Path(d)/(n+'.png')
  p.bitmap(src,path)
  bm=np.array(Image.open(path).convert("L"))
  read=[]
  for i,c in enumerate(strip):
   for sheet,x,y in [(im,29,start+i*8),(bm,24,44+i*8)]:
    for w in [320,640,1280]:
     frame=camera_frame(sheet,x,y,w,dx=w/320,dy=-w/320,angle=.8)
     frame=cv2.GaussianBlur(frame,(5,5),1.0)
     frame=np.uint8(frame*.68+48)
     pts,obs,msg=p.measure(frame)
     assert obs==(i%4,c),(n,c,i,w,obs,msg)
   read.append(obs)
  r=p.Reader()
  while r.direction:
   r.accept(*read[r.row])
   p.show_lamps(r,lamps)
   assert [int(l.value) for l in lamps]==[int(b) for b in r.lamps]
  assert expected[k]==(r.executed,r.moves,r.pointer,r.cells)
  print("OK",p.summary(r))
  if k==0:
   frame=camera_frame(im,29,start+12*8)
   pts,obs,msg=p.measure(frame)
   result=p.draw_preview(cv2,cv2.cvtColor(frame,cv2.COLOR_GRAY2BGR),r,pts,obs,msg,True)
   assert result.shape == (804,800,3)  # 800x600 view plus the status panels
for led in lamps:led.close()
# Test hand feed via a fake camera with the unmodified OpenCV frame analysis and graphics.
from unittest.mock import patch
from contextlib import redirect_stdout
from io import StringIO
class FakeCamera:
 def __init__(self): self.seq=[]; self.keys=[]
 def isOpened(self): return True
 def release(self): pass
 def read(self): return True,self.seq.pop(0).copy()
camera=FakeCamera()
r=p.Reader()
src="S"+p.DEMOS['bb2']+"E"
while r.direction:
 i=r.row
 camera.seq.extend([cv2.cvtColor(camera_frame(im,29,start+i*8,width=320),cv2.COLOR_GRAY2BGR)]*4)
 camera.keys.extend([-1,-1,32,-1])
 r.accept(i%4,src[i])
camera.keys[-1]=ord('q')
stdout=StringIO()
with patch.object(cv2,'VideoCapture',lambda x:camera),patch.object(cv2,'imshow',lambda *args:None),patch.object(cv2,'waitKey',lambda ms:camera.keys.pop(0)),patch.object(cv2,'getWindowProperty',lambda *args:1),patch.object(cv2,'destroyAllWindows',lambda:None),redirect_stdout(stdout):
 p.camera(0,pins)
assert p.summary(r) in stdout.getvalue(),stdout.getvalue()
print('PASS: camera loop on simulated feed including backtracking and mock GPIO')
