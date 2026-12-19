"""H038. Compare paired peaks and display sampled travel stops separately."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys

import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / 'pics/landing_figures'))
import style as st

sources = [Path(__file__), Path(st.__file__)]
out = Path(sys.argv[1])
out.mkdir()


def load(name):
    sources.append(root/'data/heave_speed'/name)
    with sources[-1].open() as f:
        return list(csv.DictReader(f))


main, extra = load('pairs.csv'), load('additional.csv')
blue, orange, ink = '#006689', '#B44D12', '#142D3F'
st.typography()
mpl.rcParams.update({'font.size':10,
                     'axes.spines.right':False, 'axes.spines.top':False, 'axes.axisbelow':True,
                     'axes.edgecolor':'#85959D', 'axes.labelcolor':ink,
                     'xtick.color':ink,'ytick.color':ink})
fig, ax = plt.subplots(2,2,figsize=(10.1,7.1))
fig.subplots_adjust(left=.085,right=.975,top=.875,bottom=.093,hspace=.67,wspace=.26)
a,b,c,d = ax.flat


def line(panel, rows, field, label, second=False, small=False):
    panel.plot([float(r['phase_deg']) for r in rows], [float(r[field]) for r in rows],
               's--' if second else 'o-', color=orange if second else blue,
               ms=3.0 if small else 4.3, lw=1.55, label=label)


def select(rows, stage, f, speed):
    return [r for r in rows if r['stage']==stage and r['family']==f and float(r['speed_m_s'])==speed]


for second, (f, name) in enumerate([('M','0.125 Hz'),('V','1.25 Hz')]):
    line(a,select(main,'main',f,.8),'whole_pct',name,second)
v = select(main,'main','V',.8)
line(b,v,'B_first_N','First impact')
line(b,v,'B_peak_N','Whole landing',True)
colors = {'complete':'#8AC8BE','B':'#2F629E','C':'#D16A1D','both':'#542763'}
for i,u in enumerate([.8,.9,.93]):
    pts = select(main,'main','V',u)
    for r in pts:
        c.scatter(float(r['phase_deg']),i,marker='s',s=95,color=colors[r['status']])
c.set_yticks([0,1,2],['0.80','0.90','0.93'])
c.set_ylim(-.5,2.5)
handles = [Line2D([],[],marker='s',lw=0,color=color,ms=8,label=label)
           for color,label in zip(colors.values(),['Complete','B stop','C stop','Both'])]
for i, speed in enumerate([.93,.938]):
    line(d,select(extra,'local','V',speed),'whole_pct',f'{speed:.3f} m/s',i,True)
d.set_xticks(np.arange(90.4,91.81,.2))
d.tick_params(axis='x',labelsize=9)
titles = ['A   Force reduction at 0.80 m/s','B   Rigid peaks at 1.25 Hz and 0.80 m/s',
          'C   Travel limits at 1.25 Hz','D   Local phase sensitivity at 1.25 Hz']
labels = ['Peak force reduction (%)','Total gear force (N)','Peak base speed (m/s)','Peak force reduction (%)']
for panel,title,label in zip(ax.flat,titles,labels):
    panel.set_title(title,loc='left',fontsize=11.5,fontweight='bold',color=ink,pad=30)
    panel.set_ylabel(label)
    panel.set_xlabel('Nominal arrival phase (°)')
    if panel is not d:
        panel.set_xlim(-11,356)
        panel.set_xticks(range(0,346,45))
    if panel is not c:
        panel.grid(axis='y',lw=.7,color='#D8E1E6')
    panel.legend(loc='lower left',bbox_to_anchor=(-.02,1.015),frameon=False,
                 ncol=4 if panel is c else 2,fontsize=9,columnspacing=1.15,
                 borderaxespad=0,handlelength=1 if panel is c else 2.2,
                 **({'handles':handles} if panel is c else {}))
fig.savefig(out/'heave_speed.pdf',metadata={'CreationDate':None})
fig.savefig(out/'heave_speed.png',dpi=600)
plt.close(fig)
focus = load('focus/approach.csv')
zoom = select(extra,'focus','V',.938)
x = [float(r['phase_deg']) for r in focus]
assert x == [float(r['phase_deg']) for r in zoom]
fig, (a,b) = plt.subplots(1,2,figsize=(9.5,3.55),layout='constrained')
a.plot(x,[float(r['C_surface_deg']) for r in focus],'o-',color=blue,ms=4)
b.plot(x,[float(r['whole_pct']) for r in zoom],'o-',color=orange,ms=4)
for ax, title, ylabel in [(a,'A   Passive surface at first touch','Actual surface phase (°)'),
                          (b,'B   Paired load response','Peak force reduction (%)')]:
    ax.axvline(x[8],lw=1,ls=':',color=ink)
    ax.set_title(title,loc='left',color=ink,weight='bold',fontsize=11.5,pad=12)
    ax.set_ylabel(ylabel)
    ax.set_xlabel('Nominal base phase (°)')
    ax.set_xticks([90.44,90.46,90.48,90.50])
    ax.grid(axis='y',lw=.7,color='#D8E1E6')
fig.savefig(out/'approach.pdf',metadata={'CreationDate':None})
fig.savefig(out/'approach.png',dpi=600)
plt.close(fig)
meta = dict(matplotlib=mpl.__version__,numpy=np.__version__,dpi=600,font=st.FONT,
            sha256={str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in sources},
            processing='A–C use the 15 degree grid. D uses local 0.05 degree probes. Approach uses 18 inverse-map phases. Lines join samples.')
(out/'figure.json').write_text(json.dumps(meta,indent=2)+'\n')
