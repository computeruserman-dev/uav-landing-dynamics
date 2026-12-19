"""F3. Plot the broadband input chain and distinguish it from measured evidence."""
import csv
import json
from pathlib import Path
import hashlib
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'pics/landing_figures'))
import style as st

root = Path(__file__).resolve().parents[2]
data = root/'data/rail_random'
out = Path(sys.argv[1])
out.mkdir()
files = [data/name for name in ('modes.csv','quality.csv','summary.csv')]
files.extend([root/'config/rail_random/design.json', Path(__file__).resolve()])
with files[0].open() as f:
    modes = list(csv.DictReader(f))
with files[1].open() as f:
    quality = list(csv.DictReader(f))
with files[2].open() as f:
    summary = list(csv.DictReader(f))
config = json.loads(files[3].read_text())
colors = ['#18568D','#C15A17','#158574']
labels = ['10 m/s','200 km/h','10 m/s, common band']
plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,
                     'axes.labelcolor':'#203445','axes.titlecolor':'#112F49','pdf.fonttype':42})
st.typography()
fig,axs = plt.subplots(2,2,figsize=(9.5,6.7))
a,b,c,d = axs.flat
for ax,title in zip(axs.flat, ['A   Vertical rail profile','B   Rail to body centre',
                               'C   Centre acceleration','D   Whole-landing peak reduction']):
    ax.set_title(title,loc='left',fontweight='bold',fontsize=11,pad=10)
    ax.grid(axis='y',alpha=.2)
    ax.set_axisbelow(True)
edges = config['spatial_breaks_cpm']
for i, (lo,hi) in enumerate(zip(edges,edges[1:])):
    x = np.geomspace(lo,hi,100)
    a.loglog(x,config['coefficient_mm'][i]*x**-config['exponent'][i],color='#263D50',lw=1.6)
for cap,color,label in zip([.3,.054],colors,labels):
    a.axvline(cap,color=color,ls='--',label=label+' cutoff')
a.legend(frameon=False,fontsize=8)
a.set(xlabel='Spatial frequency (cycles/m)',ylabel='Mean PSD (mm² per cycle/m)')
for speed,cap,color,label in zip(config['speeds_m_s'],[.3,.054],colors,labels):
    part = [u for u in modes if float(u['speed_m_s'])==speed and float(u['cap_cpm'])==cap]
    b.plot([float(z['spatial_cpm'])*speed for z in part],[float(z['gain']) for z in part],
           color=color,label=label,lw=1.7)
b.legend(frameon=False,fontsize=8)
b.set(xlabel='Frequency (Hz)',ylabel='Heave gain (m/m)',xlim=(0,3))
for j, (speed,cap) in enumerate([(10,.3),(config['speeds_m_s'][1],.054),(10,.054)]):
    part = [u for u in quality if float(u['speed_m_s'])==speed and float(u['cap_cpm'])==cap]
    obs = [float(z['sample_acceleration_m_s2'])*1000 for z in part]
    ref = float(part[0]['expected_acceleration_m_s2'])*1000
    c.barh(2-j,ref,color=colors[j],alpha=.35,height=.48)
    c.scatter(obs,np.linspace(1.9-j,2.1-j,3),color=colors[j],s=17)
    c.text(.35 if j!=2 else 2.0,2-j,labels[j],va='center',fontsize=8)
c.set(xlabel='RMS (mm/s²)     •     bars from PSD, dots from 3 profiles',yticks=[],xlim=(0,26))
for i,mount in enumerate(('C20D10','C25D25','C20D50')):
    for j,variant in enumerate(('slow','fast','common')):
        row = next(u for u in summary if u['mount']==mount and u['variant']==variant)
        assert int(row['complete'])==int(row['planned'])==36
        y = 2-i+.19*(1-j)
        d.plot([float(row['min_pct']),float(row['max_pct'])],[y,y],color=colors[j],lw=1.6)
        d.scatter(float(row['median_pct']),y,s=19,color=colors[j])
d.set(yticks=[0,1,2],yticklabels=['C20D50','C25D25','C20D10'],
      xlabel='Range and median (%)    •    36 pairs per line',ylim=(-.5,2.5))
fig.subplots_adjust(left=.095,right=.975,top=.91,bottom=.16,wspace=.31,hspace=.57)
fig.text(.095,.043,'B rigid vs C passive   /   16 s from first contact   /   3 profiles × 4 stations × 3 descent speeds   /   no exclusions',color='#3A5060',fontsize=9)
fig.text(.095,.015,'Synthetic inputs only. The DR-Train channel clock and physical scaling remain unresolved.',fontsize=8,color='#576978')
fig.savefig(out/'rail_random.pdf', metadata={'CreationDate':None})
fig.savefig(out/'rail_random.png',dpi=200)
files.append(Path(st.__file__))
manifest = dict(font=st.FONT, dpi=200, matplotlib=matplotlib.__version__,numpy=np.__version__,
                inputs={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
(out/'figure.json').write_text(json.dumps(manifest,indent=2)+'\n')
