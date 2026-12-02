from pathlib import Path
import hashlib,json,pdfplumber
T=Path(__file__).resolve().parents[1];P=Path('C:/Users/wuxianzhi/Zotero/storage/TC723PLU/Seifahrt 等 - 2016 - Development and construction of MAROON-X.pdf');OUT=T/'review/maroonx_pdf_readonly';OUT.mkdir(parents=True,exist_ok=True);pages=[]
with pdfplumber.open(P) as pdf:
 for i,p in enumerate(pdf.pages,1):
  text=p.extract_text() or '';pages.append(dict(page=i,text=text));(OUT/f'page_{i:02d}.txt').write_text(text,encoding='utf-8')
  lines=text.splitlines();hits=[]
  for j,line in enumerate(lines):
   if any(w in line.lower() for w in ['pixel','pseudo','f/','pupil','slicer']):hits.append('\n'.join(lines[max(0,j-1):min(len(lines),j+2)]))
  if hits:print('PAGE',i,'\n'+'\n'.join(hits)[:9000])
(OUT/'source_and_pages_v1.json').write_text(json.dumps(dict(source=str(P),sha256=hashlib.sha256(P.read_bytes()).hexdigest(),pages=len(pages),scope='Read-only local PDF extraction; source document unmodified'),ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('PAGES',len(pages))
