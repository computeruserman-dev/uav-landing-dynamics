"""H028. Render the main eight-phase grid and three histories through the first limit."""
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
data = root/'data/rail_travel'
config = root/'config/rail_pilot/benchmark.json'
limit = 1000*json.loads(config.read_text())['trial_mount']['compression_m']
assert limit == 30
with (data/'summary.csv').open() as f:
    grid = {r['mount']:r for r in csv.DictReader(f)}
assert len(grid)==21 and all(r['complete']=='8' or r['censored']=='8' for r in grid.values())
traces = {f'C{r}D50_P000':[] for r in [45,50,60]}
with gzip.open(data/'traces.csv.gz','rt') as f:
    for p in csv.DictReader(f):
        t = 1000*float(p['elapsed_s'])
        if p['run'] in traces and t<=200:
            traces[p['run']].append((t,1000*float(p['s_m']),float(p['F1_N'])))
with (data/'pairs.csv').open() as f:
    pairs = {r['run']:r for r in csv.DictReader(f) if r['run'] in traces}
for name,file in [('Body','Vera.ttf'),('Bold','VeraBd.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(Path(reportlab.__file__).parent/'fonts'/file)))
ink,slate,teal,red,blue,rule,fog,ice,sand = map(HexColor,
    ('#142E43','#425F71','#006B69','#A43E17','#265B91','#C4D2DA','#EDF1F3','#DEF1EF','#FBE8DC'))
out = here/'rail_travel.pdf'
size = (554,478)
c = Canvas(str(out),pagesize=size,invariant=1)
c.setTitle('When does the rail pad reach its compression limit? | H028')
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


def box(x,y,w,h,col):
    c.setFillColor(col)
    c.rect(x,y,w,h,fill=1,stroke=0)


def history(j,key):
    samples = traces[key]
    r = float(pairs[key]['r'])
    stopped = pairs[key]['outcome']=='censored'
    t_end,stroke,force = samples[-1]
    assert abs(t_end-min(200,1000*float(pairs[key]['duration_s'])))<1e-6
    assert (stroke==limit)==stopped
    x0,width,height = 43+j*174,145,73
    X = lambda t:x0+width*t/200
    text(x0,246,f'r = {r:.2f}',10,ink,True)
    result = f'Stop at {t_end:.1f} ms' if stopped else '16 s complete'
    text(x0+width,246,result,8.4,red if stopped else teal,True,'right')
    for idx,y0,yticks,col in [(1,153,[0,10,20,30],teal),(2,54,[0,50,100,150],blue)]:
        Y = lambda v:y0+height*v/yticks[-1]
        if stopped:
            box(X(t_end),y0,X(200)-X(t_end),height,fog)
        for t in [0,50,100,150,200]:
            line([(X(t),y0),(X(t),y0+height)],rule,.35)
            if idx==2:
                text(X(t),y0-13,t,8,slate,align='mid')
        for v in yticks:
            boundary = idx==1 and v==limit
            line([(x0,Y(v)),(x0+width,Y(v))],red if boundary else rule,
                 .8 if boundary else .45,(3,2) if boundary else ())
            text(x0-5,Y(v)-2.8,v,8,red if boundary else slate,align='right')
        line([(x0,y0+height),(x0,y0),(x0+width,y0)],slate)
        assert all(-.4<=p[idx]<=yticks[-1] for p in samples)
        line([(X(p[0]),Y(p[idx])) for p in samples],col,1.35)
        if stopped:
            line([(X(t_end),y0),(X(t_end),y0+height)],red,.9,(2,1.5))
            c.setFillColor(red)
            c.circle(X(t_end),Y(samples[-1][idx]),2.35,fill=1,stroke=0)
        if j==0:
            c.saveState()
            c.translate(13,y0+height/2)
            c.rotate(90)
            text(0,0,'Stroke (mm)' if idx==1 else 'Load (N)',8.4,col,True,'mid')
            c.restoreState()
    caption = ('Three recontacts in 16 s','Loaded after recontact','All four feet clear')[j]
    assert int(pairs[key]['observed_recontacts'])==[3,1,0][j]
    assert not stopped or (force>0)==(j==1)
    text(x0+width/2,132,caption,8.2,slate,True,'mid')


text(17,452,'When does the rail pad reach its compression limit?',14.5,ink,True)
text(17,435,'H028   /   RAIL SIMULATION',8.2,teal,True)
text(165,435,'4.70 kg pad     1.25 Hz input     1.0 m/s descent     30 mm compression limit',8.4,slate)
line([(17,424),(537,424)],rule)
text(17,406,'A    Main grid at eight arrival phases',10,ink,True)
text(537,406,'Frequency ratio r increases as the mount softens',8.3,slate,align='right')
text(13,387,'Damping ratio',8.0,ink,True)
for i,r in enumerate(range(30,61,5)):
    x=78+66*i
    text(x+32,387,f'{r/100:.2f}',8.5,ink,True,'mid')
    for j,z in enumerate([10,25,50]):
        y=363-j*21
        if i==0:
            text(32,y+6,f'{z/100:.2f}',8.8,ink,True,'mid')
        row=grid[f'C{r}D{z}']
        ok=row['complete']=='8'
        box(x,y,63,19,ice if ok else sand)
        value=f"{float(row['max_mm']):.2f}" if ok else 'Stop'
        text(x+31.5,y+6,value,9,teal if ok else red,True,'mid')
box(17,302,11,8,ice)
text(33,303,'Largest stroke (mm) across eight complete runs',8.1,teal,True)
box(305,302,11,8,sand)
text(321,303,'All eight runs reached the limit',8.1,red,True)
line([(17,291),(537,291)],rule)
text(17,273,'B    Pad stroke and simultaneous airframe load',10,ink,True)
text(537,273,'Damping ratio 0.50     Nominal phase 0°',8.3,slate,align='right')
for j,key in enumerate(traces):
    history(j,key)
text(290,26,'Time from first contact (ms)',8.6,ink,True,'mid')
text(17,8,'Dots mark the last computed values. The shaded intervals have no simulated stop response.',8.2,slate)
c.showPage()
c.save()
doc=pypdfium2.PdfDocument(str(out))
img=doc[0].render(scale=600/72).to_pil()
img.save(out.with_suffix('.png'),dpi=(600,600))
sources=[Path(__file__),config,data/'summary.csv',data/'pairs.csv',data/'traces.csv.gz']
meta=dict(sha256={str(p.resolve().relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in sources},pdf_points=size,png_pixels=img.size,dpi=600,
          packages={k:version(k) for k in ('reportlab','pypdfium2','Pillow')},
          processing='A shows the main grid only. B uses every saved node to 200 ms or the first travel limit.')
(here/'figure.json').write_text(json.dumps(meta,indent=2)+'\n')
