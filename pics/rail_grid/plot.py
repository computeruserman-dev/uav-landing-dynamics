"""Plot H027 phase extrema and reconstruct total guide reaction from Eq. (14)."""
import csv
import gzip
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

here = Path(__file__).resolve().parent
root = here.parents[1]
data = root/'data/rail_grid'
config = root/'config/rail_pilot/benchmark.json'
g = json.loads(config.read_text())['aircraft']['gravity_m_s2']
with (data/'summary.csv').open() as f:
    rows = {r['mount']:r for r in csv.DictReader(f)}
assert len(rows)==12 and all(r['classification']=='lower' for r in rows.values())
signals = {k:[] for k in rows if k.startswith('C10')}
with gzip.open(data/'early.csv.gz','rt') as f:
    for sample in csv.DictReader(f):
        key = sample['run'].split('_')[0]
        t = 1000*float(sample['elapsed_s'])
        if key in signals and t<=150:
            row = rows[key]
            reaction = (float(row['pad_kg'])*g + float(row['K_N_m'])*float(sample['stroke_m'])
                        + float(row['C_N_s_m'])*float(sample['stroke_rate_m_s']))
            signals[key].append((t,reaction))
for name,file in [('Body','Vera.ttf'),('Bold','VeraBd.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(Path(reportlab.__file__).parent/'fonts'/file)))
ink,slate,teal,copper,blue,rule,sand = map(HexColor,
    ('#142E43','#425F71','#006C70','#B8421C','#305D91','#CCDAE1','#FCEBE2'))
styles = {10:(teal,[]),25:(blue,[5,2]),50:(copper,[1.5,2])}
out = here/'rail_grid.pdf'
c = Canvas(str(out),pagesize=(554,426),invariant=1)
c.setTitle('Landing load, travel and mount reaction | H027 rail simulations')
c.setAuthor('UAV landing dynamics project')
c.setLineJoin(1)


def text(x,y,label,size=8.4,col=ink,bold=False,align='left'):
    c.setFillColor(col)
    c.setFont('Bold' if bold else 'Body',size)
    {'left':c.drawString,'mid':c.drawCentredString,'right':c.drawRightString}[align](x,y,str(label))


def line(pts,col,width=.5,dash=()):
    c.setStrokeColor(col)
    c.setLineWidth(width)
    c.setDash(list(dash))
    p=c.beginPath()
    p.moveTo(*pts[0])
    for xy in pts[1:]:
        p.lineTo(*xy)
    c.drawPath(p)
    c.setDash()


def mark(x,y,z):
    col = styles[z][0]
    c.setFillColor(col)
    if z==10:
        c.circle(x,y,2.8,stroke=0,fill=1)
    elif z==25:
        c.rect(x-2.6,y-2.6,5.2,5.2,stroke=0,fill=1)
    else:
        p=c.beginPath()
        p.moveTo(x,y+3.5)
        p.lineTo(x-3.3,y-2.6)
        p.lineTo(x+3.3,y-2.6)
        p.close()
        c.drawPath(p,stroke=0,fill=1)


def panel(x,y,title,yt,field=None):
    width,height = 210,110
    time = field is None
    X = (lambda t:x+width*t/150) if time else (lambda r:x+width*(r-.1+.025)/.2)
    Y = lambda v:y+height*(v-yt[0])/(yt[-1]-yt[0])
    text(x,y+height+10,title,9.1,ink,True)
    if yt[0]<0:
        c.setFillColor(sand)
        c.rect(x,y,width,Y(0)-y,fill=1,stroke=0)
    for v in yt:
        line([(x,Y(v)),(x+width,Y(v))],slate if v==0 else rule,.7 if v==0 else .4)
        text(x-6,Y(v)-2.8,v,8,slate,align='right')
    line([(x,y+height),(x,y),(x+width,y)],slate)
    for v in ([0,30,60,90,120,150] if time else [.10,.15,.20,.25]):
        line([(X(v),y),(X(v),y-3)],slate)
        text(X(v),y-13,v if time else f'{v:.2f}',8,slate,align='mid')
    text(x+width/2,y-26,'Time from touchdown (ms)' if time else 'Frequency ratio r',
         8.3,ink,align='mid')
    if time:
        for key,signal in signals.items():
            assert len(signal)==601 and all(yt[0]<v<yt[-1] for _,v in signal)
            col,dash=styles[int(key[-2:])]
            line([(X(t),Y(v)) for t,v in signal],col,1.35,dash)
    else:
        for row in rows.values():
            z = round(100*float(row['zeta']))
            value = float(row[field])
            if field=='eta_high':
                value = 100*(1-value)
            assert yt[0]<value<yt[-1]
            mark(X(float(row['r']))+{10:-9,25:0,50:9}[z],Y(value),z)


text(17,403,'Landing load, travel and mount reaction',15,ink,True)
text(17,386,'H027   /   RAIL SIMULATION',8.2,teal,True)
text(164,386,'4.70 kg pad     1.25 Hz input     1.0 m/s descent     Eight nominal phases',8.6,slate)
text(17,364,'Damping ratio',8.5,ink,True)
for x,z in zip([111,213,315],styles):
    col,dash=styles[z]
    mark(x,367,z)
    line([(x+7,367),(x+26,367)],col,1.3,dash)
    text(x+32,364,f'{z/100:.2f}',8.5,col,True)
c.setFillColor(sand)
c.rect(414,362,14,9,fill=1,stroke=0)
text(433,364,'Tension required',8.3,copper,True)
panel(43,222,'A    Minimum peak-load reduction (%)',[12,14,16,18,20],'eta_high')
panel(314,222,'B    Largest pad compression (mm)',[0,5,10,15,20,25],'max_mm')
panel(43,53,'C    Minimum mount reaction (N)',[-75,-50,-25,0,25,50],'min_mount_N')
panel(314,53,'D    Mount reaction at r = 0.10 and 0° (N)',[-75,0,75,150,225,300])
text(16,6,'A–C show separate extrema across phases. A compares C with B at matched phase. D includes pad preload.',8.1,slate)
c.showPage()
c.save()
doc = pypdfium2.PdfDocument(str(out))
img = doc[0].render(scale=600/72).to_pil()
img.save(out.with_suffix('.png'),dpi=(600,600))
src = [Path(__file__),config,data/'summary.csv',data/'early.csv.gz']
meta = dict(sha256={str(p.resolve().relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest()
                    for p in src},pdf_points=[554,426],png_pixels=img.size,dpi=600,
            packages={k:version(k) for k in ('reportlab','pypdfium2','Pillow')},
            processing='A-C phase extrema at categorical r, markers offset by damping. D first 150 ms, all grid nodes.')
(here/'figure.json').write_text(json.dumps(meta,indent=2)+'\n')
