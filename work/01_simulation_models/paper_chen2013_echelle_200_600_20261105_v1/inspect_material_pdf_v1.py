from pathlib import Path
import pymupdf,hashlib
root=Path(__file__).resolve().parent/"sources"
p=root/"Corning_Code9575_CaF2_2014.pdf"
d=pymupdf.open(p)
print("pages",len(d),"sha256",hashlib.sha256(p.read_bytes()).hexdigest())
(root/"Corning2014_extracted.txt").write_text("\n".join("PAGE "+str(i+1)+"\n"+page.get_text() for i,page in enumerate(d)),encoding="utf-8")
for i,page in enumerate(d):page.get_pixmap(matrix=pymupdf.Matrix(2,2)).save(root/f"Corning2014_page_{i+1:02d}.png")
