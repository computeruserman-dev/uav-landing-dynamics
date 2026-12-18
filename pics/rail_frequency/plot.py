"""H031. Rail transfer and phase ranges of the reduction in peak force."""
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
data=root/'data/rail_frequency'
sources=[Path(__file__)]


def records(relative):
    file=data/relative
    sources.append(file)
    with file.open() as f:
        return list(csv.DictReader(f))


scan=records('additional/transfer.csv')
pairs=records('pairs.csv')
summary=records('summary.csv')
assert (len(scan),len(pairs),len(summary))==(2001,184,24)
freqs=sorted(set(float(r['f_Hz']) for r in summary))
assert len(freqs)==8
for font,file in [('Body','Vera.ttf'),('Bold','VeraBd.ttf')]:
    pdfmetrics.registerFont(TTFont(font,str(Path(reportlab.__file__).parent/'fonts'/file)))
ink,muted,green,rust,blue,rule,mint,sand,white=map(HexColor,
    ('#142E43','#425F71','#006B69','#A43E17','#265B91','#BDCFD8','#DEF1EF','#FBE8DC','#FFFFFF'))
size=(584,480)
out=here/'rail_frequency.pdf'
c=Canvas(str(out),pagesize=size,invariant=1)
c.setTitle('Frequency and phase in a paired landing comparison | H031')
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


def axes(x0,y0,h,top,ticks,fmt):
    X=lambda f:x0+219*(f-.5)/2
    Y=lambda v:y0+h*(v-ticks[0])/(top-ticks[0])
    for v in ticks:
        line(x0-4,Y(v),x0+223,Y(v))
        text(x0-9,Y(v)-2.8,format(v,fmt),7.7,muted,align='right')
    for f in (.5,1,1.5,2,2.5):
        line(X(f),y0,X(f),y0-3,muted)
        text(X(f),y0-13,f'{f:.1f}',7.8,muted,align='mid')
    text(x0+109,y0-26,'Excitation frequency (Hz)',8.1,ink,align='mid')
    return X,Y


def transfer(x0,key,title,ticks,fmt,top,col):
    text(x0-34,399,title,9.4,ink,True)
    X,Y=axes(x0,278,103,top,ticks,fmt)
    points={float(r['f_Hz']):float(r[key]) for r in scan}
    path=c.beginPath()
    path.moveTo(X(.5),Y(points[.5]))
    for f,v in list(points.items())[1:]:
        path.lineTo(X(f),Y(v))
    c.setLineWidth(1.25)
    c.setStrokeColor(col)
    c.drawPath(path,stroke=1,fill=0)
    for f in freqs:
        dot(X(f),Y(points[f]),white,3.3)
        dot(X(f),Y(points[f]),col)
    f=max(points,key=points.get)
    line(X(f)+5,Y(points[f]),X(f)+15,Y(points[f]),col,.7)
    text(X(f)+18,Y(points[f])-2.6,f'{f:.3f} Hz',8,col,True)


def landing(x0,family,title):
    text(x0-34,186,title,9.4,ink,True)
    X,Y=axes(x0,55,118,19.06,[18.65,18.75,18.85,18.95,19.05],'.2f')
    for f in freqs:
        vals={int(r['phase_deg']):float(r['reduction_pct']) for r in pairs
              if r['family']==family and float(r['f_Hz'])==f}
        assert len(vals)==8 and max(vals,key=vals.get)==90 and min(vals,key=vals.get)==270
        x=X(f)
        line(x,Y(vals[270]),x,Y(vals[90]),muted,1.1)
        for d,v in vals.items():
            if d not in (90,270):
                dot(x,Y(v),muted,1.35)
        dot(x,Y(vals[90]),green,2.55)
        rect(x-2.15,Y(vals[270])-2.15,4.3,4.3,rust)
    target=2.5 if family=='M' else 1.125
    for d,col in [(90,green),(270,rust)]:
        v=next(float(r['reduction_pct']) for r in pairs if r['family']==family
               and float(r['f_Hz'])==target and int(r['phase_deg'])==d)
        text(X(target)+(-8 if family=='M' else 9),Y(v)-2.5,f'{v:.2f}',7.9,col,True,
             'right' if family=='M' else 'left')


text(16,455,'Frequency and arrival phase change the peak load reduction',14,ink,True)
text(16,436,'Rail input at 10 m/s with a 1 mm track amplitude. Dots mark the eight frequencies used for landings.',8.5,muted)
line(16,422,568,422)
transfer(51,'speed_mm_s','A    Peak center heave speed (mm/s)',[0,5,10,15,20],'.0f',22,blue)
transfer(339,'pitch_mrad','B    Pitch amplitude (mrad)',[0,.05,.1,.15,.2],'.2f',.21,green)
line(16,236,568,236)
text(16,215,'Peak force reduction relative to the rigid pad (%)',9.6,ink,True)
dot(343,218,green)
text(351,215,'90°',8.3,green,True)
rect(388,216,4.4,4.4,rust)
text(398,215,'270°',8.3,rust,True)
dot(445,218,muted,1.5)
text(451,215,'Other arrival phases',8.2,muted)
landing(51,'M','C    Vertical motion at 7.466 mm/s peak')
landing(339,'R','D    Rail heave and pitch at fixed track input')
text(292,9,'Vertical spans cover eight sampled phases at each frequency. Each landing uses the same 4.70 kg pad and 1 m/s descent.',7.8,muted,align='mid')
c.showPage()
c.save()
doc=pypdfium2.PdfDocument(str(out))
image=doc[0].render(scale=600/72).to_pil()
image.save(out.with_suffix('.png'),dpi=(600,600))
meta=dict(sha256={str(p.resolve().relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
          pdf_points=size,png_pixels=image.size,dpi=600,
          packages={k:version(k) for k in ('reportlab','pypdfium2','Pillow')},
          processing='A and B join the transfer scan. C and D show retained grid reductions across eight phases at each sampled frequency. No interpolation between landing frequencies.')
(here/'figure.json').write_text(json.dumps(meta,indent=2)+'\n')
