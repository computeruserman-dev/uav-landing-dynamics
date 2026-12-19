"""Render from archived nodes and paired contrasts only."""
import csv
import hashlib
import json
from pathlib import Path
import sys
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'pics/landing_figures'))
import style as st

source,out=map(Path,sys.argv[1:])
out.mkdir()
mpl.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,
                     'axes.edgecolor':'#bac3cc','axes.titlelocation':'left','pdf.fonttype':42})
st.typography()
colors=['#667281','#007099','#bb501d','#058476']
used={}


def read(name):
    path=source/(name+'.csv')
    used[name]=hashlib.sha256(path.read_bytes()).hexdigest()
    with path.open() as f:
        return list(csv.DictReader(f))


def save(fig,name):
    fig.savefig(out/(name+'.pdf'),metadata={'CreationDate':None})
    fig.savefig(out/(name+'.png'),dpi=240)
    plt.close(fig)


tr=read('reference')
runs=read('stationary_runs')+read('moving_runs')
fig,axes=plt.subplots(2,2,figsize=(9,5.5),sharex=True,sharey='row')
fig.subplots_adjust(top=.80,bottom=.19,hspace=.24,wspace=.11,left=.10,right=.97)
fig.text(.04,.94,'F1    Contact force and pad travel',fontsize=15,weight='bold')
fig.text(.04,.89,'One matched arrival   /   1 m/s descent   /   C25D25   /   first 300 ms of 16 s',color='#455767')
for j,group in enumerate(('AD','BC')):
    ax,lower=axes[:,j]
    ax.set_title(['Stationary','Rail motion at 0° nominal phase'][j],weight='bold')
    for k in group:
        row=next(r for r in runs if r['kind']==k and float(r['step_s'])==.00025 and
                 r['run'] in ('V100_A','V100_D_C25D25','V100_B_P000','V100_C25D25_P000'))
        samples=[r for r in tr if r['kind']==k]
        x=[float(r['elapsed_s'])*1000 for r in samples]
        color=colors['ABCD'.index(k)]
        ax.plot(x,[float(r['force_N']) for r in samples],color=color,
                label=f"{k}   {float(row['peak_N']):.2f} N")
        ax.scatter(1000*float(row['peak_s']),float(row['peak_N']),s=20,c=color)
        ax.scatter(1000*float(row['release_s']),0,marker='v',color=color,zorder=3)
        if k in 'CD':
            lower.plot(x,[float(r['stroke_mm']) for r in samples],color=color,
                       label=f"{k}   {1000*float(row['stroke_max_m']):.2f} mm")
            lower.scatter(1000*float(row['stroke_peak_s']),1000*float(row['stroke_max_m']),c=color,s=20)
    for a in ax,lower:
        a.set_xlim(-4,300)
        a.grid(axis='y',alpha=.2)
        a.legend(frameon=False,loc='upper center',fontsize=8)
        a.axvline(0,lw=.8,color='#263443',ls=':')
    lower.set_xlabel('Time from own first contact (ms)')
axes[0,0].set_ylabel('Total gear force (N)')
axes[1,0].set_ylabel('Downward stroke (mm)')
fig.text(.06,.045,'Dotted line   first contact       •   peak       ▼   first full release       A and B have no stroke coordinate.')
save(fig,'reference')

pairs=read('factorial_pairs')
fig,axes=plt.subplots(3,3,figsize=(10,7),sharex=True,sharey='row')
fig.subplots_adjust(top=.82,bottom=.16,hspace=.26,wspace=.12,left=.10,right=.98)
fig.text(.04,.94,'F2    How phase changes the benefit of isolation',fontsize=15,weight='bold')
fig.text(.04,.89,'C25D25 in colour   /   other mounts in grey in the top row   /   8 phases per speed   /   16 s from contact')
for col,speed in enumerate((.5,1.,1.5)):
    rows=[p for p in pairs if p['mount']=='C25D25' and float(p['speed_m_s'])==speed]
    def values(k):
        return np.array([float(r[k]) for r in rows])
    x=values('phase_deg')
    top,mid,bot=axes[:,col]
    top.set_title(f'{speed:.1f} m/s descent',weight='bold')
    baseline=values('G0_N')[0]
    gv=values('Gv_N')
    top.text(.02,.87,f'Static {baseline:.2f}   /   moving {gv.min():.2f}–{gv.max():.2f} N',
             fontsize=8,transform=top.transAxes)
    for p in pairs:
        if float(p['speed_m_s'])==speed and p['mount']!='C25D25':
            top.scatter(float(p['phase_deg']),float(p['I_N']),s=13,
                        facecolors='none' if p['within_step_scale']=='True' else '#cad2d8',
                        edgecolors='#a1aab4',lw=.6,zorder=1)
    top.set_ylim(-.24,.33)
    top.axhline(0,color=colors[0],ls='--')
    top.errorbar(x,values('I_N'),yerr=values('peak_change_sum_N'),fmt='o-',color=colors[1],
                 capsize=3,markersize=4)
    for r in rows:
        if r['within_step_scale']=='True':
            top.scatter(float(r['phase_deg']),float(r['I_N']),facecolor='white',edgecolor=colors[1],zorder=5)
    mid.plot(x,values('C_minus_D_leg_N'),'o-',color=colors[2],ms=4)
    # Draw both series at the true phase, including the zero return differences.
    bars=bot.bar(x,values('B_minus_A_returns'),width=13,color=colors[0])
    np.testing.assert_allclose([b.get_x()+b.get_width()/2 for b in bars],x)
    bot.scatter(x,values('C_minus_D_returns'),s=17,color=colors[3],zorder=3)
    bot.set_yticks([-1,0,1])
    bot.set_xticks(x)
    bot.set_xlabel('Nominal phase (°)')
    for a in (top,mid,bot):
        a.grid(axis='y',alpha=.2)
        a.axhline(0,color='#8a929a',lw=.6,zorder=0)
axes[0,0].set_ylabel('Moving − static gain (N)')
axes[1,0].set_ylabel('Peak foot load, C − D (N)')
axes[2,0].set_ylabel('Change in returns')
fig.text(.06,.065,'Moving gain = static gain + plotted difference. Bars on points sum absolute grid shifts. Open points fall within that scale.')
fig.text(.06,.031,'Returns after full separation   /   green dots  C − D      grey bars  B − A. All 288 comparisons completed.')
save(fig,'phase')
(out/'inputs.json').write_text(json.dumps(dict(matplotlib=mpl.__version__,source=used,
    font=st.FONT,dpi=240,style_sha256=hashlib.sha256(Path(st.__file__).read_bytes()).hexdigest(),
    script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    outputs={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.iterdir())}),indent=2)+'\n')
