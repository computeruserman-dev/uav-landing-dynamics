"""H030. Phase maxima, two ways of varying mass and a local travel map."""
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
data=root/'data/rail_mass'
sources=[Path(__file__)]


def records(relative):
    file=data/relative
    sources.append(file)
    with file.open() as f:
        return list(csv.DictReader(f))


def summarize(file):
    return {(float(r['pad_kg']),r['reference_mount']):r for r in records(file)}


main=summarize('summary.csv')
fixed=summarize('fixed/summary.csv')
boundary={(round(100*float(r['pad_kg'])),int(r['phase_deg'])):r for r in records('mass_checks.csv')}
assert (len(main),len(fixed),len(boundary))==(36,18,64)
assert all(r['verified']=='True' for r in boundary.values())
for font,file in [('Body','Vera.ttf'),('Bold','VeraBd.ttf')]:
    pdfmetrics.registerFont(TTFont(font,str(Path(reportlab.__file__).parent/'fonts'/file)))
ink,muted,green,rust,blue,rule,mint,sand,white=map(HexColor,
    ('#142E43','#425F71','#006B69','#A43E17','#265B91','#BDCFD8','#DEF1EF','#FBE8DC','#FFFFFF'))
masses=[2.35,4.70,9.40]
size=(576,475)
out=here/'rail_mass.pdf'
c=Canvas(str(out),pagesize=size,invariant=1)
c.setTitle('Pad mass, peak load and available travel | H030')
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


def marker(x,y,matched):
    if matched:
        c.setFillColor(green)
        c.circle(x,y,3,fill=1,stroke=0)
    else:
        rect(x-2.7,y-2.7,5.4,5.4,blue)


def stroke_table():
    text(16,404,'A    Largest pad compression across eight phases (mm)',10,ink,True)
    text(559,404,'Retuned spring and damper',8.2,muted,True,'right')
    text(16,384,'Ratio r',8.3,ink,True)
    text(16,370,'Damping',8.1,muted)
    for group,r in enumerate([10,15,20,25]):
        start=65+124.5*group
        text(start+59,384,f'{r/100:.2f}',8.8,ink,True,'mid')
        line(start,380,start+118,380)
        for j,z in enumerate([10,25,50]):
            x=start+40*j
            text(x+19,370,f'{z/100:.2f}',8.2,muted,align='mid')
            for i,m in enumerate(masses):
                y=347-19*i
                row=main[m,f'C{r}D{z}']
                if row['complete']=='8':
                    v=float(row['max_mm'])
                    shade=int(v/6)
                    color=HexColor(['#EDF4F8','#D8EAF3','#9BCBDE','#497FA0','#1F507B'][shade])
                    label=f'{v:.1f}'
                    fg=white if shade>=3 else ink
                else:
                    assert row['censored']=='8' and not row['max_mm']
                    color,fg,label=sand,rust,'Stop'
                rect(x,y,38,17,color)
                text(x+19,y+5.3,label,8.6,fg,True,'mid')
    for i,m in enumerate(masses):
        text(57,352.3-i*19,f'{m:.2f} kg',8.5,ink,True,'right')
    text(16,295,'Darker blue indicates more compression. Stop means all eight phases reached the 30 mm limit.',8.2,muted)


def panel(y0,title,ticks,field):
    x0,width,h=46,202,61
    Y=lambda v:y0+h*(v-ticks[0])/(ticks[-1]-ticks[0])
    text(16,y0+h+10,title,8.9,ink,True)
    for v in ticks:
        line(x0,Y(v),x0+width,Y(v))
        text(x0-5,Y(v)-2.7,v,7.8,muted,align='right')
    for j,m in enumerate(masses):
        x=x0+34+67*j
        v,w=[float(g[m,'C15D25'][field]) for g in (main,fixed)]
        assert min(ticks)<=v<=max(ticks) and min(ticks)<=w<=max(ticks)
        if j==1:
            assert abs(v-w)<1e-9
        line(x-4,Y(v),x+4,Y(w),muted,.8)
        marker(x-4,Y(v),True)
        marker(x+4,Y(w),False)
        text(x,y0-12,f'{m:.2f}',8.2,ink,True,'mid')


def map_limits():
    text(276,264,'C    Phase sensitivity near the stop',10,ink,True)
    text(276,248,'Retuned at r = 0.25 and damping ratio 0.10',8.4,muted)
    text(276,231,'Pad (kg)',8,ink,True)
    text(437,231,'Nominal arrival phase (degrees)',8,ink,True,'mid')
    for j,d in enumerate(range(0,360,45)):
        text(330+30*j,216,str(d),8.1,muted,align='mid')
    for i,m in enumerate(range(243,251)):
        y=193-18*i
        text(308,y+5.2,f'{m/100:.2f}',8.3,ink,True,'right')
        for j,d in enumerate(range(0,360,45)):
            x=316+30*j
            value=boundary[m,d]
            stopped=value['outcome']=='censored'
            assert stopped or value['outcome']=='complete'
            gap=1000*float(value['early_clearance_mm'])
            assert stopped or gap>=1
            rect(x,y,28,16,sand if stopped else mint)
            text(x+14,y+5,'×' if stopped else f'{gap:.0f}',9 if stopped else 8,
                 rust if stopped else green,True,'mid')
    rect(276,49,12,10,sand)
    text(282,50.5,'×',9,rust,True,'mid')
    text(292,50,'Limit reached',8.1,rust,True)
    rect(380,49,12,10,mint)
    text(397,50,'Remaining travel (µm)',8.1,green,True)


text(16,448,'Pad mass, peak load and available travel',15.4,ink,True)
text(16,431,'H030   /   RAIL SIMULATION',8.2,green,True)
text(167,431,'2.35 kg aircraft      1.25 Hz input      1.0 m/s descent      30 mm compression limit',8.3,muted)
line(16,421,559,421)
stroke_table()
line(16,284,559,284)
text(16,264,'B    Changing the pad mass',10,ink,True)
text(16,248,'Reference at 4.70 kg, r = 0.15, damping ratio 0.25',8.2,muted)
marker(21,233,True)
text(29,230,'Retuned',8.1,green,True)
marker(101,233,False)
text(109,230,'Fixed spring and damper',8.1,blue,True)
panel(140,'Largest airframe peak (N)',[110,125,140,155],'worst_N')
panel(41,'Largest compression (mm)',[0,6,12,18],'max_mm')
text(146,16,'Pad mass (kg)',8.3,ink,align='mid')
line(262,18,262,269)
map_limits()
text(276,31,'Clearance uses the first-period stroke maximum',8,muted)
text(276,19,'at 0.125 ms. The two full grids confirm the stop flags.',8,muted)
c.showPage()
c.save()
doc=pypdfium2.PdfDocument(str(out))
image=doc[0].render(scale=600/72).to_pil()
image.save(out.with_suffix('.png'),dpi=(600,600))
meta=dict(sha256={str(p.resolve().relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
          pdf_points=size,png_pixels=image.size,dpi=600,
          packages={k:version(k) for k in ('reportlab','pypdfium2','Pillow')},
          processing='A uses 6 mm bins. B shows phase extrema at categorical mass values, with horizontally offset symbols. C shows stops or first-period clearances in micrometres.')
(here/'figure.json').write_text(json.dumps(meta,indent=2)+'\n')
