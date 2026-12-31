"""Check revision B quantities, cost arithmetic and PDF links."""
from pathlib import Path
from decimal import Decimal
import csv
import fitz

with Path('docs/Parts.csv').open(encoding='utf-8-sig',newline='') as f:
    rows=list(csv.DictReader(f))
totals = {}
for row in rows:
    cost = int(row['Buy']) * Decimal(row['USD each'])
    assert cost == Decimal(row['USD extended'])
    key=row['Budget']
    totals[key]=totals.get(key,Decimal(0))+cost
    if key in ('Added','Finish') or (key=='Power' and row['Part']!='Power wiring allowance'):
        assert row['Listing'].startswith('https://')
assert totals=={'Original':Decimal('264.14'),'Power':Decimal('77.74'),
                'Added':Decimal('120.36'),'Finish':Decimal('63.25'),'Optional':Decimal('64.74')},totals
shell=[r for r in rows if 'walnut plywood' in r['Part']]
assert len(shell)==1 and shell[0]['Buy']=='1' and shell[0]['Group']=='07 Enclosure and guides'
assert 'PureBond 1727' in shell[0]['Part'] and '5.16 mm' in shell[0]['Notes']
finish=[r for r in rows if r['Budget']=='Finish']
assert len(finish)==6 and all(r['Group']=='08 Finish' for r in finish)
assert all(any(part in r['Part'] and count==r['Buy'] for r in finish)
           for part,count in [('walnut edge banding','1'),('satin polyurethane','1'),('satin black','1'),
                              ('brass wood screws','4'),('Cream White','1'),('vinyl decal','1')])
power=[r for r in rows if r['Budget']=='Power']
assert len(power)==6 and all(r['Buy']=='1' for r in power)
assert all(any(part in r['Part'] for r in power)
           for part in ('Adafruit 352','54-00526','Konnected','PowerBlock','471017268143'))
assert not any(part in r['Part'] for r in rows
               for part in ('Pololu 1774','LLS1-3A','Pololu 2449','COM-11155'))
assert any('PCF8574' in r['Part'] and r['Group']=='05 Controls'
           and r['Budget']=='Optional' and r['Buy']=='1' for r in rows)
core = sum(totals.values()) - totals['Optional']
printing = sum(Decimal(r['USD extended']) for r in rows if r['Group']=='04 Printing')
as_rendered = core+sum(Decimal(r['USD extended']) for r in rows if r['Group']=='05 Controls')
build_prices = (core, core+printing, sum(totals.values()))
readme = Path('README.md').read_text()
assert all(f'${value:.2f}' in readme for value in (*build_prices, as_rendered, totals['Power'], totals['Added'], totals['Finish']))
print(totals, 'All options',sum(totals.values()))

# Header numbering from the Pi 4B pinout, in physical pin order.
with Path('hardware/GPIO.csv').open(encoding='utf-8-sig',newline='') as f:
    header = list(csv.DictReader(f))
pinout = ('3V3 5V 2 5V 3 GND 4 14 GND 15 17 18 27 GND 22 23 3V3 24 10 GND '
          '9 25 11 8 GND 7 0 1 5 GND 6 12 13 GND 19 16 26 20 GND 21').split()
assert [int(r['Pin']) for r in header] == list(range(1,41))
assert [r['BCM'] or r['Function'] for r in header] == pinout
assert [(r['Function'],r['Direction']) for r in header[10:12]] == [('Status','Out'),('Shutdown','In')]
assert all(r['Direction']=='Reserved' for r in header[26:28])
with fitz.open('docs/GPIO.pdf') as card:
    assert len(card)==1
    copy = card[0].get_text()
    assert all(term in copy for term in ('S2','S1','BCM 24','PowerBlock SWITCH','1 kΩ','PCF8574'))
print('Pi header and GPIO card passed.')

assert len(list(Path('hardware').rglob('*.stl')))==15
for name in ('Reel-to-Reel-Parts','Cassette-Cutaway'):
    with fitz.open('docs/'+name+'.pdf') as doc:
        assert len(doc)==4
        content=' '.join(p.get_text() for p in doc)
        assert '180 mm' in content and '220 mm' in content
        for page in doc:
            assert all(0<=w[0]<w[2]<=page.rect.width and 0<=w[1]<w[3]<=page.rect.height for w in page.get_text('words'))
        if name.startswith('Reel'):
            links={item.get('uri','') for page in doc for item in page.get_links()}
            assert all(not r['Listing'] or r['Listing'] in links for r in rows)
            assert all(f'${value:.2f}' in doc[0].get_text() for value in build_prices)
            assert all(f'${value:.2f}' in content for value in (totals['Added'], totals['Power']))
            assert all(r['Part'] in doc[1].get_text() for r in power)
            assert all(r['Part'] in doc[2].get_text() for r in shell+finish)
            assert all(f'${value:.2f}' in doc[2].get_text() for value in (totals['Finish'],as_rendered))
            assert all(term in doc[3].get_text() for term in
                       ('powerblockservice','PowerBlock SWITCH','PowerBlock LED','BCM 24'))
            print(len(rows),'purchase lines,',sum(bool(r['Listing']) for r in rows),'linked listings')
# Checks use the nominal deck and panel thicknesses from the drawings.
assert 180-5.6-(116+53.5)>4.8 and 220-5.6-(155+53.5)>5.8
assert 287+212+75+40+168.8+281.4+5*3<48*25.4
assert max(490,2*208.8+3)<24*25.4
# Front, lid and upper back on one film roll. Two rear pieces and two
# sides on the other, allowing 4 mm per edge for trimming.
assert max(3*498,2*498+2*(208.8+8)) < 78*25.4 and 287+8 < 17*25.4
assert 490 < 20*25.4 and 287 < 12*25.4
# Check physical print size, including the scale on the paper fitting guide.
with fitz.open('docs/assembly/Turing-01-Decals.pdf') as doc:
    assert len(doc)==1 and doc[0].rect==fitz.Rect(0,0,20*72,12*72)
    sizes = [(round(r.width*25.4/72,2), round(r.height*25.4/72,2))
             for r in (shape['rect'] for shape in doc[0].get_drawings())]
    assert (426,79) in sizes and (456,180) in sizes
with fitz.open('docs/assembly/Turing-01-Control-Strip.pdf') as doc:
    assert len(doc)==1 and doc[0].rect==fitz.Rect(0,0,792,612)
    assert any(abs(d['rect'].width*25.4/72-50)<.01 and not d['rect'].height
               for d in doc[0].get_drawings())
assert 4*68+3*3<12*25.4
# Power plate, slit cover and cursor bridge share one 8 × 10 in acrylic sheet.
assert 130 < 8*25.4 and 54+30+10+3*3 < 10*25.4
assert 1.5 <= .080*25.4 <= 3.5  # Tensility 54-00526 panel limits
assert round(.080*25.4+.47,2)==2.50  # Add backing shim only at the rocker
print('Revision B drawings and purchase schedule passed.')
