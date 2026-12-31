"""Export the four cutaway sheets to high-resolution PNGs. Run from the repository root."""
from pathlib import Path
import fitz
out=Path("docs/drawings")
out.mkdir(parents=True,exist_ok=True)
with fitz.open("docs/Cassette-Cutaway.pdf") as doc:
    names=['Cassette-Paper-Path','Cassette-Mirror','Cassette-Motors','Cassette-Panels']
    assert len(doc) == len(names)
    for page,name in zip(doc,names):
        page.get_pixmap(matrix=fitz.Matrix(1.7,1.7)).save(str(out/(name+'.png')))
