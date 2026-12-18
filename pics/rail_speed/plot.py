"""H029. Plot absolute peaks, paired reductions, stroke and signed reaction."""
import csv
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import pypdfium2
import reportlab
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

here=Path(__file__).resolve().parent
root=here.parents[1]
data=root/'data/rail_speed'
with (data/'summary.csv').open() as f:
    grid={(float(r['speed_m_s']),r['mount']):r for r in csv.DictReader(f)}
with (data/'pairs.csv').open() as f:
    pairs=list(csv.DictReader(f))
assert len(grid)==36 and len(pairs)==288 and all(r['complete']=='8' for r in grid.values())
speeds=[.5,1.,1.5]
for name,file in [('Body','Vera.ttf'),('Bold','VeraBd.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(Path(reportlab.__file__).parent/'fonts'/file)))
ink,slate,teal,red,blue,rule,ice,sand,white=map(HexColor,
    ('#142E43','#425F71','#006B69','#A43E17','#265B91','#C4D2DA','#DEF1EF','#FBE8DC','#FFFFFF'))
out=here/'rail_speed.pdf'
size=(568,473)
c=Canvas(str(out),pagesize=size,invariant=1)
c.setTitle('Descent speed, airframe load and guide demand | H029')
c.setAuthor('UAV landing dynamics project')
c.setLineJoin(1)


def text(x,y,label,size=8.4,col=ink,bold=False,align='left'):
    c.setFillColor(col)
    c.setFont('Bold' if bold else 'Body',size)
    {'left':c.drawString,'mid':c.drawCentredString,'right':c.drawRightString}[align](x,y,str(label))


def line(x1,y1,x2,y2,col=rule,width=.5):
    c.setStrokeColor(col)
    c.setLineWidth(width)
    c.line(x1,y1,x2,y2)


def box(x,y,w,h,col):
    c.setFillColor(col)
    c.rect(x,y,w,h,fill=1,stroke=0)


def dot(x,y,color):
    c.setFillColor(color)
    c.circle(x,y,2.6,fill=1,stroke=0)


text(16,447,'Descent speed, airframe load and mount travel',15,ink,True)
text(16,430,'H029   /   RAIL SIMULATION',8.2,teal,True)
text(168,430,'1.25 Hz input      4.70 kg pad      12 mounts      8 nominal phases per speed',8.4,slate)
line(16,420,552,420)
text(16,402,'A    Largest airframe peak (N)',10,ink,True)
text(302,402,'B    Paired peak reduction (%)',10,ink,True)
for x,col,name in [(43,blue,'Rigid B'),(117,teal,'Passive C')]:
    box(x,383,12,8,col)
    text(x+17,384,name,8.3,col,True)
text(302,384,'Minimum to maximum over 96 pairs at each speed',8.3,slate)
base=261
for u in range(0,251,50):
    y=base+.42*u
    text(37,y-2.6,u,8,slate,align='right')
    line(42,y,270,y)
for u in [12,14,16,18,20,22]:
    y=base+10.5*(u-12)
    text(318,y-2.6,u,8,slate,align='right')
    line(323,y,551,y)
for j,v in enumerate(speeds):
    group=[r for r in pairs if float(r['speed_m_s'])==v]
    assert len(group)==96
    for offset,key,col in [(-15,'B_peak_N',blue),(15,'C_peak_N',teal)]:
        x=80+j*76+offset
        value=max(float(r[key]) for r in group)
        box(x-12,base,24,.42*value,col)
        box(x-14,base+.42*value+2,28,10,white)
        text(x,base+.42*value+4,f'{value:.1f}',8.1,col,True,'mid')
    vals=[float(r['reduction_pct']) for r in group]
    x=361+j*76
    y1,y2=[base+10.5*(u-12) for u in (min(vals),max(vals))]
    line(x,y1,x,y2,teal,2)
    for y,m in [(y1,min(vals)),(y2,max(vals))]:
        dot(x,y,teal)
        text(x+6,y-2.7,f'{m:.2f}',8.1,teal,True)
    for center in [80,361]:
        text(center+76*j,base-13,f'{v:.1f}',8.3,ink,True,'mid')
for x in [156,437]:
    text(x,base-26,'Descent speed (m/s)',8.3,ink,align='mid')
line(16,224,552,224)


def matrix(y0,title,field):
    text(16,y0+27,title,9.6,ink,True)
    stroke=field=='max_mm'
    if stroke:
        text(551,y0+27,'Darker cells indicate larger stroke',8.1,slate,align='right')
    else:
        box(378,y0+26,12,8,sand)
        text(395,y0+27,'Negative force requires tension',8.1,red,True)
    text(16,y0+10,'Ratio r',8,ink,True)
    text(16,y0-2,'Damping',8,slate)
    for group,r in enumerate([10,15,20,25]):
        left=63+123*group
        text(left+59,y0+10,f'{r/100:.2f}',8.5,ink,True,'mid')
        line(left,y0+6,left+118,y0+6)
        for i,z in enumerate([10,25,50]):
            x=left+40*i
            text(x+19,y0-3,f'{z/100:.2f}',8,slate,align='mid')
            for j,v in enumerate(speeds):
                y=y0-22-17*j
                row=grid[v,f'C{r}D{z}']
                value=float(row[field])
                if stroke:
                    assert 0<value<30
                    level=int(value/6)
                    bg=HexColor(['#EEF5F9','#D5E9F2','#A2CFE1','#4A819F','#184C72'][level])
                    fg=white if level>=3 else ink
                else:
                    assert (value<0)==(int(row['tension_cases'])>0)
                    bg,fg=(sand,red) if value<0 else (ice,teal)
                box(x,y,38,15.5,bg)
                text(x+19,y+5,f'{value:.1f}'.replace('-','−'),8.1,fg,True,'mid')
    for j,v in enumerate(speeds):
        text(58,y0-17-17*j,f'{v:.1f} m/s',8,ink,True,'right')


matrix(180,'C    Largest pad compression (mm)     /     30 mm limit','max_mm')
matrix(83,'D    Minimum mount reaction including preload (N)','min_observed_R_N')
text(16,9,'A, C and D use separate extrema. Each cell in C and D covers eight phases. B uses matched arrival phases.',8.1,slate)
c.showPage()
c.save()
doc=pypdfium2.PdfDocument(str(out))
img=doc[0].render(scale=600/72).to_pil()
img.save(out.with_suffix('.png'),dpi=(600,600))
src=[Path(__file__),data/'pairs.csv',data/'summary.csv']
metadata=dict(sha256={str(p.resolve().relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in src},
              pdf_points=size,png_pixels=img.size,dpi=600,
              packages={k:version(k) for k in ('reportlab','pypdfium2','Pillow')},
              processing='A independent maxima. B extrema of matched ratios. C and D use phase extrema. Stroke bins every 6 mm.')
(here/'figure.json').write_text(json.dumps(metadata,indent=2)+'\n')
