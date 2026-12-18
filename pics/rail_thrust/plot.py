"""H033. Force and acceleration respond differently to thrust duration."""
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
data=root/'data/rail_thrust'
sources=[Path(__file__)]


def records(relative):
    file=data/relative
    sources.append(file)
    with file.open() as f:
        return list(csv.DictReader(f))


rows=records('summary.csv')
ramp=sorted([r for r in rows if r['program']=='touch'],key=lambda r:float(r['scale_ms']))
clock=sorted([r for r in rows if r['program']=='clock' and r['scale_ms']=='0'],key=lambda r:float(r['clock_shift_ms']))
limits=sorted([r for r in records('crossover/timing.csv') if r['base_deg']=='270' and float(r['step_s'])<.00004],
              key=lambda r:float(r['duration_ms']))
assert (len(rows),len(ramp),len(clock),len(limits))==(38,23,5,8)
for font,file in [('Body','Vera.ttf'),('Bold','VeraBd.ttf')]:
    pdfmetrics.registerFont(TTFont(font,str(Path(reportlab.__file__).parent/'fonts'/file)))
ink,muted,green,rust,blue,rule,mint,sand,white=map(HexColor,
    ('#142E43','#425F71','#006B69','#A43E17','#265B91','#BDCFD8','#DEF1EF','#FBE8DC','#FFFFFF'))
size=(604,500)
out=here/'rail_thrust.pdf'
c=Canvas(str(out),pagesize=size,invariant=1)
c.setTitle('Thrust duration and landing loads | H033')
c.setAuthor('UAV landing dynamics project')


def text(x,y,label,size=8.3,color=ink,bold=False,align='left'):
    c.setFillColor(color)
    c.setFont('Bold' if bold else 'Body',size)
    {'left':c.drawString,'mid':c.drawCentredString,'right':c.drawRightString}[align](x,y,str(label))


def line(x1,y1,x2,y2,color=rule,width=.5):
    c.setStrokeColor(color)
    c.setLineWidth(width)
    c.line(x1,y1,x2,y2)


def rect(x,y,w,h,col):
    c.setFillColor(col)
    c.rect(x,y,w,h,fill=1,stroke=0)


def dot(x,y,col,r=2.5):
    c.setFillColor(col)
    c.circle(x,y,r,fill=1,stroke=0)


def panel(x,y,title,subtitle):
    text(x,y,title,10,ink,True)
    text(x,y-15,subtitle,8,muted)


def yaxis(x,y,w,h,lo,hi,ticks,fmt):
    Y=lambda v:y+(v-lo)*h/(hi-lo)
    for v in ticks:
        line(x,Y(v),x+w,Y(v),muted if v==0 else rule,.8 if v==0 else .45)
        text(x-6,Y(v)-2.8,format(v,fmt),7.7,muted,align='right')
    return Y


def series(points,col,shape='circle'):
    for (a,b),(x,y) in zip(points,points[1:]):
        line(a,b,x,y,col,1.25)
    for x,y in points:
        if shape=='circle':
            dot(x,y,col,1.9)
        else:
            rect(x-1.85,y-1.85,3.7,3.7,col)


def dash(x,y,w):
    c.saveState()
    c.setDash(2,2)
    line(x,y,x+w,y,muted,.7)
    c.restoreState()


def top(x0,force):
    if force:
        title='A    Peak force through the gear (N)'
        sub='Longer ramps lowered peak force across the sampled range.'
        col=green
        key='max_C_peak_N'
        lo,hi=120,138
        ticks=[120,124,128,132,136]
    else:
        title='B    Peak upward acceleration (m/s²)'
        sub='The lowest sampled peak occurred at 15.6 ms.'
        col=blue
        key='max_C_az_max_m_s2'
        lo,hi=43,51
        ticks=[43,45,47,49,51]
    panel(x0-32,421,title,sub)
    X=lambda t:x0+233*t/80
    Y=yaxis(x0,280,233,107,lo,hi,ticks,'.0f')
    for d in (0,20,40,60,80):
        text(X(d),267,d,8,muted,align='mid')
    text(x0+116,251,'Linear ramp duration (ms)',8.5,ink,align='mid')
    points=[(X(float(r['scale_ms'])),Y(float(r[key]))) for r in ramp]
    dash(x0,points[0][1],233)
    series(points,col)
    for d in (0,15.6,80):
        row=next(r for r in ramp if float(r['scale_ms'])==d)
        v=float(row[key])
        x,y=X(d),Y(v)
        dot(x,y,col,2.6)
        if d==0:
            text(x+4,y+5,f'{v:.2f}',8,col,True)
        elif d==80:
            text(x-3,y+5,f'{v:.2f}',8,col,True,'right')
        elif force:
            text(x+13,y+6,f'{v:.2f}',8,col,True)
        else:
            text(x+6,y-9,f'{v:.2f}',8,col,True)


def detail():
    panel(17,210,'C    Two acceleration peaks near cutoff (m/s²)','Base phase 270°. Each side uses the first 40 ms of contact.')
    X=lambda v:49+(v-14)*233/3
    Y=yaxis(49,60,233,98,43.4,45.2,[43.5,44,44.5,45],'.1f')
    for d in (14,15,15.6,16,17):
        text(X(d),47,f'{d:g}',8,muted,align='mid')
    text(165,32,'Linear ramp duration (ms)',8.4,ink,align='mid')
    for i,(key,col,name) in enumerate([('before',rust,'Before cutoff'),('after',blue,'After cutoff')]):
        x=61+i*118
        line(x,178,x+11,178,col,1.3)
        if i:
            rect(x+3.5,176,4,4,col)
        else:
            dot(x+5.5,178,col,2.2)
        text(x+16,175,name,8,col,True)
        series([(X(float(r['duration_ms'])),Y(float(r[key+'_m_s2']))) for r in limits],col,
               'square' if i else 'circle')


def shared():
    panel(317,210,'D    Abrupt cutoff on a shared clock','Time is relative to the nominal mean-plane crossing.')
    xs=(344,411,487,561)
    for x,label,unit in zip(xs,['Cutoff','Closing speed','Peak force','Peak accel.'],['ms','m/s','N','m/s²']):
        text(x,172,label,7.8,ink,True,'mid')
        text(x,160,unit,7.8,muted,align='mid')
    line(318,154,587,154)
    for i,r in enumerate(clock):
        y=139-19*i
        if i==2:
            rect(318,y-5,269,17,mint)
        shift=int(r['clock_shift_ms'])
        values=[f'{shift:+d}' if shift else '0',f"{float(r['max_C_closing_m_s']):.4f}",
                f"{float(r['max_C_peak_N']):.2f}",f"{float(r['max_C_az_max_m_s2']):.2f}"]
        for x,v in zip(xs,values):
            text(x,y,v,8.5,green if i==2 else ink,i==2,'mid')
    line(318,56,587,56)
    text(452,35,'Each column uses its own maximum across phases.',8,muted,align='mid')


text(17,474,'Reducing thrust more slowly lowers force but can raise acceleration',13.6,ink,True)
text(17,454,'Passive pad at 1 m/s initial descent. A and B show the highest peak across eight arrival phases for each ramp started at touch.',8.3,muted)
line(17,440,587,440)
top(49,True)
top(349,False)
line(17,232,587,232)
detail()
shared()
text(302,11,'Dashed lines mark immediate cutoff at first touch. Lines connect sampled durations. The 1.25 Hz rail input includes pitch.',8,muted,align='mid')
c.showPage()
c.save()
doc=pypdfium2.PdfDocument(str(out))
image=doc[0].render(scale=600/72).to_pil()
image.save(out.with_suffix('.png'),dpi=(600,600))
meta=dict(sha256={str(p.resolve().relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
          pdf_points=size,png_pixels=image.size,dpi=600,
          packages={k:version(k) for k in ('reportlab','pypdfium2','Pillow')},
          processing='A, B and D use separate phase maxima at 0.125 ms. C uses 0.03125 ms data on each side of the end of the thrust ramp. Lines join samples.')
(here/'figure.json').write_text(json.dumps(meta,indent=2)+'\n')
