"""Actual-size outside-face patterns for Turing 01. Run from the project root.

The art is drawn once per physical panel in millimetres from its lower left.
Home sheets clip that same art at the joins. The large sheet has no joins.
"""
from math import asin, ceil, cos, pi, sin, sqrt, tan
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, letter, landscape
from reportlab.lib.units import mm, inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

from shell import DECK, W, SCREW_X, STEP, PANELS, T

ROOT = Path(__file__).resolve().parents[1]
for style, file in [('Body','ibm-plex-sans/IBMPlexSans_400Regular'),
                    ('Bold','ibm-plex-sans/IBMPlexSans_700Bold'),
                    ('Display','space-grotesk/SpaceGrotesk_700Bold'),
                    ('Mono','dm-mono/DMMono_400Regular')]:
    pdfmetrics.registerFont(TTFont(style, str(ROOT/'tools/fonts'/(file+'.ttf'))))

INK, DARK, MUTED = '#141414','#272624','#555B59'
TEAL, RUST, PAPER, RULE = '#00635F','#A83C1D','#F8F5EB','#ABB4AC'
CUT, EDGE, MARK = .30, .22, .18
OVERLAP = 7
SPLITS = (0,164,326,W)
ROW = 90
HEIGHT = {k:PANELS[k].cross for k in ('front','upper','lower')}


def start(path, size, title='Panel templates'):
    global c
    prefix = title.title().replace(' ', '-')
    c = Canvas(str(ROOT/'docs'/f'{prefix}-{path}.pdf'), pagesize=size, invariant=True)
    c.setViewerPreference('PrintScaling','None')
    c.setViewerPreference('Duplex','Simplex')
    c.setTitle(f'Turing 01 | {title} | {path} | Actual size')
    c.setAuthor('BF-Casette')


def page(size, title):
    global pw, ph
    c.setPageSize(size)
    pw, ph = [n/mm for n in size]
    c.scale(mm,mm)
    tag = title.split(' ')[0]
    c.bookmarkPage(tag)
    c.addOutlineEntry(title,tag)
    c.setLineCap(0)


def text(x,y,value,pt=10,font='Body',color=DARK,align='left',limit=None):
    if limit:
        assert pdfmetrics.stringWidth(value,font,pt)/mm <= limit, value
    c.setFont(font,pt/mm)
    c.setFillColor(HexColor(color))
    {'left':c.drawString,'center':c.drawCentredString,'right':c.drawRightString}[align](x,y,value)


def centered(x,y,value,pt=10,font='Body',color=DARK,limit=None):
    text(x,y,value,pt,font,color,'center',limit)


def stroke(width,color=INK):
    c.setLineWidth(width)
    c.setStrokeColor(HexColor(color))


def line(x,y,u,v,width=MARK,color=INK):
    stroke(width,color)
    c.line(x,y,u,v)


def fill(x,y,w,h,color):
    c.setFillColor(HexColor(color))
    c.rect(x,y,w,h,stroke=0,fill=1)


def path(points,color,width=.2,close=False):
    p=c.beginPath()
    p.moveTo(*points[0])
    for pt in points[1:]:
        p.lineTo(*pt)
    if close:
        p.close()
    stroke(width,color)
    c.drawPath(p)


def arc(p,x,y,r,a,b,first=False):
    """Cubic circular arcs of at most 30 degrees, including the keyed profiles."""
    if first:
        p.moveTo(x+r*cos(a), y+r*sin(a))
    n = ceil(abs(b-a)/(pi/6))
    delta=(b-a)/n
    k=4/3*tan(delta/4)
    for i in range(n):
        u,v=a+i*delta,a+(i+1)*delta
        p.curveTo(x+r*(cos(u)-k*sin(u)), y+r*(sin(u)+k*cos(u)),
                  x+r*(cos(v)+k*sin(v)), y+r*(sin(v)-k*cos(v)),
                  x+r*cos(v), y+r*sin(v))


def cut(p):
    p.close()
    stroke(CUT)
    c.drawPath(p)


def rounded(x,y,w,h,r):
    l,b=x-w/2+r,y-h/2+r
    u,t=x+w/2-r,y+h/2-r
    p=c.beginPath()
    p.moveTo(l,y-h/2)
    for i,(cx,cy) in enumerate([(u,b),(u,t),(l,t),(l,b)]):
        a=(i-1)*pi/2
        p.lineTo(cx+r*cos(a),cy+r*sin(a))
        arc(p,cx,cy,r,a,a+pi/2)
    cut(p)


def cross(x,y,arm=3,weight=MARK):
    line(x-arm,y,x+arm,y,weight)
    line(x,y-arm,x,y+arm,weight)


def bore(x,y,r):
    p=c.beginPath()
    arc(p,x,y,r,0,2*pi,True)
    cut(p)
    cross(x,y)


def corners(x,y,w,h,r):
    for i in [-1,1]:
        for j in [-1,1]:
            cross(x+i*(w/2-r),y+j*(h/2-r),1.2,.14)


def screw(x,y,code,side=1):
    cross(x,y)
    centered(x+side*5.8,y-1.2,code,9,'Bold',RUST)


def shell_marks(panel):
    origin = STEP if panel=='upper' else DECK
    heights = {'front':(22,288),'upper':(105,280),'lower':(22,74)}[panel]
    for h in heights:
        screw(SCREW_X,h-origin,'S')
        screw(W-SCREW_X,h-origin,'S',-1)


def arrow(x,y,width=9):
    line(x,y,x,y+width,.32,TEAL)
    path([(x-1.6,y+width-2),(x,y+width),(x+1.6,y+width-2)],TEAL,.32)


def tag(x,y,key,name):
    if key:
        text(x,y,key,15,'Display',TEAL)
        x+=10
    text(x,y,name,9,'Mono',MUTED)


def scale_bar(x,y,n=50,vertical=False):
    c.saveState()
    c.translate(x,y)
    if vertical:
        c.rotate(90)
    line(0,0,n,0,.24)
    for i in range(0,n+1,5):
        r=1.8 if i in (0,n) else 1 if i%10==0 else .6
        line(i,-r,i,r,.18)
    centered(n/2,2.5,f'{n} mm',8.5,'Mono')
    c.restoreState()


def front(tiles):
    # Coordinates in the 3D model include the poplar deck. Here z=0 is
    # the finished bottom edge of the removable plywood face.
    shell_marks('front')
    y=191-DECK
    rounded(245,y,364,130,65)
    for x,side in [(128,-1),(362,1)]:
        cross(x,y,2,.14)
        centered(x,y+6,'R65',10,'Mono')
        centered(x,y-8,'ARC CENTER',8,'Mono',MUTED)
        line(x+side*4,y,x+side*59,y,.13,MUTED)
        path([(x+side*57,y+1.2),(x+side*59,y),(x+side*57,y-1.2)],MUTED,.15)
    centered(245,190,'Reel window',21,'Display')
    centered(245,179,'364 × 130 mm    /    R65',12,'Mono')
    centered(245,161,'REMOVE',14,'Bold',RUST)
    centered(245,150,'Keep the blade on this side of the line.',10.5,'Body',MUTED)
    if tiles:
        for i,x in enumerate([30,190,352]):
            tag(x,269,f'F{i+1}','FRONT   /   TOP')
            arrow(x+89,268,7)
        for i,x in enumerate([30,190,352]):
            tag(x,76,f'F{i+4}','FRONT   /   BOTTOM')
    else:
        tag(24,269,'','FRONT    /    WALNUT FACE UP')
        arrow(448,267,8)
    y=73-DECK
    rounded(245,y,72,18,3)
    corners(245,y,72,18,3)
    centered(245,y-1.35,'REMOVE',10,'Bold',RUST)
    centered(245,42,'Reader slit   /   72 × 18 mm   /   R3',11,'Bold')
    centered(245,34,'Four small crosses locate the corner radii.',9,'Body',MUTED)
    centered(108,46,'Optional buttons    /    Ø16 mm',11,'Bold')
    for x,label in [(75,'RUN'),(97,'PAUSE'),(119,'STEP'),(141,'RESET')]:
        bore(x,37-DECK,8)
        centered(x,9,label,8.5,'Mono')
    bore(371,37-DECK,3.6)
    text(383,26,'Optional speed dial',11,'Bold')
    text(383,19,'Ø7.2 mm in the model',9.6,'Mono')
    text(383,12,'Check the encoder first.',9.6,'Bold',RUST)
    centered(245,10,'BOTTOM    /    RESTS ON DECK',9,'Mono',TEAL)


def upper(tiles):
    shell_marks('upper')
    if tiles:
        for i,x in enumerate([30,190,352]):
            tag(x,187,f'U{i+1}','UPPER BACK')
            arrow(x+90,186,7)
    centered(245,130,'Upper back',21,'Display')
    centered(245,119,'490 × 212 mm    /    OUTSIDE',10.5,'Mono',TEAL)
    centered(245,98,'Mark four screw centers only.',13,'Bold')
    centered(245,88,'The rear power opening is on the lower cover.',10.5,'Body',MUTED)
    centered(245,17,'BOTTOM    /    MEETS STEP',9,'Mono',TEAL)
    for x in (82,408):
        centered(x,110,'WALNUT FACE UP',11,'Mono',TEAL)
        centered(x,100,'S    /    Cover screw center',10,'Body')
        centered(x,91,f'{SCREW_X:.2f} mm in from the finished end',9.5,'Body',MUTED)


def lower(tiles):
    # Rear view, left to right. Mirror the front-view datum exactly once.
    shell_marks('lower')
    x,y=W-333,48-DECK
    rounded(x,y,100,34,4)
    corners(x,y,100,34,4)
    for u,sign in [(W-390,-1),(W-276,1)]:
        for z in (29,67):
            screw(u,z-DECK,'P',sign)
    tag(25,59,'L1' if tiles else '','LOWER BACK')
    arrow(33,39,9)
    text(38,42,'TOP',10,'Mono',TEAL)
    centered(x,38,'REMOVE',12,'Bold',RUST)
    centered(x,29,'100 × 34 mm   /   R4',10,'Mono')
    centered(x,64,'ONE OPENING IN PLYWOOD',8.5,'Mono',MUTED)
    tag(270,59,'L2' if tiles else '','LOWER BACK')
    arrow(438,58,7)
    text(270,41,'Service cover    /    490 × 75 mm',14,'Display')
    text(270,31,'S    Cover screws                         P    Acrylic plate fixings',10,'Bold')
    text(270,20,'Opening center is 157 mm from the left and 35 mm from the bottom.',10,'Body')
    text(270,11,'Measure from this face as you look at the back of the machine.',9.5,'Body',MUTED)


def plate():
    # The acrylic pattern is cut from a different sheet, outside face up.
    rounded(65,27,130,54,4)
    for x,side in [(8,1),(122,-1)]:
        for y in (8,46):
            screw(x,y,'P',side)
    for x,label in [(36,'ROCKER'),(65,'LED'),(94,'DC JACK')]:
        centered(x,43,label,8.6,'Mono')
    # The 2.2-wide anti-rotation key reaches 11 mm below rocker center.
    p=c.beginPath()
    a=asin(1.1/10.1)
    arc(p,36,27,10.1,-pi/2+a,3*pi/2-a,True)
    p.lineTo(34.9,16)
    p.lineTo(37.1,16)
    cut(p)
    cross(36,27)
    bore(65,27,2.6)
    # The horizontal flats are 12.8 mm apart, on a 13.9 mm circle.
    a=asin(6.4/6.95)
    p=c.beginPath()
    arc(p,94,27,6.95,-a,a,True)
    p.lineTo(94-sqrt(6.95**2-6.4**2),33.4)
    arc(p,94,27,6.95,pi-a,pi+a)
    cut(p)
    cross(94,27)
    for x,s in [(36,'Ø20.2 + KEY'),(65,'Ø5.2'),(94,'Ø13.9 + FLATS')]:
        centered(x,9,s,8,'Mono')
    arrow(116,23,8)


def diamond(x,y):
    # Split a diamond in half with the paper trim. Match both halves when taping.
    path([(x-3,y),(x,y+3),(x+3,y),(x,y-3)],TEAL,.32,True)


def joins(which):
    h=HEIGHT[which]
    xs = (W/2,) if which=='lower' else SPLITS[1:3]
    marks = {'front':(12,67,104,258),'upper':(26,186),'lower':(10,65)}[which]
    c.setDash(3,1.8)
    for x in xs:
        line(x,0,x,h,.18,TEAL)
    if which=='front':
        line(0,ROW,W,ROW,.18,TEAL)
    c.setDash()
    for x in xs:
        for y in marks:
            diamond(x,y)
    if which=='front':
        for x in (24,141,188,302,349,466):
            diamond(x,ROW)


def panel(which,tiles):
    stroke(EDGE,MUTED)
    c.rect(0,0,W,HEIGHT[which])
    {'front':front,'upper':upper,'lower':lower}[which](tiles)
    if tiles:
        joins(which)


def tile(which,x0,y0,x1,y1,px,py):
    # px,py locate the lower left of the visible region, including overlap.
    left=x0-(OVERLAP if x0 else .5)
    right=x1+(OVERLAP if x1<W else .5)
    bottom=y0-(OVERLAP if y0 else .5)
    top=y1+(OVERLAP if y1<HEIGHT[which] else .5)
    assert px>=12 and py>=12 and px+right-left<=pw-12 and py+top-bottom<=ph-12
    c.saveState()
    clip=c.beginPath()
    clip.rect(px,py,right-left,top-bottom)
    c.clipPath(clip,stroke=0,fill=0)
    c.translate(px-left,py-bottom)
    panel(which,True)
    c.restoreState()


def stripes(x,y):
    for i,color in enumerate(['#E9A52C','#DA601D',RUST]):
        fill(x,y+i*1.8,20,1.8,color)


def instructions(i,bottom=False):
    if bottom:
        return 'Trim the top and left joins.' if i else 'Trim the top join.'
    return 'Trim the left join.' if i else 'Keep the right overlap.'


def upright(size,which,i,paper):
    is_front=which=='front'
    key=('F' if is_front else 'U')+str(i+1)
    title='Front, upper row' if is_front else 'Upper back'
    page(size,key+' / '+title)
    text(15,ph-20,key,18,'Display',TEAL)
    text(29,ph-20,title,15,'Display')
    text(pw-15,ph-19,f'{paper}    /    100%    /    OUTSIDE',9,'Mono',MUTED,'right')
    bottom = ROW if is_front else 0
    x0,x1=SPLITS[i:i+2]
    printed_width=x1-x0+(.5 if not i else OVERLAP)+(.5 if i==2 else OVERLAP)
    printed_height=HEIGHT[which]-bottom+.5+(OVERLAP if bottom else .5)
    tile(which,x0,bottom,x1,HEIGHT[which],(pw-printed_width)/2,(ph-printed_height)/2)
    text(15,20,instructions(i),11,'Bold')
    text(15,14,'Match the diamonds. Dashed lines are for paper only.',9,'Body',MUTED)
    scale_bar(pw-65,16)
    c.showPage()


def paired(size,i,paper):
    key='F'+str(i+4)
    other=('L1','L2','P')[i]
    page(landscape(size),key+' / Front, lower row + '+other)
    y0=(ph-182)/2
    left=(pw-253)/2
    tile('front',SPLITS[i],0,SPLITS[i+1],ROW,left,y0+84)
    side=left+184
    text(side,y0+170,key+'   /   '+other,16,'Display',TEAL)
    text(side,y0+161,paper+'   /   100%   /   SINGLE SIDE',8,'Mono',MUTED)
    text(side,y0+145,key+'   Front',11,'Bold')
    text(side,y0+138,instructions(i,True),9.5,'Body')
    text(side,y0+125,other+('   Lower back' if i<2 else '   Acrylic only'),11,'Bold')
    text(side,y0+118,('Keep the right overlap.','Trim the left join.','Cut out the plate outline.')[i],9.5)
    scale_bar(side,y0+96)
    c.setDash(.8,1.4)
    line(left,y0+80,left+253,y0+80,.16,MUTED)
    c.setDash()
    if i<2:
        tile('lower',i*245,0,(i+1)*245,75,left,y0)
    else:
        c.saveState()
        c.translate(left+3,y0+10)
        plate()
        c.restoreState()
        x=left+145
        text(x,y0+63,'P    /    Power plate',14,'Display',TEAL)
        text(x,y0+54,'2.03 mm ACRYLIC ONLY',10.5,'Bold',RUST)
        text(x,y0+45,'Outside up. Cut the 130 × 54 outline with R4 corners.',10)
        text(x,y0+37,'Match all four P centers to the lower cover.',10)
        text(x,y0+29,'Rocker key is 2.2 wide and ends 11 below center.',10)
        text(x,y0+21,'Leave 12.8 between the two horizontal jack flats.',10)
        text(x,y0+13,'Check your fittings and add the 0.47 rocker shim.',10)
    c.showPage()


def calibration(x,y):
    stroke(.22)
    c.rect(x,y,50,50)
    centered(x+25,y+30,'50 × 50 mm',14,'Display',TEAL)
    centered(x+25,y+22,'CHECK BOTH AXES',9,'Mono')
    centered(x+25,y+14,'Line center to center',9,'Body',MUTED)


def notes(x,y,lines,pt=10,spacing=5.3,width=None):
    for i,s in enumerate(lines):
        text(x,y-i*spacing,s,pt,limit=width)


def plotter():
    size=(24*inch,36*inch)
    start('24x36',size)
    page(size,'Full sheet / All panels')
    x=(pw-W)/2
    stripes(x,880)
    text(x+28,880,'TURING 01    /    REV B    /    24 × 36 IN',17,'Mono',TEAL)
    text(x,856,'Panel templates',42,'Display')
    text(x+W,880,'ACTUAL SIZE    /    100%    /    MILLIMETERS',17,'Mono',TEAL,'right')
    scale_bar(x+W-100,862,100)
    text(x+W,852,'Print single-sided. Turn off all scaling and mirroring.',15,'Bold',RUST,'right')
    for key,y,label,description in [
            ('front',538,'Front','Buttons and speed dial are optional. Check the encoder bushing before drilling.'),
            ('upper',301,'Upper back','Four screw centers only. The top edge is banded.'),
            ('lower',201,'Lower back','Face the back of the case. The opening goes on your left.')]:
        top=y+HEIGHT[key]
        text(x,top+7,f'{label}    /    {W} × {HEIGHT[key]} mm',22,'Display',TEAL)
        text(x+W,top+7,description,14,'Body',DARK,'right',320)
        c.saveState()
        c.translate(x,y)
        panel(key,False)
        c.restoreState()
    text(x,173,'Power plate    /    130 × 54 mm',21,'Display',TEAL)
    c.saveState()
    c.translate(x,106)
    plate()
    c.restoreState()
    text(211,151,'Use 2.03 mm acrylic for this piece.',19,'Bold',RUST)
    notes(211,138,[
        'Cut the rounded outline with 4 mm corner radii. Match its four P centers to the lower back.',
        'The rocker key is 2.2 mm wide and ends 11 mm below center. Use the 0.47 mm rocker shim.',
        'Leave 12.8 mm between the horizontal jack flats. Test all three fittings on scrap first.',
    ],15,10,336)
    line(x,89,x+W,89,.24,RULE)
    calibration(x,25)
    text(x+67,69,'Before you mark the wood',18,'Display',TEAL)
    notes(x+67,56,[
        'Check the square and 100 mm rule. Each plywood outline must be 490 mm wide.',
        f'Tape to the outside of the {T:.2f} mm walnut plywood with the top edge up.',
        'Align the gray outline to the finished edges after banding both ends and the top.',
        'Leave the line on the part. Cut in the waste and finish to the line.'
    ],13.5,8.6,199)
    text(x+283,69,'Center marks',18,'Display',TEAL)
    notes(x+283,56,[
        f'S marks the #6 screws, {SCREW_X:.2f} mm in. Check clearance and cleat pilots on scrap.',
        'P marks the plate fasteners. Select the drill and length to suit the actual hardware.',
        'Small corner crosses locate Ø6 drills for R3 and Ø8 drills for R4 in the plywood.',
        'Use the two R65 crosses as compass centers only. Leave them undrilled.'
    ],13.5,8.6,207)
    c.showPage()
    c.save()


def map_row(x,y,width,h,labels):
    w=width/len(labels)
    for i,s in enumerate(labels):
        u=x+i*w
        fill(u,y,w,h,PAPER)
        stroke(.21,TEAL)
        c.rect(u,y,w,h)
        centered(u+w/2,y+h/2-1.25,s,10,'Bold',TEAL)


def guide(size,paper):
    page(size,'Guide / Print and assemble')
    x=15
    stripes(x,ph-20)
    text(40,ph-19.6,'TURING 01   /   REV B',10,'Mono',TEAL)
    text(pw-x,ph-19.6,paper+'   /   1:1   /   mm',10,'Mono',MUTED,'right')
    text(x,ph-33,'Panel templates',25,'Display')
    text(pw-x,ph-32,'Front, two back panels and acrylic power plate',10,'Body',MUTED,'right',100)
    line(x,ph-39,pw-x,ph-39,.23,RULE)
    calibration(pw-x-50,ph-96)
    text(x,ph-51,'1    Print this page first',15,'Display',TEAL)
    text(x,ph-61,'Select Actual size (100%), single-sided, with auto-rotate.',11,'Bold',limit=120)
    notes(x,ph-68,[
        'Disable Fit, Shrink, borderless expansion and mirroring.',
        'Measure the square both ways and the 100 mm rule below.',
        'If any length is off, correct the print settings before continuing.'
    ],10,5.7,120)
    scale_bar(x+1,ph-93,100)
    line(x,ph-103,pw-x,ph-103,.23,RULE)
    text(x,ph-114,'2    Tape the pieces together',15,'Display',TEAL)
    y=ph-125
    text(x,y,'Front   /   490 × 287',10.5,'Bold')
    map_row(x,y-14,69,11,['F1','F2','F3'])
    map_row(x,y-22,69,8,['F4','F5','F6'])
    text(x,y-30,'Upper back   /   490 × 212',10.5,'Bold')
    map_row(x,y-49,69,16,['U1','U2','U3'])
    text(x,y-57,'Lower back   /   490 × 75',10.5,'Bold')
    map_row(x,y-69,69,9,['L1','L2'])
    x2=92
    text(x2,y,'Pages 2–4 and 8–10 are portrait.',10.5,'Bold')
    notes(x2,y-6,[
        'Split landscape pages 5–7 on the dotted line.',
        'Keep the acrylic plate on page 7 separate.'
    ],10,5.4,103)
    text(x2,y-21,'Assemble each row from left to right.',10.5,'Bold')
    notes(x2,y-27,[
        'Trim each incoming piece at its left dashed line.',
        'Lay it over the previous piece. Line up the two',
        'halves of each diamond, then tape the seam.',
        'Trim the top of F4–F6 at the dashed line and',
        'overlap that row onto F1–F3 the same way.'
    ],10,5.4,103)
    diamond(x2+3.5,y-61)
    c.setDash(1,.9)
    line(x2+3.5,y-66,x2+3.5,y-56,.18,TEAL)
    c.setDash()
    text(x2+11,y-60,'Dashed joins and diamonds are',10,'Bold',TEAL)
    text(x2+11,y-66,'for the paper only.',10,'Bold',TEAL)
    # Let the extra height of A4 open up the final section.
    h=(ph-279.4)/2
    line(x,78+h,pw-x,78+h,.23,RULE)
    text(x,67+h,'3    Align with the finished edges',15,'Display',TEAL)
    text(x,58+h,'Check that each plywood pattern is 490 mm wide. Trim to the gray border. Tape to the walnut face.',10.5,'Bold',limit=pw-30)
    text(x,52+h,'Align the banded ends and top. The unbanded bottom rests on the deck or step. Heights already include this offset.',9.6,limit=pw-30)
    text(x,46+h,f'Screw marks assume {T:.2f} mm stock. If it differs, set S in from each end by the stock thickness plus 6.35 mm.',9.6,limit=pw-30)
    gap=8+h/5
    for i,(s,desc) in enumerate([
        ('Cuts','Cut on the waste side of solid black outlines. Drill the optional controls only if fitted.'),
        ('Radii','Small corner crosses locate Ø6 drills for R3 and Ø8 for R4. Use R65 marks for a compass only.'),
        ('S','Cover screw centers. Check #6 clearance through the panel and pilot size in the cleat.'),
        ('P','Plate fastener centers. Match both patterns and size holes for your mounting hardware.')
    ]):
        ty=37+h-gap*i
        if i<2:
            text(x,ty,s,10.5,'Bold',RUST)
        else:
            screw(x+3,ty+1.2,s)
        text(x+19,ty,desc,9.6,limit=pw-49)
    c.showPage()


def home(name,size):
    paper='US LETTER' if name=='Letter' else name
    start(name,size)
    guide(size,paper)
    for i in range(3):
        upright(size,'front',i,paper)
    for i in range(3):
        paired(size,i,paper)
    for i in range(3):
        upright(size,'upper',i,paper)
    c.save()


if __name__=='__main__':
    plotter()
    home('Letter',letter)
    home('A4',A4)
