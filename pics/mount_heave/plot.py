"""H039. Fixed-input sign changes and initial compressions."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
import numpy as np

root = Path(__file__).resolve().parents[2]
out = Path(sys.argv[1])
out.mkdir()
sources = [Path(__file__)]


def load(name):
    sources.append(root/'data/mount_heave'/name)
    with sources[-1].open() as f:
        return list(csv.DictReader(f))


pairs, trace = load('tables/pairs.csv'), load('trace.csv')
blue, red, ink, gray = '#176787', '#BD471D', '#142C40', '#D6DCE0'
mpl.rcParams.update({'font.family':'DejaVu Sans', 'font.size':10, 'pdf.fonttype':42,
                     'axes.spines.right':False, 'axes.spines.top':False, 'axes.axisbelow':True,
                     'axes.edgecolor':'#85959D', 'axes.labelcolor':ink,
                     'xtick.color':ink,'ytick.color':ink})
fig, panels = plt.subplots(2,2,figsize=(10.3,7.4))
fig.subplots_adjust(left=.081,right=.977,top=.879,bottom=.09,wspace=.25,hspace=.65)
a,b,c,d = panels.flat
for name, label, color, style in [('B','Rigid',ink,'--'),('C10','0.10',red,'-'),
                                  ('C25','0.25',blue,'-'),('C50','0.50','#598337',':')]:
    rows = [r for r in trace if r['case']==name]
    t = [float(r['elapsed_s'])*1000 for r in rows]
    f = [float(r['force_N']) for r in rows]
    a.plot(t,f,style,linewidth=1.75,color=color,label=label)
    if name in ('B','C10'):
        a.plot(t[np.argmax(f)],max(f),'o',color=color,ms=5)
a.set(xlim=(0,180),ylim=(0,71),xticks=range(0,181,30),
      xlabel='Time from each first touch (ms)',ylabel='Total gear force (N)')
a.legend(ncol=4,loc='lower left',bbox_to_anchor=(-.015,1.025),fontsize=9,frameon=False,
         handlelength=1.8,columnspacing=1.4,borderaxespad=0)

points = [p for p in pairs if p['stage']=='map']
x = sorted(set(float(p['r']) for p in points))
y = sorted(set(float(p['zeta']) for p in points))
codes = ['higher','undecided','lower']
colors = [red,gray,blue]
values = np.full((len(y),len(x)),np.nan)
for p in points:
    values[y.index(float(p['zeta'])),x.index(float(p['r']))] = codes.index(p['whole_label'])
assert np.isfinite(values).all()
b.imshow(values,origin='lower',aspect='auto',interpolation='nearest',cmap=ListedColormap(colors),
         extent=(x[0]-.0025,x[-1]+.0025,y[0]-.005,y[-1]+.005),vmin=0,vmax=2)
b.set(xticks=x[::2],yticks=y[::2],xlabel='Frequency ratio r',ylabel='Damping ratio ζ')
b.plot(.25,.10,'o',mec='white',mfc='none',mew=1.4,ms=7)
b.legend(handles=[Patch(color=color,label=label) for color,label in zip(colors,
         ['Higher','Within guard','Lower'])],frameon=False,ncol=3,loc='lower left',
         bbox_to_anchor=(-.015,1.025),borderaxespad=0,fontsize=9,columnspacing=1.4)
for panel,stage,field,caption in [(c,'phase','phase_deg','Nominal arrival phase (°)'),
                                   (d,'damping','zeta','Damping ratio ζ')]:
    rows = [p for p in pairs if p['stage']==stage]
    xs = np.array([float(p[field]) for p in rows])
    ys = np.array([float(p['whole_pct']) for p in rows])
    panel.axhspan(-.5,.5,color=gray,zorder=0)
    panel.axhline(0,color='#687782',lw=.8)
    panel.plot(xs,ys,color=ink,lw=1.1)
    panel.scatter(xs,ys,s=12,c=[colors[codes.index(p['whole_label'])] if
                  p['whole_label']!='undecided' else '#677480' for p in rows],zorder=4)
    panel.set(xlabel=caption,ylabel='Peak force reduction (%)',xlim=(xs.min(),xs.max()))
c.set_xticks([89.5,90,90.5,91,91.5,92,92.5,93,93.5,94])
c.tick_params(axis='x',labelsize=8.5)
c.text(.01,1.055,'r = 0.25   ·   ζ = 0.10   ·   0.93 m/s',transform=c.transAxes,color=ink)
d.text(.01,1.055,'r = 0.25   ·   91.5°   ·   0.93 m/s',transform=d.transAxes,color=ink)
d.set_xticks(np.arange(.10,.161,.01))
for panel,title in zip(panels.flat,['A   First contact at r = 0.25 and 91.5°',
                                   'B   Whole peak at 91.5° and 0.93 m/s',
                                   'C   Arrival phase at fixed damping',
                                   'D   Damping at fixed arrival phase']):
    panel.set_title(title,loc='left',pad=32,fontsize=11.6,fontweight='bold',color=ink)
    if panel is not b:
        panel.grid(axis='y',color='#DCE4EA',lw=.7)
fig.savefig(out/'mount_heave.pdf',metadata={'CreationDate':None})
fig.savefig(out/'mount_heave.png',dpi=600)
plt.close(fig)
info = dict(matplotlib=mpl.__version__,numpy=np.__version__,dpi=600,
            sha256={str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in sources},
            processing='U = 0.93 m/s throughout. A uses 0.25 ms trace samples. B cells are centered '
                       'on sampled r and damping ratios. C and D show positive reduction and negative '
                       'amplification. Gray indicates the 0.5 percentage point guard. Lines join samples.')
(out/'figure.json').write_text(json.dumps(info,indent=2)+'\n')
