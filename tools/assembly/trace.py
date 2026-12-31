"""Export the BB(2) paper artwork, reversal demo and full physical reader trace."""
from pathlib import Path
from runpy import run_path
import json

base = Path(__file__).resolve().parent
reader = run_path(base.parents[1]/'software/paper_tape.py')
strip = 'S' + reader['DEMOS']['bb2'] + 'E'
rows = [dict(bits=reader['marks'](i,c), glyph=reader['FONT'][c], symbol=c)
        for i,c in enumerate(strip)]
machine = reader['Reader']()
trace = []
while machine.direction:
    index, mode = machine.row, machine.mode
    assert len(trace) <= 210, 'BB(2) did not halt on schedule'
    machine.accept(*reader['parse'](rows[index]['bits']))
    # As in the bench viewer, show what the reader did on this row and
    # the resulting byte. A bracket search crosses rows without executing.
    trace.append(dict(row=index, mode=mode if machine.direction else 'halt',
                      cell=machine.pointer, byte=machine.byte, executed=machine.executed))
assert machine.mode == 'halt' and machine.moves == 210 and machine.executed == 86

# The short demonstration loops over just the first backward search.
for i, frame in enumerate(trace[:86]):
    index = frame['row']
    assert index == (i if i <= 44 else 88-i)
    rows[index]['forward' if i <= 44 else 'reverse'] = frame['byte']
rows[44]['reverse'] = rows[44]['forward']
for name, data in [('bb2.json', rows), ('trace.json', trace)]:
    (base/name).write_text('[\n' + ',\n'.join('  '+json.dumps(row) for row in data) + '\n]\n')
