"""Full-width IEEE figures. Read the checked tables without recalculating a landing."""
import csv
import gzip
from pathlib import Path
import sys

import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'pics/landing_figures'))
import plates as st

MOUNTS = {'C20D10': (st.VIOLET,'o','-','#ede5f4'),
          'C25D25': (st.TEAL,'s','--','#d3ede9'),
          'C20D50': (st.GOLD,'^',':','#f5e8ca')}
RAMPS = {0: (st.INK,'--'), .0156: (st.BLUE,':'), .08: (st.RED,'-')}
WIDTH, HEIGHT = 181, 128


def read(name):
    if name.endswith('.gz'):
        with gzip.open(data/name,'rt') as f:
            return list(csv.DictReader(f))
    with (data/'tables'/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


def frame():
    fig = plt.figure(figsize=(WIDTH/25.4,HEIGHT/25.4))
    axes = [fig.add_axes([x,y,.392,.308]) for y in (.572,.110) for x in (.084,.588)]
    return fig,axes


def key(fig,where,handles):
    fig.legend(handles=handles,loc='upper center',bbox_to_anchor=where,ncol=len(handles),
               borderpad=0,handlelength=2,columnspacing=1.4)


def mount_key(fig,where):
    key(fig,where,[Line2D([],[],color=c,marker=mk,ls=ls,label=name,ms=4)
                   for name,(c,mk,ls,_) in MOUNTS.items()])


def staircase(ax,geom):
    rows=[r for r in read('steps') if r['geometry']==geom]
    x=[float(r['capacity_N']) for r in rows]
    assert x==sorted(x) and x[0]==0 and x[-1]<20
    ticks = [640,670,700,730,760] if geom=='linear' else [570,600,630,660,690]
    ax.set(xlim=(0,20),xticks=range(0,21,4),ylim=(ticks[0]-5,ticks[-1]+22),yticks=ticks,
           xlabel='Allowed tension (N)',ylabel='Qualified arrivals per 1,000')
    ax.grid(axis='y',color=st.GRAY,lw=.5)
    for m,(color,marker,ls,_) in MOUNTS.items():
        y=[int(r[m]) for r in rows]
        ax.step(x+[20],y+[y[-1]],where='post',color=color,ls=ls,lw=1.25)
        ax.plot([0,20],[y[0],y[-1]],marker=marker,color=color,ls='none',clip_on=False)
        ax.text(19.7,y[-1]+4,str(y[-1]),color=color,va='bottom',ha='right',weight='bold')
        if m=='C20D10':
            ax.text(1,y[0]-6,str(y[0]),va='top',color=color,weight='bold')
    equal,=[r for r in rows if r['C20D10']==r['C25D25']]
    lead=next(r for r in rows if int(r['C20D10'])>int(r['C25D25']))
    spot=float(equal['capacity_N']),int(equal['C25D25'])
    ax.plot(*spot,marker='o',ms=4.5,mfc='white',mec=st.INK)
    ax.annotate('Tie at %.3f N\nFirst lead at %.3f N' %
                (spot[0],float(lead['capacity_N'])),xy=spot,xytext=(.04,.93),
                textcoords='axes fraction',ha='left',va='top',linespacing=1.15,
                arrowprops=dict(arrowstyle='-',lw=.65,color=st.MUTED,shrinkB=3))


def leaders(ax,geom):
    records = {(int(r['travel_mm']),float(r['capacity_N'])):r for r in read('capacity')
               if r['geometry']==geom}
    widths=[20,21,22,23,24,25,26,27,30]
    forces=[0,1,3,5,10,15,20]
    for i,v in enumerate(widths):
        for j,u in enumerate(forces):
            r=records[v,u]
            m=r['leaders']
            c,s,_,fill=MOUNTS[m]
            ax.add_patch(Rectangle((i-.5,j-.5),1,1,fc=fill,ec='white',lw=.65))
            ax.plot(i-.32,j,marker=s,color=c,ms=3.5)
            ax.text(i+.09,j,r[m],ha='center',va='center',fontsize=8.2)
    ax.set(xlim=(-.5,len(widths)-.5),ylim=(-.5,len(forces)-.5),xticks=range(len(widths)),
           xticklabels=widths,yticks=range(len(forces)),yticklabels=forces,
           ylabel='Allowed tension (N)',xlabel='Downward allowance (mm)')
    ax.tick_params(length=0)
    for edge in ax.spines.values():
        edge.set_visible(False)


def capacity():
    fig,(a,b,c,d)=frame()
    mount_key(fig,(.5,.978))
    for ax,box,geom,letter,suffix,title in [(a,c,'linear','a','c','Linearized feet'),
                                             (b,d,'rotated','b','d','Rotated feet')]:
        st.heading(ax,letter,title,'25 mm down')
        staircase(ax,geom)
        st.heading(box,suffix,'Most qualifications',title)
        leaders(box,geom)
    st.save(fig,out,'capacity')
    plt.close(fig)


def by_ramp(ax):
    st.heading(ax,'a','Matched arrivals','25 mm, no tension')
    records={(r['mount'],float(r['ramp_ms'])):r for r in read('ramps')}
    for i,(m,(col,marker,_,_)) in enumerate(MOUNTS.items()):
        for j,u in enumerate([0,15.6,80]):
            h=int(records[m,u]['eligible'])
            x=j+.26*(i-1)
            ax.bar(x,h,width=.23,color=col)
            ax.text(x,h+24,str(h),va='bottom',ha='center',fontsize=8.35)
            ax.plot(x,72,marker=marker,mfc='white',mec='white',ms=3.6)
    ax.set(xticks=range(3),xticklabels=['0','15.6','80'],ylim=(0,1000),yticks=[0,250,500,750,1000],
           xlabel='Thrust decay (ms)',ylabel='Qualified arrivals per 1,000')
    ax.grid(axis='y',color=st.GRAY,lw=.5)


def series(ax,ah):
    rows=[r for r in read('history.csv.gz') if r['geometry']=='linear'] + read('control_history.csv.gz')
    assert {r['task'] for r in rows}=={'mixed_0590'}
    st.heading(ax,'b','Total foot force','C20D10')
    st.heading(ah,'c','Vertical guide reaction','Same arrival')
    for u,(col,ls) in RAMPS.items():
        series=[r for r in rows if float(r.get('ramp_s',.08))==u]
        t=np.array([float(r['time_s'])*1000 for r in series])
        for panel,field in [(ax,'force_N'),(ah,'reaction_N')]:
            y=np.array([float(r[field]) for r in series])
            panel.plot(t,y,color=col,ls=ls,lw=1.25)
            if panel==ah:
                k=y.argmin()
                ah.plot(t[k],y[k],'o',color=col)
                offset={0:(-3,-11),.0156:(0,5),.08:(0,-11)}[u]
                ah.annotate(('%.2f N'%y[k]).replace('-','−'),(t[k],y[k]),xytext=offset,
                            textcoords='offset points',ha='center',color=col,fontsize=8.2)
    case,=[r for r in read('decomposition') if r['task']=='mixed_0590'
           and r['geometry']=='linear' and float(r['ramp_s'])==.08]
    left,right=(1000*float(case[k]) for k in ('release_s','return_s'))
    ax.axvspan(left,right,facecolor=st.GRAY,zorder=-2)
    ax.text(.55,.89,'80 ms ramp\nAll feet clear',transform=ax.transAxes,ha='left',va='top')
    ax.annotate('',xy=((left+right)/2,120),xytext=(87,145),
                arrowprops=dict(arrowstyle='-',lw=.65,color=st.MUTED))
    ax.set(xlim=(0,160),xticks=range(0,161,40),ylim=(-5,185),yticks=range(0,181,45),
           ylabel='Total force (N)',xlabel='Time from first touch (ms)')
    ah.set(xlim=(105,150),xticks=range(105,151,9),ylim=(-14,41),yticks=[-10,0,10,20,30,40],
           ylabel='Reaction (N)',xlabel='Time from first touch (ms)')
    st.zero(ah)


def split(ax):
    st.heading(ax,'d','Reaction at its minimum','80 ms ramp')
    rows=[r for r in read('decomposition') if r['geometry']=='linear' and float(r['ramp_s'])==.08]
    x=np.array([float(r['weight_N'])+float(r['spring_N'])for r in rows])
    y=np.array([float(r['min_R_N']) for r in rows])
    assert len(x)==79 and np.all(y<x) and np.all(y<0)
    ax.axvspan(0,4,facecolor='#f5e9da',zorder=-2)
    ax.axvline(0,lw=.7,color=st.ZERO)
    ax.scatter(x[x<0],y[x<0],s=10,color=st.VIOLET,edgecolors='white',lw=.25)
    ax.scatter(x[x>=0],y[x>=0],s=11,color=st.RED,marker='^',edgecolors='white',lw=.25)
    ax.text(.045,.9,'Preload + spring < 0\n%d arrivals'%sum(x<0),va='top',transform=ax.transAxes)
    ax.annotate('Negative only with\ndamping included\n%d arrivals'%sum(x>=0),
                xy=(1.85,-2.35),xytext=(-.9,-14),ha='right',va='center',
                arrowprops=dict(arrowstyle='-',lw=.65,color=st.MUTED))
    ax.set(xlim=(-14,4),xticks=range(-12,5,4),ylim=(-18.2,.8),yticks=[-18,-12,-6,0],
           xlabel='Preload + spring (N)',ylabel='Minimum reaction (N)')
    st.zero(ax)


def reaction():
    fig,(a,b,c,d)=frame()
    mount_key(fig,(.28,.978))
    key(fig,(.78,.978),[Line2D([],[],color=col,ls=ls,label=f'{u*1000:g} ms') for u,(col,ls) in RAMPS.items()])
    by_ramp(a)
    series(b,c)
    split(d)
    st.save(fig,out,'reaction')
    plt.close(fig)


if __name__ == '__main__':
    data,out = map(Path,sys.argv[1:])
    out.mkdir()
    st.configure()
    mpl.rcParams.update({'xtick.labelsize':8.25,'ytick.labelsize':8.25,'font.size':8.3,
                         'legend.fontsize':8.55,'axes.titlesize':9.35})
    capacity()
    reaction()
