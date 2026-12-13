"""Read-only OOXML -> JSON projection. Original workbook is authoritative for layout and formatting.
Pilot only: use trusted, authorized local files; no network acquisition.
"""
import json, hashlib, re, posixpath, sys
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as E
M='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
R='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):
 p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(x,ensure_ascii=False,allow_nan=False,indent=2)+'\n',encoding='utf-8')
def text(x): return ''.join(t.text or '' for t in x.iter(M+'t'))
def convert(p,dest):
 with ZipFile(p) as z:
  assert z.testzip() is None
  ss=[text(x) for x in E.fromstring(z.read('xl/sharedStrings.xml'))] if 'xl/sharedStrings.xml' in z.namelist() else []
  rel={x.get('Id'):x.get('Target') for x in E.fromstring(z.read('xl/_rels/workbook.xml.rels'))}
  wb=E.fromstring(z.read('xl/workbook.xml')); sha=digest(p); manifest=[]
  for i,s in enumerate(wb.find(M+'sheets'),1):
   name=s.get('name'); target=rel[s.get(R+'id')]; target=target.lstrip('/') if target.startswith('/') else posixpath.normpath(posixpath.join('xl',target)); rt=E.fromstring(z.read(target)); rows=[]; cell_count=0; formulas=0
   for row in rt.findall(M+'sheetData/'+M+'row'):
    cells={}
    for c in row.findall(M+'c'):
     addr=c.get('r'); typ=c.get('t','n'); val=c.findtext(M+'v'); f=c.find(M+'f'); v=None
     if typ=='s': v=ss[int(val)] if val is not None else None
     elif typ=='inlineStr': v=text(c)
     elif typ=='b': v=val=='1' if val is not None else None
     else: v=val
     obj={'type':typ,'value':v}
     if f is not None: obj['formula']=f.text or ''; obj['formula_attributes']=f.attrib; formulas+=1
     if 's' in c.attrib: obj['style_index']=c.get('s')
     cells[addr]=obj;cell_count+=1
    rows.append({'row':int(row.get('r')),'cells':cells})
   fname=f'{i:02d}_{re.sub(r"[^\w.-]","_",name)}.json'; out=dest/fname
   dim=rt.find(M+'dimension'); doc={'source_workbook':p.name,'source_sha256':sha,'sheet':name,'sheet_state':s.get('state','visible'),'dimension':dim.get('ref') if dim is not None else None,'rows':rows}
   dump(out,doc); manifest.append({'sheet':name,'json':fname,'rows':len(rows),'explicit_cells':cell_count,'formulas':formulas,'sha256':digest(out)})
  return {'workbook':p.name,'sha256':sha,'sheets':manifest}
def records(doc):
 rows=doc['rows']; header={re.sub(r'\d+$','',a):c['value'] for a,c in rows[0]['cells'].items() if c['value'] is not None} if rows else {}; assert len(set(header.values()))==len(header), doc['sheet']
 return [{'_row':r['row'],**{k:r['cells'].get(col+str(r['row']),{}).get('value') for col,k in header.items()}} for r in rows[1:]]
if __name__=='__main__':
 p=Path(sys.argv[1]);d=Path(sys.argv[2]);dump(d/'manifest.json',convert(p,d))
