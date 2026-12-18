"""H025. Draw only measured grid samples of the computed B0 and C0 histories."""
from pathlib import Path
import csv
import gzip
import hashlib
import json
from importlib.metadata import version
import reportlab
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
import pypdfium2 as pdf

here = Path(__file__).resolve().parent
data = here.parents[1]/'data/rail_pilot'
files = [data/(k+'0.csv.gz') for k in 'BC']
for name,file in [('Body','Vera.ttf'), ('Strong','VeraBd.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(Path(reportlab.__file__).parent/'fonts'/file)))
ink,slate,teal,copper,grid = map(HexColor,('#142E43','#425F71','#006C70','#B8421C','#D5E0E7'))
dest = here/'rail_response.pdf'
c = Canvas(str(dest),pagesize=(530,400),invariant=1)
c.setTitle('Rail pilot | Simulated landing at 1 m/s, nominal phase 0 degrees')
c.setAuthor('UAV landing dynamics project')
c.setLineJoin(1)

def text(x,y,label,size=8.5,col=ink,bold=False,align='left'):
    c.setFillColor(col)
    c.setFont('Strong' if bold else 'Body',size)
    {'left':c.drawString,'mid':c.drawCentredString,'right':c.drawRightString}[align](x,y,str(label))

def legend(x,y,label,col,dash=()):
    c.setStrokeColor(col)
    c.setLineWidth(1.5)
    c.setDash(list(dash))
    c.line(x,y+3,x+18,y+3)
    c.setDash()
    text(x+22,y,label,8.5,col,True)

def panel(x,y,width,height,title,xt,yt,low,high,xlabel):
    X = lambda v: x+width*v/xt[-1]
    Y = lambda v: y+height*(v-low)/(high-low)
    text(x,y+height+12,title,9.5,ink,True)
    c.setLineWidth(.45)
    for v in yt:
        c.setStrokeColor(grid if v else slate)
        c.line(x,Y(v),x+width,Y(v))
        text(x-6,Y(v)-2.7,v,8,slate,align='right')
    c.setStrokeColor(slate)
    c.line(x,y,x+width,y)
    c.line(x,y,x,y+height)
    for v in xt:
        c.line(X(v),y,X(v),y-3)
        text(X(v),y-12,v,8,slate,align='mid')
    text(x+width/2,y-26,xlabel,8.5,slate,align='mid')
    def plot(points,col,dash=()):
        path = c.beginPath()
        for i,(t,v) in enumerate(points):
            assert 0 <= t <= xt[-1]+1e-6 and low <= v <= high
            (path.lineTo if i else path.moveTo)(X(t),Y(v))
        c.setLineWidth(1.25)
        c.setDash(list(dash))
        c.setStrokeColor(col)
        c.drawPath(path)
        c.setDash()
    return plot

def trace(file):
    rows = []
    with gzip.open(file,'rt') as f:
        for row in csv.DictReader(f):
            t = float(row['elapsed_s'])
            if t>1.500001:
                break
            leg = max(0,*[-1000*float(row[f'g{i}_m']) for i in range(1,5)])
            rows.append((t,float(row['F1_N']),1000*float(row['s_m']),leg))
    assert len(rows)==6001
    return rows

b,cases = map(trace,files)
text(15,379,'Landing loads and travel on a vibrating railcar',14,ink,True)
text(15,361,'H025   /   SIMULATION',8,teal,True)
text(136,361,'1.25 Hz base motion     1.0 m/s descent     0° nominal phase     No carrier roll',8.5,slate)
legend(306,334,'B   Rigid',copper,(4,2))
legend(395,334,'C   Passive',teal)
top = panel(43,222,464,100,'A    Total airframe load (N)',[0,.25,.5,.75,1,1.25,1.5],
            [0,40,80,120,160],0,180,'Time from each touchdown (s)')
first = panel(43,49,202,100,'B    Early load (N)',[0,30,60,90,120,150],
              [0,40,80,120,160],0,180,'Time from each touchdown (ms)')
travel = panel(305,49,202,100,'C    Passive mount and gear (mm)',[0,30,60,90,120,150],
               [-5,0,5,10,15,20],-5,20,'Time from C touchdown (ms)')
for rows,color,dash in [(b,copper,(4,2)),(cases,teal,())]:
    top([(r[0],r[1]) for r in rows],color,dash)
    first([(r[0]*1000,r[1]) for r in rows[:601]],color,dash)
legend(306,179,'Pad stroke',teal)
legend(398,179,'Max. leg',ink,(2,2))
travel([(r[0]*1000,r[2]) for r in cases[:601]],teal)
travel([(r[0]*1000,r[3]) for r in cases[:601]],ink,(2,2))
text(15,7,'Panel A shows the first 1.5 s of 16 s. Pad stroke is positive downward from the pad-only equilibrium.',8,slate)
c.showPage()
c.save()
doc = pdf.PdfDocument(str(dest))
img = doc[0].render(scale=600/72).to_pil()
img.save(dest.with_suffix('.png'),dpi=(600,600))
info = dict(source_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files+[Path(__file__)]},
            packages={n:version(n) for n in ['reportlab','pypdfium2','Pillow']},
            pdf_points=[530,400], png_pixels=img.size, dpi=600,
            processing='All output nodes to 1.5 s or 150 ms. Linear segments. No filtering.')
(here/'figure.json').write_text(json.dumps(info,indent=2)+'\n')
