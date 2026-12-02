from pathlib import Path
import fitz,hashlib
ROOT=Path(__file__).resolve().parent
p=ROOT/"sources/Chen2013_1030001.pdf"
d=fitz.open(p)
print("pages",len(d),"sha256",hashlib.sha256(p.read_bytes()).hexdigest())
(ROOT/"sources/Chen2013_extracted.txt").write_text("\n".join("PAGE "+str(i+1)+"\n"+page.get_text() for i,page in enumerate(d)),encoding="utf-8")
for i,page in enumerate(d):
 page.get_pixmap(matrix=fitz.Matrix(1.8,1.8)).save(ROOT/"sources"/f"page_{i+1:02d}.png")
