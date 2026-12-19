"""Controlled finite-rotation contact geometry with the original diagonal inertias."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import math
from pathlib import Path
import sys
import tempfile

import instrument
import sample as s


def geometry(source):
    # Patch a temporary build only. X,Z result from Ry(theta) Rx(phi), down positive.
    changes=[
        ('double amp=a*abs(theta)+b*abs(phi),bound=0,acc=0,stroke=0;', '''
        double X[4], Zfoot[4], arm=0, amp=0,bound=0,acc=0,stroke=0;
        for(int i=0;i<4;++i){
            double u=y[i]*sin(phi)+h*cos(phi);
            X[i]=x[i]*cos(theta)+u*sin(theta);
            Zfoot[i]=u*cos(theta)-x[i]*sin(theta);
            arm=max(arm,abs(X[i]));
            amp=max(amp,abs(h-Zfoot[i]));
        }'''),
        ('abs(z-s)+a*abs(p)','abs(z-s)+arm*abs(p)'),
        ('q.s.v-a*abs(q.p.v)','q.s.v-arm*abs(q.p.v)'),
        ('+x[i]*(theta-q.p.x)-y[i]*phi','+(h-Zfoot[i])-X[i]*q.p.x'),
        ('double gap=q.gap[j]=u[0]-h-z.x+u[3]+x[j]*(u[2]-th.x)-y[j]*u[1];', '''
            double sp=sin(u[1]), cp=cos(u[1]), st=sin(u[2]), ct=cos(u[2]);
            double U=y[j]*sp+h*cp;
            double X=x[j]*ct+U*st, Zfoot=U*ct-x[j]*st;
            double dPhi=-(y[j]*cp-h*sp)*(ct+th.x*st);
            double dTheta=X-th.x*Zfoot;
            double gap=q.gap[j]=u[0]-Zfoot-z.x+u[3]-X*th.x;'''),
        ('+x[j]*(u[6]-th.v)-y[j]*u[5]','+dPhi*u[5]+dTheta*u[6]-X*th.v'),
        ('mx-=y[j]*n; my+=x[j]*n;', 'mx+=dPhi*n; my+=dTheta*n;'),
        ('n*(z.v+x[j]*th.v)','n*(z.v+X*th.v)')]
    for old,new in changes:
        assert source.count(old)==1,old
        source=source.replace(old,new)
    return source


def controls(rr,tmp):
    # A level, purely vertical trajectory has identical contact kinematics.
    zero=[(math.tau*1.25,0j,0j)]
    for k in ['B','C25D25']:
        ref=rr.solve(tmp/'linear',zero,k,1.,.00025)
        alt=rr.solve(tmp/'finite',zero,k,1.,.00025)
        assert rr.gate(ref,alt)
        assert abs(ref[0]['peak_N']-alt[0]['peak_N'])<1e-7
    # Compare event, force and attitude histories by left/right reflection.
    for k in s.mounts:
        signals=rr.harmonic(225)
        left,right=[rr.solve(tmp/'finite',signals,k,1.5,.00025,roll=sign*.022,pitch=.015)[0]
                    for sign in (-1,1)]
        assert left['status']==right['status']=='complete'
        assert left['returns']==right['returns']
        for key,sign in [('peak_N',1),('peak_roll_rad',-1),('peak_pitch_rad',1)]:
            assert abs(left[key]-sign*right[key])<1e-7
    print('Symmetric vertical and tilted mirror checks passed',flush=True)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser=argparse.ArgumentParser()
    parser.add_argument('source',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--n',type=int,default=1000)
    args=parser.parse_args()
    sys.path.insert(0,str(args.source.resolve()/'simulation/rail_random'))
    import random_rail as rr
    s.rr=rr
    with tempfile.TemporaryDirectory() as name:
        tmp=Path(name)
        s.exe=tmp/'finite'
        instrument.build(rr,tmp/'linear')
        instrument.build(rr,s.exe,geometry)
        controls(rr,tmp)
        args.out.mkdir()
        runs,pairs=[],[]
        with ThreadPoolExecutor(3) as pool:
            tasks=[s.inputs('mixed',i) for i in range(args.n)]
            for i,(r,p) in enumerate(pool.map(s.block,tasks)):
                runs.extend(r)
                pairs.extend(p)
                if (i+1)%100==0:
                    print(i+1,len(runs),flush=True)
        for key,rows in [('runs',runs),('pairs',pairs),('tasks',tasks)]:
            s.table(args.out/(key+'.csv.gz'),rows)
        print(len(runs),len(pairs))
