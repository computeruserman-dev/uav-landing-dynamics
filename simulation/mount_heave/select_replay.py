"""Select all candidate increases and representative lower and stopped controls."""
from pathlib import Path
import sys
from grid import read, write


def select(folder):
    picked = {}
    for name in ('primary','local'):
        folder_in = folder/name
        runs = {r['run']:r for r in read(folder_in/'runs.csv')}
        for p in read(folder_in/'selection.csv'):
            b,c = [runs[p[k]] for k in 'BC']
            s = p['stage']
            r,z,u,d = (float(p[k]) for k in ('r','zeta','speed_m_s','phase_deg'))
            higher = (b['status']==c['status']=='complete' and
                      float(c['peak_N'])/float(b['peak_N'])>1.005)
            control = ((s=='target' and r==.25 and d==91.5 and u==.93)
                       or (s=='damping' and z in (.133,.139,.140,.147,.148))
                       or (s=='phase' and d in (90.4,90.45,92.45,92.5))
                       or (s=='speed' and u in (.905,.91))
                       or (s=='travel' and r in (.255,.26))
                       or (s=='main' and r==.25 and z==.25 and u==.93 and d==270))
            if higher or control:
                for a in (b,c):
                    tag = name+'_'+a['run']
                    picked[tag] = dict(a,run=tag)
    return list(picked.values())


if __name__=='__main__':
    write(Path(sys.argv[2]),select(Path(sys.argv[1])))
