"""Plot archived speed, contact and stiffness contrasts at two-column width."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import sys

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'pics/landing_figures'))
import style

VIOLET = '#654696'
INK, TEAL, GRAY, RED, MUTED = style.INK, style.TEAL, style.GRAY, style.RED, style.MUTED
MM = 25.4
W, H = 181, 132


def load(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def legend(ax, columns, y):
    ax.legend(ncol=columns, loc='upper left', bbox_to_anchor=(0, y), handlelength=1.65)


def axes(fig, x, y, w, h, tag, title):
    ax = fig.add_axes([x/W, y/H, w/W, h/H])
    ax.text(-.005, 1+9.3/h, f'({tag})  {title}', transform=ax.transAxes, va='center',
            fontsize=9.8, fontweight='bold')
    return ax


def velocities(ax, bx, trace, event):
    t = [1000*float(x['elapsed_s']) for x in trace]
    tp, turn, up = [1000*float(event[k]) for k in ('peak_s','valley_s','pad_up_s')]
    assert turn < tp < up and float(event['peak_closing_m_s'])>0
    for a in (ax,bx):
        a.set(xlim=(0,150), xticks=[0,30,60,90,120,150], xlabel='Time after touchdown (ms)')
        a.axvspan(turn, 1000*float(event['next_crest_s']), color='#EEEAF5', lw=0)
        a.axhline(0, color=style.ZERO, lw=.6)
        a.axvline(tp, color=VIOLET, lw=.8, ls=':')
    for key, color, ls, name in [('aircraft_m_s',INK,'--','Airframe'), ('pad_m_s',TEAL,'-','Pad')]:
        ax.plot(t, [float(x[key]) for x in trace], color=color, ls=ls, label=name)
    ax.set(ylim=(-1.15,.29), yticks=[-1,-.75,-.5,-.25,0,.25], ylabel='Upward velocity (m/s)')
    ax.plot(up,0,'o',mfc='white',mec=TEAL,ms=4)
    ax.annotate(f'Pad reverses at {up:.1f} ms', xy=(up,0), xytext=(55,.14), ha='center',
                arrowprops=dict(arrowstyle='-', color=TEAL, lw=.7))
    ax.text(65.5,-1.03, f'Force peak at {tp:.2f} ms', ha='left', color=VIOLET, bbox=dict(fc='white', ec='none', pad=.7))
    legend(ax, 2, 1.17)

    bx.plot(t, [float(x['closing_m_s']) for x in trace], color=VIOLET, label='Pad minus airframe velocity')
    bx.set(ylim=(-.14,.24),yticks=[-.1,0,.1,.2],ylabel='Leg compression rate (m/s)')
    bx.plot(tp,float(event['peak_closing_m_s']),'o',color=VIOLET)
    bx.plot(turn,0,'o',mec=VIOLET,mfc='white',ms=4)
    bx.annotate(f'{turn:.1f} ms', xy=(turn,0), xytext=(52,.055), ha='center',
                arrowprops=dict(arrowstyle='-', color=VIOLET, lw=.7))
    bx.text(128,.102, f"At peak force\n{float(event['peak_closing_m_s']):+.3f} m/s", ha='center', color=VIOLET)
    bx.text(81,.205, 'Recompression', ha='center',color=VIOLET)
    legend(bx,1,1.17)


def controls(ax, pairs):
    ax.axhspan(-.5,.5,color=GRAY,lw=0)
    ax.axhline(0,color=style.ZERO,lw=.6)
    for key,color,marker,ls,name in [
            ('reference',VIOLET,'o','-','Fixed α'),
            ('fixed_product',TEAL,'s','--','Fixed kα'),
            ('restart',INK,'^',':','Restart from B')]:
        rows = [x for x in pairs if x['group']==key]
        if key=='fixed_product':
            rows.extend(x for x in pairs if x['group']=='reference' and x['per_leg_N_m']=='2500')
        rows.sort(key=lambda x:int(x['per_leg_N_m']))
        assert len(rows)==8
        ax.plot([int(x['per_leg_N_m'])/1000 for x in rows],[float(x['peak_pct']) for x in rows],
                color=color, marker=marker, ls=ls, label=name, lw=1.1, ms=4.5 if key=='fixed_product' else 3.7,
                markerfacecolor='none' if key=='fixed_product' else color)
    ax.set(xlim=(1.9,5.1), ylim=(-4.5,6.55), xticks=[2,2.5,3,3.5,4,4.5,5],
           yticks=[-4,-2,0,2,4,6], xlabel='Stiffness per leg, k (kN/m)', ylabel='Whole-landing reduction, G (%)')
    ax.text(4.04,-3.63,'Amplification',color=RED)
    ax.text(2.07,5.23,'Reduction',color=style.BLUE)
    legend(ax,3,1.15)


def counts(ax, pairs):
    rows = [p for p in pairs if p['group'] in ('reference','map')]
    assert len(rows)==360
    for rr in rows:
        assert rr['status']=='complete' and rr['cycle_label']=='lower'
    ax.set(xlim=(-2,5), ylim=(10.4,-.2))
    ax.axis('off')
    for i,text in enumerate(('r','ζ','90°','90.75°','91.5°','92.25°','93°')):
        ax.text(i-1.5,.27,text,ha='center',va='center',fontweight='bold')
    for i,r in enumerate(sorted(set(float(x['r']) for x in rows))):
        ax.text(-1.5,2.29+3*i,f'{r:.2f}',ha='center',va='center')
        for j,z in enumerate(sorted(set(float(x['zeta']) for x in rows))):
            y=.79+3*i+j
            ax.text(-.5,y+.5,f'{z:.2f}',ha='center',va='center')
            for t,ph in enumerate(sorted(set(float(x['phase_deg']) for x in rows))):
                cell = [x for x in rows if (float(x['r']),float(x['zeta']),float(x['phase_deg']))==(r,z,ph)]
                assert len(cell)==8
                higher = [x for x in cell if x['peak_label']=='higher']
                n=len(higher)
                pos=sum(float(x['C_reaction_N'])>0 for x in higher)
                ax.add_patch(Rectangle((t,y),1,1,facecolor='#F6DAC9' if n else '#F2F5F7',ec='white',lw=.7))
                ax.text(t+.5,y+.5,f'{n} ({pos})' if n else '0',ha='center',va='center',
                        color=INK if n else MUTED, fontweight='bold' if n else 'normal')
    for y in [.79,3.79,6.79,9.79]:
        ax.plot([-2,5],[y,y],lw=.6,color=style.ZERO)
    ax.text(-2,-.64,'Amplified out of eight (positive sampled reaction)', color=MUTED)


def main(data, out):
    out.mkdir()
    files = [data/name for name in ('pairs.csv','trace.csv','replay.csv')]
    pairs,trace,replays = map(load,files)
    event, = [x for x in replays if x['history']==trace[0]['history']]
    assert all(x['history']==event['history'] for x in trace)
    style.configure()
    mpl.rcParams.update({'font.size':8.45,'axes.labelsize':8.8,'xtick.labelsize':8.4,
                         'ytick.labelsize':8.4,'legend.fontsize':8.35})
    fig = plt.figure(figsize=(W/MM,H/MM))
    a = axes(fig,15,79,71,40,'a','Both bodies descend at the force peak')
    b = axes(fig,105,79,72,40,'b','The legs compress again before release')
    c = axes(fig,15,12,71,43,'c','Leg stiffness and touchdown state')
    d = axes(fig,99,8.6,80,46.4,'d','Amplification by mount and arrival phase')
    velocities(a,b,trace,event)
    controls(c,pairs)
    counts(d,pairs)
    style.save(fig,out,'reversal')
    plt.close(fig)
    hashes = {f'data/leg_reversal/{path.name}':hashlib.sha256(path.read_bytes()).hexdigest() for path in files}
    for path in (Path(__file__), Path(style.__file__)):
        hashes[str(path.relative_to(ROOT))] = hashlib.sha256(path.read_bytes()).hexdigest()
    (out/'figure.json').write_text(json.dumps(hashes,indent=2)+'\n')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    main(args.data,args.out)
