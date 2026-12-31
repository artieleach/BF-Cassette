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
    if key=='Added':
        assert row['Listing'].startswith('https://')
assert totals=={'Original':Decimal('294.03'),'Added':Decimal('101.80'),'Optional':Decimal('59.79')},totals
print(totals, 'All options',sum(totals.values()))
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
            assert all(t in content for t in ('$395.83','$445.77','$455.62','$101.80'))
            print(len(rows),'purchase lines,',sum(bool(r['Listing']) for r in rows),'linked listings')
# Checks use the nominal deck and panel thicknesses from the drawings.
assert 180-5.6-(116+53.5)>4.8 and 220-5.6-(155+53.5)>5.8
assert 287+212+75+40+168.8+281.4+5*3<48*25.4
assert max(490,2*208.8+3)<24*25.4
assert 4*68+3*3<12*25.4
print('Revision B drawings and purchase schedule passed.')
