"""Check all visible report text and every figure without rebuilding either edition."""
from html.parser import HTMLParser
from pathlib import Path
import base64,re,sys
from PIL import Image
from pypdf import PdfReader
class Body(HTMLParser):
    def __init__(self):
        super().__init__();self.blocks=[];self.i=None;self.ignore=False;self.ims=[];self.ids=set();self.links=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.add(a['id'])
        if tag=='a':self.links.append(a['href'])
        if tag=='img':
            assert a['src'].startswith('data:image/png;base64,') and a['alt']
            self.ims.append(base64.b64decode(a['src'].split(',')[1]))
        if tag=='section':
            self.i=len(self.blocks);self.blocks.append([])
        if tag in ('header','footer','details'):self.ignore=True
    def handle_endtag(self,tag):
        if tag=='section':self.i=None
        if tag in ('header','footer','details'):self.ignore=False
    def handle_data(self,data):
        if self.i is not None and not self.ignore and data.strip():self.blocks[self.i].append(data)
def compact(x):return re.sub(r'\s+','',x)
h=Body();h.feed(Path('report/Study.html').read_text('utf8'))
assert len(h.ids)==16 and all(a[0]=='#' and a[1:] in h.ids for a in h.links)
pdf=PdfReader('report/Study.pdf')
assert len(h.blocks)==len(pdf.pages)==15
pics=sorted(Path('figures').glob('*.png'))
assert len(pics)==len(h.ims)==6
for i,page in enumerate(pdf.pages):
    txt=compact(page.extract_text())
    body=compact(''.join(h.blocks[i]))
    assert body in txt,(i+1,body[:50],txt[:100])
    if 4<=i<=8 or i==11:
        f=pics[i-4 if i<=8 else 5]
        assert f.read_bytes()==h.ims[i-4 if i<=8 else 5]
        a=Image.open(f).convert('RGB')
        assert len(page.images)==1
        b=page.images[0].image.convert('RGB')
        assert a.size==b.size and a.tobytes()==b.tobytes()
    else:assert not len(page.images)
print('PASS 15 pages,',sum(map(len,h.blocks)),'text/table elements, 6 pixel-identical figures and',len(h.links),'HTML links.')

# Numeric content checks on the new printed tables. Repeated first-visit results
# appear only once per model. The HTML detail table duplicates the 12 gap rows.
import csv
def table_rows(block):
    ans=[]
    for row in re.findall('<tr>(.*?)</tr>',block):
        cells=re.findall('<td>(.*?)</td>',row)
        if cells:ans.append(cells)
    return ans
src=Path('report/Study.html').read_text('utf-8')
tables={j:table_rows(src.split('<section id="p%d">'%j)[1].split('</section>')[0]) for j in [12,13,14]}
assert tables[12]==tables[14] and len(tables[14])==12 and len(tables[13])==15
def nums(s):
    return [float(x) for x in re.findall(r'-?\d+\.\d{2}',s)]
def same(values,r,extra=False):
    names=['estimate','cluster_se','lower95','upper95']
    if extra:names+=['lower_family95','upper_family95']
    assert len(names)==len(values) and all(abs(v-float(r[k]))<=.005000001 for v,k in zip(values,names))
from collections import Counter
counts=Counter()
for r in csv.DictReader(open('supplement/results/cap_effects.csv',encoding='utf8')):
    cap=int(r['cap']);key=r['component']
    model=['adjusted','design','person_share'].index(r['specification'])
    l=['Adjusted','Size only','Person shares'][model]
    i=(cap-2)*3+model
    if key=='first':
        row=tables[13][model];assert row[0]==l
        same(nums(' '.join(row[1:])),r)
    elif key=='gap':
        row=tables[14][i];assert row[:2]==[str(cap),l]
        same(nums(' '.join(row[2:])),r,True)
    else:
        row=tables[13][i+3];assert row[:2]==[str(cap),l]
        same(nums(' '.join(row[2:4] if key=='repeat' else row[4:])),r)
    counts[key]+=1
assert counts==dict(first=12,repeat=12,total=12,gap=12)
print('PASS all 48 supplementary rows and 12 simultaneous intervals at printed precision.')

