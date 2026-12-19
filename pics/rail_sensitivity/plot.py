"""Holdout distributions and conservative 25 mm qualification by planned task."""
from pathlib import Path
import csv
import gzip
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'pics/landing_figures'))
import style as st

data,stats,out=map(Path,sys.argv[1:])
out.mkdir()
with gzip.open(data/'pairs.csv.gz','rt') as f:
    pairs=list(csv.DictReader(f))
with (stats/'summary.csv').open() as f:
    summary=list(csv.DictReader(f))
plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,
                     'axes.spines.left':False,'axes.edgecolor':'#B9C6CC','pdf.fonttype':42})
st.typography()
fig,axs=plt.subplots(2,3,figsize=(10,5.8),gridspec_kw={'width_ratios':[1.03,1,1.23]})
fig.subplots_adjust(left=.105,right=.98,bottom=.22,top=.73,hspace=.62,wspace=.23)
fig.text(.025,.925,'F6    Lower impact does not guarantee an eligible mount',weight='bold',fontsize=15)
fig.text(.025,.867,'Independent synthetic tracks at 10 m/s   /   1,000 planned arrivals per row   /   16 s after contact')
for i,label in enumerate(('Peak reduction (%)','P95 gear force (N)','Eligible / complete / planned')):
    fig.text([.108,.392,.676][i],.786,label,weight='bold',fontsize=10)
for index,stream in enumerate(['fixed','mixed']):
    a,b,c=axs[index]
    for j,(mount,col) in enumerate(zip(['C20D10','C25D25','C20D50'],['#12699b','#148070','#b05722'])):
        y=2-j
        selected=[p for p in pairs if p['task'].startswith(stream+'_') and p['mount']==mount]
        r=next(r for r in summary if r['mount']==mount and int(r['n'])==len(selected) and r['stream']==stream)
        values=[float(p['reduction_pct']) for p in selected if p['status']=='complete']
        v=np.percentile(values,[5,25,50,75,95])
        a.plot(v[[0,4]],[y,y],color=col,lw=1.5)
        a.plot(v[[1,3]],[y,y],color=col,lw=6)
        a.scatter(v[2],y,s=18,color='black',zorder=3)
        b.plot([float(r['p95_N_lo']),float(r['p95_N_hi'])],[y,y],lw=2,color=col)
        b.scatter(float(r['p95_peak_N']),y,c=col,zorder=3)
        c.barh(y,int(r['complete']),height=.4,color='#e4e8ea')
        c.barh(y,int(r['eligible']),height=.4,color=col)
        c.text(28,y,f"{r['eligible']} / {r['complete']} / {len(selected)}",color='white',
               va='center',fontsize=8,weight='bold')
    a.set_yticks([2,1,0],['C20D10','C25D25','C20D50'])
    a.set_xlim(13,24)
    a.set_xticks([14,16,18,20,22,24])
    b.set_xlim(188,222)
    b.axvline(200,ls='--',lw=1,color='#515f69')
    b.set_yticks([])
    c.set_xlim(0,1000)
    c.set_yticks([])
    for ax in (a,b,c):
        ax.set_ylim(-.5,2.5)
        ax.tick_params(axis='y',length=0)
        ax.set_axisbelow(True)
        ax.grid(axis='x',alpha=.18)
    a.set_title(['Track and position only','With aircraft and approach variation'][index],loc='left',fontsize=9)
fig.text(.024,.108,'Left   5th–95th percentiles, quartiles and median on complete pairs.     Centre   95% track-bootstrap intervals and 200 N screen.')
fig.text(.024,.058,'Right   coloured bars meet all example limits. Grey indicates completed pairs outside those limits. Four mixed pairs remain unranked.')
for ext in ['png','pdf']:
    fig.savefig(out/('holdout.'+ext),dpi=240,metadata={'CreationDate':None} if ext=='pdf' else None)
