"""Targeted checks chosen from H038 primary results. Keep repeated points separate."""
import argparse
from sweep import run, input_row
from pathlib import Path


def jobs():
    groups = []
    for i in range(41,50):
        groups.extend(('episode','V',i/100,d) for d in (15,30,45))
    for i in range(81,90):
        groups.extend(('travel','V',i/100,d) for d in
                      (175,180,185,190,195,240,255,270,285,300,305,310,315,320,325,330))
    for f,u in [('M',.95),('V',.8),('V',.9),('V',.93)]:
        angles = set(range(0,360,5))
        if f=='V' and u>=.9:
            angles.update(i/4 for i in range(348,373))
        groups.extend(('phase',f,u,d) for d in sorted(angles))
    # Resolve the local dip and approach the free-motion speed bound.
    for u in (.93,.938):
        groups.extend(('local','V',u,i/20) for i in range(1807,1838))
    groups.append(('late','V',.7,300))
    assert all(input_row(f,u)['status']=='admit' for _,f,u,d in groups)
    return groups


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path)
    parser.add_argument('--workers',type=int,default=4)
    args = parser.parse_args()
    args.out.mkdir()
    run(args.out,args.workers,jobs())
