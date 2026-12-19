"""F5. Plot a six-anchor sensitivity matrix and the four candidate-only corners."""
import argparse
import csv
from pathlib import Path
import sys
from statistics import mean

import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'pics/landing_figures'))
import style as st


def draw(data, out):
    with (data/'envelopes.csv').open(newline='') as f:
        envelopes = list(csv.DictReader(f))
    with (data/'matrix.csv').open(newline='') as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 378 and len(envelopes) == 63
    colors = {'C20D10':'#00786D', 'C25D25':'#36579B', 'C20D50':'#B64817'}
    ink = '#19334A'
    plt.rcParams.update({'text.color': ink, 'axes.labelcolor': ink, 'xtick.color': ink,
                         'ytick.color': ink, 'pdf.fonttype':42, 'font.size':10})
    st.typography()
    fig = plt.figure(figsize=(11.5,6.8))
    fig.text(.055,.93,'Stiffness and aircraft mass change which mounts qualify',
             fontsize=17, weight='bold')
    fig.text(.055,.879,'Three passive mounts   /   Six matched rail inputs   /   1.5 m/s descent   /   16 s from first contact')
    fig.text(.055,.793,'A    Eligible cases out of six', fontsize=12, weight='bold')
    fig.text(.49,.793,'B    Mean peak gear force across the six inputs', fontsize=12, weight='bold')
    labels = ['Reference','1.88 kg','2.82 kg','1,250 N/m','5,000 N/m','α = 1/6 s/m','α = 2/3 s/m',
              'Ramp 15.6 ms','Ramp 80 ms','Roll ±1°, ±2°','Pitch ±1°, ±2°']
    keys = [('', ''),('mass','1.88'),('mass','2.82'),('kg','1250'),('kg','5000'),
            ('alpha',str(1/6)),('alpha',str(2/3)),('ramp','0.0156'),('ramp','0.08'),
            ('roll', None),('pitch', None)]
    ax = fig.add_axes([.19,.222,.23,.482])
    ax.set(xlim=(-.5,2.5),ylim=(10.5,-.5))
    ax.set_xticks(range(3),list(colors))
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(labels)),labels)
    ax.tick_params(length=0,pad=7)
    for s in ax.spines.values():
        s.set_visible(False)
    for i,(factor,level) in enumerate(keys):
        for j,mount in enumerate(colors):
            group = [r for r in envelopes if r['factor']==factor and r['mount']==mount
                     and (level is None or level==r['level'])]
            assert len(group) == (4 if level is None else 1)
            values = {(int(r['complete']),int(r['eligible'])) for r in group}
            assert len(values) == 1
            n,k = values.pop()
            color = '#E6E9EC' if not n else ('#B64817' if k==0 else '#00786D' if k==6 else '#B5DCD8')
            ax.add_patch(plt.Rectangle((j-.49,i-.48),.98,.96,color=color,ec='white'))
            ax.text(j,i,str(k) if n else 'B stop',ha='center',va='center',
                    color='white' if n and k in (0,6) else ink)
    for i,(stiffness,lower) in enumerate([(1250,105),(5000,225)]):
        ax = fig.add_axes([.55+.236*i,.26,.171,.396])
        ax.set_title(f'{stiffness:,} N/m per foot',fontsize=10,weight='bold',pad=18)
        for mount,color in colors.items():
            values = []
            for mass in (1.88,2.82):
                block = [float(r['peak_N']) for r in rows if r['mount']==mount and
                         r['factor']=='kg+mass' and r['level']==f'{stiffness}/{mass}']
                assert len(block)==6
                values.append(mean(block))
            ax.plot([1.88,2.82],values,'o-',c=color,lw=1.8,ms=4,label=mount)
        ax.set(xlim=(1.76,2.94),ylim=(lower,lower+75))
        ax.set_xticks([1.88,2.82])
        ax.set_xlabel('Aircraft mass (kg)',labelpad=7)
        ax.grid(axis='y', color='#DFE6EC')
        for s in ('right','top','left'):
            ax.spines[s].set_visible(False)
        ax.tick_params(length=0,pad=6)
        if not i:
            ax.set_ylabel('Peak force (N)')
    fig.legend(*ax.get_legend_handles_labels(),ncol=3,loc='center',bbox_to_anchor=(.75,.744),
               frameon=False,handlelength=1.5,columnspacing=1.4)
    fig.text(.055,.124,'A   Each angle level gave the same count. A rigid case leg limit withholds all paired comparisons for that input.',size=9)
    fig.text(.055,.081,'B   Each panel has its own force range. Only complete passive histories enter these means, including those with a stopped rigid control.',size=9)
    out.mkdir()
    fig.savefig(out/'factors.pdf',metadata={'CreationDate':None})
    fig.savefig(out/'factors.png',dpi=300)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    draw(args.data,args.out)
