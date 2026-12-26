"""Independent regression checks for the reported counts, time sequence and breakpoints."""
import csv
import gzip
import math
import sys
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT/'data/rail_sensitivity'
DATA = Path(sys.argv[1])
NAMES = ('C20D10','C25D25','C20D50')


def read(path):
    opener = gzip.open if path.suffix=='.gz' else open
    with opener(path,'rt') as stream:
        return list(csv.DictReader(stream))


def table(stem):
    return read(DATA/'tables'/(stem+'.csv'))


def required(p,d):
    if p['status']!='complete':
        return math.inf
    ratios=[float(p['C_peak_N'])/200,float(p['C_max_mm'])/d,
            float(p['C_gear_mm'])/20,-float(p['C_min_mm'])/20]
    return max(0,-float(p['C_min_R_N'])) if max(ratios)<=1 else math.inf


def matched_approaches(tasks):
    fields=('contact_s','first_feet','closing_m_s','initial_s_m','initial_sd_m_s',
            'base_m','base_rate_m_s','base_pitch_rad','base_pitch_rate_rad_s')
    states={}
    for file in (SOURCE/'runs.csv.gz', DATA/'runs.csv.gz'):
        with gzip.open(file,'rt') as stream:
            for row in csv.DictReader(stream):
                if row['task'] not in tasks:
                    continue
                key=row['task'],row['mount']
                state=tuple(row[k] for k in fields)
                assert states.setdefault(key,state)==state
    assert len(states)==4*len(tasks)==4000


def audit():
    assert __debug__
    levels = table('steps')
    grid = table('capacity')
    assert len(grid)==264
    for geom,directory in [('linear',SOURCE),('rotated',SOURCE/'geometry')]:
        archive = [p for p in read(directory/'pairs.csv.gz') if p['task'].startswith('mixed_')]
        assert len(archive)==3000
        by_mount={name:[p for p in archive if p['mount']==name] for name in NAMES}
        for d in {int(r['travel_mm']) for r in grid}:
            margins={m:[required(p,d) for p in rows] for m,rows in by_mount.items()}
            for row in [r for r in grid if int(r['travel_mm'])==d and r['geometry']==geom]:
                cap=float(row['capacity_N'])
                counts={m:sum(math.isfinite(v) and v<=cap for v in vals) for m,vals in margins.items()}
                assert all(counts[m]==int(row[m]) for m in counts)
                assert row['leaders']==max(counts,key=counts.get)
        preferred=sorted((required(r,25),r['task']) for r in by_mount['C20D10'])
        seq=[p for p in levels if p['geometry']==geom]
        assert len(seq)==(80 if geom=='linear' else 70)
        for p in seq[1:]:
            assert preferred[int(p['C20D10'])-1]==(float(p['capacity_N']),p['task'])
        tie,=[p for p in seq if p['C20D10']==p['C25D25']]
        first=seq[seq.index(tie)+1]
        assert [round(float(p['capacity_N']),2) for p in (tie,first)]==(
            [4.10,4.16] if geom=='linear' else [3.08,3.09])
        old=sorted(-float(p['quarter_N']) for p in table('decomposition') if
                   p['geometry']==geom and float(p['ramp_s'])==.08)
        assert [round(v,2) for v in old[seq.index(tie)-1:seq.index(tie)+1]]==(
            [round(float(p['capacity_N']),2) for p in (tie,first)])
    tasks={r['task']:float(r['ramp']) for r in read(SOURCE/'tasks.csv.gz') if r['stream']=='mixed'}
    matched_approaches(tasks)
    source=[r for r in read(SOURCE/'pairs.csv.gz') if r['task'] in tasks]
    pool={(r['task'],r['mount'],tasks[r['task']]):r for r in source}
    for r in read(DATA/'pairs.csv.gz'):
        key=r['task'],r['mount'],float(r['ramp_s'])
        assert key not in pool
        pool[key]=r
    assert len(pool)==9000 and sum(r['rank']=='lower' for r in pool.values())==8970
    for u,expected in [(0,(560,473,427)),(.0156,(774,676,652)),(.08,(617,863,820))]:
        assert tuple(sum(required(pool[t,m,u],25)==0 for t in tasks) for m in NAMES)==expected
    matched=[[pool[t,'C20D10',u] for u in (0,.0156,.08)] for t in tasks]
    triples=[group for group in matched if all(p['status']=='complete' for p in group)]
    assert len(triples)==989
    for j,count in [(0,199),(1,247)]:
        losses=[q[2] for q in triples if required(q[j],25)==0 and required(q[2],25)>0]
        assert len(losses)==count and all(math.isfinite(required(q,25)) for q in losses)
    for k,diff in [('C_peak_N',15.52),('C_max_mm',2.54)]:
        savings=[float(q[0][k])-float(q[2][k]) for q in triples]
        assert min(savings)>0 and round(median(savings),2)==diff
    assert sum(float(a['C_az_m_s2'])<float(b['C_az_m_s2']) for a,_,b in triples)==915
    selected=[r for r in table('decomposition') if r['geometry']=='linear' and float(r['ramp_s'])==.08]
    assert len(selected)==79 and all(tasks[r['task']]==.08 for r in selected)
    assert sum(float(r['spring_N'])<-4.7*9.81 for r in selected)==61
    assert sum(float(r['return_s'])<float(r['minimum_s']) for r in selected)==78
    middle=sorted(selected,key=lambda r:-float(r['min_R_N']))[39]
    assert middle['task']=='mixed_0590' and float(middle['feet'])==4
    assert round(float(middle['release_s'])*1000,2)==52.55
    assert round(float(middle['return_s'])*1000,2)==82.06
    assert float(middle['minimum_s'])==.1245 and round(float(middle['min_R_N']),3)==-5.573
    failed=[r for r in table('diagnostic') if r['changed']=='True']
    assert [(r['task'],r['mount']) for r in failed]==[('mixed_0608','C25D25')]
    assert len(read(DATA/'flag.csv'))==2
    print('Checked 264 capacity cells, 9,000 matched pairs, 79 decompositions and both tie intervals.')


if __name__=='__main__':
    audit()
