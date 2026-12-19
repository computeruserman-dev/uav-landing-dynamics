"""Plot H026 continuous static limits and the pilot-mass clearance from the screen."""
import argparse
import csv
import hashlib
import json
import sys
from math import sqrt
from pathlib import Path
from importlib.metadata import version

import pypdfium2
from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas

here = Path(__file__).resolve().parent
root = here.parents[1]
sys.path.insert(0,str(root/'docs/research/mount_range'))
import screen as s
sys.path.insert(0, str(root / 'pics/landing_figures'))
import reportlab_fonts as fonts

cli = argparse.ArgumentParser(description=__doc__)
cli.add_argument('out', type=Path, nargs='?', help='Fresh output directory (default: beside the script)')
folder = cli.parse_args().out
if folder is None:
    folder = here
else:
    folder.mkdir()

source = root/'data/mount_range/screen.csv'
with source.open() as table:
    rows = [r for r in csv.DictReader(table) if float(r['zeta'])==s.pad['zeta']]
assert len(rows)==51
fonts.register()
ink,slate,teal,copper,rule,mint,sand = map(HexColor,
        ('#142E43','#425F71','#006C70','#B8421C','#CDDAE2','#E1F2EF','#FCEBE2'))
out = folder/'rail_mount_range.pdf'
c = Canvas(str(out),pagesize=(552,310),invariant=1,initialFontName='Body')
c.setTitle('Static range for a linear guided landing pad at 1.25 Hz')
c.setAuthor('UAV landing dynamics project')
c.setLineJoin(1)

def text(x,y,label,size=8.5,color=ink,bold=False,align='left'):
    c.setFillColor(color)
    c.setFont('Bold' if bold else 'Body',size)
    {'left':c.drawString,'mid':c.drawCentredString,'right':c.drawRightString}[align](x,y,str(label))

def path(points,color,width=1,fill=False,dash=()):
    p = c.beginPath()
    p.moveTo(*points[0])
    for pt in points[1:]:
        p.lineTo(*pt)
    c.setStrokeColor(color)
    c.setFillColor(color)
    c.setLineWidth(width)
    c.setDash(list(dash))
    if fill:
        p.close()
    c.drawPath(p,stroke=int(not fill),fill=int(fill))
    c.setDash()

def axes(X,Y,xt,yt,xlabel,fmt):
    for y in yt:
        path([(X(xt[0]),Y(y)),(X(xt[-1]),Y(y))],slate if y==0 else rule,.45)
        text(X(xt[0])-7,Y(y)-3,fmt(y),8,slate,align='right')
    path([(X(xt[0]),Y(yt[-1])),(X(xt[0]),Y(yt[0])),(X(xt[-1]),Y(yt[0]))],slate,.55)
    for x in xt:
        path([(X(x),Y(yt[0])),(X(x),Y(yt[0])-3)],slate,.5)
        text(X(x),Y(yt[0])-14,x,8,slate,align='mid')
    text((X(xt[0])+X(xt[-1]))/2,43,xlabel,8.5,ink,align='mid')

def dot(x,y,ok):
    if ok:
        c.setFillColor(teal)
        c.circle(x,y,2.25,stroke=0,fill=1)
    else:
        for sign in (1,-1):
            path([(x-2,y-2*sign),(x+2,y+2*sign)],copper,1.05)

text(17,287,'How much pad travel remains under the aircraft weight?',13.8,ink,True)
text(17,269,'H026   /   STATIC SCREEN',8,teal,True)
text(151,269,'2.35 kg aircraft     1.25 Hz rail input     30 mm compression from pad-only equilibrium',8.1,slate)
text(42,246,'A    Limiting frequency ratio r',9.5,ink,True)
text(321,246,'B    Remaining compression (mm)',9.5,ink,True)
X = lambda mu: 42+210*(mu-.25)/.75
Y = lambda r: 73+156*r
def boundary(mu):
    return s.omega*sqrt(s.plus/(mu*s.g))

curve = [(X(i/1000),Y(boundary(i/1000))) for i in range(250,1001)]
path(curve+[(X(1),Y(0)),(X(.25),Y(0))],mint,fill=True)
path(curve+[(X(1),Y(1)),(X(.25),Y(1))],sand,fill=True)
axes(X,Y,[.25,.5,.75,1.0],[0,.2,.4,.6,.8,1.0],'Mass ratio (aircraft / moving pad)',lambda y:f'{y:.1f}')
path(curve,ink,1.35)
text(154,200,'At or beyond stop',8.1,copper,True)
text(144,115,'Static clearance',8.1,teal,True)
text(144,104,'remains',8.1,teal,True)
for row in rows:
    dot(X(float(row['mu'])),Y(float(row['r'])),row['screen']=='candidate')

X = lambda r: 321+211*(r-.1)/.6
Y = lambda mm: 73+156*(mm+10)/40
mu0 = s.pad['aircraft_to_pad_mass']
def remaining(r):
    return 1000*(s.plus-mu0*s.g*(r/s.omega)**2)

path([(321,Y(0)),(532,Y(0)),(532,Y(-10)),(321,Y(-10))],sand,fill=True)
axes(X,Y,[.1,.2,.3,.4,.5,.6,.7],[-10,0,10,20,30],'Frequency ratio r (excitation / pad)',str)
path([(X(i/1000),Y(remaining(i/1000))) for i in range(100,701)],ink,1.35)
for row in rows:
    r = float(row['r'])
    if float(row['mu'])==mu0 and r<=.7:
        dot(X(r),Y(float(row['static_compression_left_mm'])),row['screen']=='candidate')
text(530,215,'4.70 kg pad',8.3,slate,True,'right')
path([(X(.25),Y(remaining(.25))-4),(X(.25),178),(363,178)],teal,.75)
text(350,166,'Pilot',8.4,teal,True)
text(350,155,'25.03 mm',8.2,teal)
path([(X(.60)-4,Y(remaining(.60))),(459,Y(remaining(.60))),(452,126)],teal,.75)
text(448,126,'1.37 mm',8.2,teal,True,'right')
text(331,86,'Zero clearance at r = 0.6142',8,copper,True)
dot(20,21,True)
text(28,18,'Candidate',8,teal,True)
dot(103,21,False)
text(111,18,'Excluded',8,copper,True)
text(178,18,'Points show sampled ratios. Neither panel includes the transient landing stroke.',8.1,slate)
c.showPage()
c.save()
doc = pypdfium2.PdfDocument(str(out))
img = doc[0].render(scale=600/72).to_pil()
img.save(out.with_suffix('.png'),dpi=(600,600))
sources=[source,Path(s.__file__),Path(__file__),root/'config/mount_range/grid.json',
         root/s.grid['pilot'],Path(s.carrier.__file__),Path(fonts.__file__)]
info=dict(source_sha256={str(p.resolve().relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest()
                         for p in sources},pdf_points=[552,310],png_pixels=img.size,dpi=600,
          font=fonts.FONT,packages={n:version(n) for n in ('reportlab','pypdfium2','Pillow')},
          processing='Analytic boundaries. One point per mass and frequency ratio at damping ratio 0.25.')
(folder/'figure.json').write_text(json.dumps(info,indent=2)+'\n')
