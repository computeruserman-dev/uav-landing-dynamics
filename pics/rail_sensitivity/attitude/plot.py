"""Draw whole-history, force-peak and selection diagnostics for the mixed stream."""
import csv
from pathlib import Path
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'pics/landing_figures'))
import style as st

source,out=map(Path,sys.argv[1:])
out.mkdir()
with (source/'angles.csv').open() as f:
    rows={(r['model'],r['mount']):r for r in csv.DictReader(f)}
plt.rcParams.update({'font.size':9,'pdf.fonttype':42,'axes.spines.top':False,
                     'axes.spines.right':False,'axes.spines.left':False,
                     'axes.edgecolor':'#bbc5c8','text.color':'#193047',
                     'xtick.color':'#374957','ytick.color':'#193047'})
st.typography()
fig,(a,b)=plt.subplots(1,2,figsize=(9.6,3.65))
fig.subplots_adjust(left=.10,right=.975,top=.73,bottom=.23,wspace=.33)
fig.text(.025,.922,'Sensitivity to the foot geometry',size=14,weight='bold')
cols=['#136c74','#ba5226']
sets=['linear','finite']
labels=['Linearized','Finite rotation']
fig.legend([Line2D([],[],color=c,lw=4) for c in cols],labels,loc='upper right',
           ncol=2,bbox_to_anchor=(.99,.986),frameon=False)
fig.text(.026,.843,'Mixed arrivals   /   1,000 shared inputs per model',color='#516676')
a.set_title('A   Maximum absolute roll or pitch (°)',loc='left',fontsize=10,weight='bold')
b.set_title('B   Tasks meeting all example limits',loc='left',fontsize=10,weight='bold')
for ax,systems in [(a,['B','C20D10','C25D25','C20D50']),(b,['C20D10','C25D25','C20D50'])]:
    for i,k in enumerate(systems):
        for j,m in enumerate(sets):
            r=rows[m,k]
            y=len(systems)-1-i+(.15 if j==0 else -.15)
            if ax==a:
                x=float(r['whole_max_deg'])
                ax.plot([0,x],[y,y],lw=3.5,c=cols[j],solid_capstyle='butt')
                ax.scatter(float(r['peak_max_deg']),y,s=28,facecolor='white',edgecolor=cols[j],zorder=3,lw=1.5)
                ax.text(x+.5,y,f'{x:.1f}',va='center',size=8)
            else:
                ax.barh(y,int(r['complete']),height=.245,color='#e0e7e9')
                ax.barh(y,int(r['eligible']),height=.245,color=cols[j])
                ax.text(20,y,r['eligible']+' / '+r['complete'],weight='bold',size=8,va='center',c='white')
    ax.set_yticks(range(len(systems)),systems[::-1])
    ax.set_ylim(-.5,len(systems)-.5)
    ax.tick_params(axis='y',length=0,pad=6)
    ax.set_axisbelow(True)
    ax.grid(axis='x',color='#e0e7e9',lw=.7)
a.set_xlim(0,27)
b.set_xlim(0,1000)
fig.text(.025,.088,'Circles show angles at peak force. Lines extend to the largest angle during landing. Maxima may come from different tasks.',size=8.3)
fig.text(.025,.038,'Bars show eligible / complete pairs. Grey indicates other complete pairs. Stops and unresolved cases remain outside the bars.',size=8.3)
for ext in ('pdf','png'):
    fig.savefig(out/('attitude.'+ext),dpi=200,metadata={'CreationDate':None} if ext=='pdf' else None)
