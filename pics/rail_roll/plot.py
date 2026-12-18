"""H032. First foot, largest leg force and full separation under prescribed roll."""
import gzip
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
data=root/'data/rail_roll'
sources=[Path(__file__)]


def records(relative):
    file=data/relative
    sources.append(file)
    with file.open() as f:
        return list(csv.DictReader(f))


pairs=records('pairs.csv')
traces=data/'traces.csv.gz'
sources.append(traces)
with gzip.open(traces,'rt') as f:
    samples=[r for r in csv.DictReader(f) if r['run'] in ('C_P315_A0000_F000_R000','C_P315_A0500_F065_R000')
             and .245<=float(r['elapsed_s'])<=.251]
assert len(pairs)==216 and len(samples)==98
for font,file in [('Body','Vera.ttf'),('Bold','VeraBd.ttf')]:
    pdfmetrics.registerFont(TTFont(font,str(Path(reportlab.__file__).parent/'fonts'/file)))
ink,muted,green,rust,blue,rule,mint,sand,white=map(HexColor,
    ('#142E43','#425F71','#006B69','#A43E17','#265B91','#BDCFD8','#DEF1EF','#FBE8DC','#FFFFFF'))
size=(604,500)
out=here/'rail_roll.pdf'
c=Canvas(str(out),pagesize=size,invariant=1)
c.setTitle('Prescribed roll and passive landing pad contact | H032')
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


def marker(x,y,hz):
    if hz==.65:
        dot(x,y,blue,2.6)
    else:
        rect(x-2.3,y-2.3,4.6,4.6,rust)


def key(x,y):
    for i,f in enumerate([.65,1.25]):
        marker(x+i*71,y,f)
        text(x+7+i*71,y-2.7,f'{f:.2f} Hz',8.1,ink)


def panel(x,y,title,subtitle):
    text(x,y,title,10,ink,True)
    text(x,y-15,subtitle,8,muted)


def yaxis(x,y,w,h,lo,hi,ticks,fmt):
    Y=lambda v:y+(v-lo)*h/(hi-lo)
    for v in ticks:
        line(x,Y(v),x+w,Y(v),muted if v==0 else rule,.8 if v==0 else .45)
        text(x-6,Y(v)-2.8,format(v,fmt),7.7,muted,align='right')
    return Y


def first():
    panel(17,422,'A    Which foot touches first?', 'Roll at 0.65 Hz. Rows give roll phase, columns give base phase.')
    primary={(int(r['roll_deg']),int(r['base_deg'])):r for r in pairs
             if r['roll_mrad']=='0.5' and r['roll_Hz']=='0.65'}
    for i,psi in enumerate((0,90,180,270)):
        y=349-i*21
        text(43,y+6,f'{psi}°',8,muted,align='right')
        for j,d in enumerate(range(0,360,45)):
            x=48+j*30
            if not i:
                text(x+14,375,f'{d}°',7.8,muted,align='mid')
            r=primary[psi,d]
            foot=r['C_first_feet']
            lost=r['C_recontacts']=='2'
            rect(x,y,28,19,sand if lost else mint if len(foot)>1 else HexColor('#EDF2F6'))
            text(x+14,y+6,'+'.join(foot),8.2,rust if lost else green if len(foot)>1 else ink,True,'mid')
    rect(18,262,8,8,mint)
    text(31,263,'Grouped first strike',8,green)
    rect(145,262,8,8,sand)
    text(158,263,'Two returns instead of three',8,rust)


def force():
    panel(317,422,'B    Increase in the largest leg peak (mN)','Maximum across eight base phases relative to zero roll.')
    key(378,385)
    Y=yaxis(350,286,232,85,0,32,[0,10,20,30],'.0f')
    for i,psi in enumerate((0,90)):
        x=406+i*115
        for j,f in enumerate((.65,1.25)):
            vals=[1000*float(r['C_delta4_leg_N']) for r in pairs if r['roll_mrad']=='0.5'
                  and float(r['roll_Hz'])==f and int(r['roll_deg'])%180==psi]
            assert len(vals)==16
            v=max(vals)
            mid=x-17+j*34
            rect(mid-10,Y(0),20,Y(v)-Y(0),blue if j==0 else rust)
            text(mid,Y(v)+4,f'{v:.1f}',8.2,ink,True,'mid')
        text(x,271,'0° / 180°' if not i else '90° / 270°',8.5,ink,True,'mid')
        text(x,259,'Peak tilt' if not i else 'Peak roll rate',8,muted,align='mid')


def gap():
    panel(17,222,'C    Minimum of the four foot gaps (µm)','At 315° base phase, positive values mean all feet are clear.')
    X=lambda t:48+(t-245)*234/6
    Y=yaxis(48,66,234,105,-80,40,[-80,-40,0,40],'.0f')
    for i,t in enumerate(range(245,252)):
        text(X(t),53,str(t),7.8,muted,align='mid')
    text(165,38,'Time after first touch (ms)',8.4,ink,align='mid')
    for i,col in enumerate([green,rust]):
        select='A0500' if i else 'A0000'
        x=28+99*i
        line(x,187,x+12,187,col,1.6)
        text(x+17,184,'0.50 mrad at 0.65 Hz' if i else 'Zero roll',8,col,True)
        path=c.beginPath()
        for j,r in enumerate(r for r in samples if select in r['run']):
            t=1000*float(r['elapsed_s'])
            v=1e6*min(float(r[f'gap{k}_m']) for k in range(1,5))
            (path.lineTo if j else path.moveTo)(X(t),Y(v))
        c.setLineWidth(1.5)
        c.setStrokeColor(col)
        c.drawPath(path,stroke=1,fill=0)


def boundary():
    panel(317,222,'D    Peak of the minimum foot gap (µm)','At 315° base phase the sign changes from 0.46 to 0.47 mrad.')
    key(378,187)
    Y=yaxis(350,66,232,105,-1.3,1.1,[-1,-.5,0,.5,1],'.1f')
    for i,amp in enumerate((.45,.46,.47,.48)):
        x=379+58*i
        text(x,53,f'{amp:.2f}',8,muted,align='mid')
        for j,f in enumerate((.65,1.25)):
            r,=[r for r in pairs if r['stage']=='local' and r['roll_deg']=='0'
                and float(r['roll_mrad'])==amp and float(r['roll_Hz'])==f]
            v=float(r['gap_um'])
            marker(x-4+j*8,Y(v),f)
    text(465,38,'Peak roll amplitude (mrad)',8.4,ink,align='mid')


text(17,474,'Roll changes which feet touch and when the aircraft lifts off',14,ink,True)
text(17,455,'Passive pad at 1 m/s descent with 1.25 Hz rail heave and pitch. Panels A and B use 0.50 mrad peak roll.',8.8,muted)
line(17,441,587,441)
line(17,245,587,245)
first()
force()
gap()
boundary()
text(302,13,'C and D use 0° roll phase. D samples 230–270 ms after first touch. The two symbols are offset horizontally for visibility.',7.9,muted,align='mid')
c.showPage()
c.save()
doc=pypdfium2.PdfDocument(str(out))
image=doc[0].render(scale=600/72).to_pil()
image.save(out.with_suffix('.png'),dpi=(600,600))
meta=dict(sha256={str(p.resolve().relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
          pdf_points=size,png_pixels=image.size,dpi=600,
          packages={k:version(k) for k in ('reportlab','pypdfium2','Pillow')},
          processing='A uses the 10 ns grouping rule. B shows the largest paired increase over nominal phases. C joins 0.125 ms samples. D shows 0.03125 ms extrema with paired symbols offset horizontally.')
(here/'figure.json').write_text(json.dumps(meta,indent=2)+'\n')
