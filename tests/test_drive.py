import cv2, numpy as np, fitz, io, os
from unittest.mock import patch
from contextlib import redirect_stdout
from gpiozero import Device
from gpiozero.pins.mock import MockFactory
import sys
sys.path.insert(0, "software")
import paper_tape as p
Device.pin_factory=MockFactory()
ms=[17,23,22,32]
pins=[5,6,13,19,26,16,20,21]
source=fitz.open("docs/bench/Brainfuck-Tape-Kit.pdf")
def raster(i):
 z=source[i].get_pixmap(matrix=fitz.Matrix(25.4/9,25.4/9),colorspace=fitz.csGRAY)
 return np.frombuffer(z.samples,dtype=np.uint8).reshape(z.height,z.width)
a,b=raster(1),raster(2)
class Cam:
 def __init__(self,src,idx,model=31.83,reverse=False,jam=False):
  self.im,self.lo=(np.vstack((b[8*42:8*261,8*13:8*71],b[8*42:8*261,8*79:8*137])),31) if idx==3 else (a[:,8*(13+66*idx):8*(71+66*idx)],147.5-4*(len(src)+1))
  self.st=0;self.current=0; self.high=0;self.rev=reverse; self.k=model;self.jam=jam; self.feed=[];self.tick=0;self.worst=0
 def isOpened(self):return True
 def read(self):
  self.tick+=1
  if self.tick==20000: raise ValueError('timeout')
  scale=320*.6/(43*8)
  x=8*29;y=8*(self.lo+8*self.current)
  m=np.array([[scale,0,160-scale*x],[0,scale,120-scale*y]])
  frame=cv2.warpAffine(self.im,m,(320,240),borderValue=240)
  self.worst=max(self.worst,abs(self.current-round(self.current))*8)
  return True, cv2.cvtColor(frame,cv2.COLOR_GRAY2BGR)
 def wait(self,ms):
  if self.tick==3:return ord("g")
  if self.tick>3 and Device.pin_factory.pin(22).state:return ord('q')
  return -1
 def pulse(self,t):
  if Device.pin_factory.pin(17).state:
   assert not Device.pin_factory.pin(22).state
   sign=1 if Device.pin_factory.pin(23).state!=self.rev else -1
   self.feed.append(sign)
   if not self.jam:self.current+=sign/self.k
 def release(self): pass
 def run(self):
  out=io.StringIO()
  start=[0.]
  def clock():
   start[0]+=.04
   return start[0]
  with patch.object(cv2,'VideoCapture',lambda x:self),patch.object(cv2,'imshow',lambda *args:None),patch.object(cv2,'waitKey',self.wait),patch.object(cv2,'getWindowProperty',lambda *args:1),patch.object(cv2,'destroyAllWindows',lambda:None),patch.object(p.time,'sleep',self.pulse),patch.object(p.time,'monotonic',clock),redirect_stdout(out):
   p.camera(0,pins,ms,self.rev)
  return out.getvalue()
for idx,name in enumerate(p.DEMOS):
 src=p.DEMOS[name]; cam=Cam(src,idx,[30.99,32.4,31.83,31.1][idx],idx==3)
 out=cam.run()
 assert p.summary(p.demo(src)) in out,out
 print('PASS',name,cam.tick,'frames',len(cam.feed),'motor pulses, max displacement (mm)',cam.worst,flush=True)
cam=Cam(p.DEMOS['bb2'],3,jam=True)
try:
 cam.run()
 raise AssertionError("No fault for jam")
except ValueError as e:
 assert 'not confirmed' in str(e), e
 assert len(cam.feed)==32
 print("PASS jam",e)
