"""Independent regression checks for the archive, the pair gates and the interior probe."""
import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from common import CONFIG, HERE, ROOT, digest, read
from reproduce_table_vi import gate, screen


def checks(run):
    r = dict(run)
    assert gate(r,r)
    event = json.loads(r['events'])
    event[-1][1] += .0003
    for field, value in [('status', 'numerical'), ('returns','-1.0'),
                         ('events',json.dumps(event)), ('energy_error',.001001),
                         ('min_R_N', -1 if float(r['min_R_N']) >= 0 else 1),
                         ('peak_N', float(r['peak_N'])*1.002),
                         ('cycle_N', float(r['cycle_N'])*1.002),
                         ('first_N', float(r['first_N'])*1.002),
                         ('foot4_N', float(r['foot4_N'])*1.002),
                         ('leg2_mm', float(r['leg2_mm'])+.021),
                         ('max_mm', float(r['max_mm'])+.021)]:
        assert not gate(r, {**r,field:value}), field
    on_limit = dict(peak_N=200,gear_mm=20,max_mm=25,min_mm=-20,min_R_N=0)
    assert screen(on_limit)[1:] == (True,True)
    for k, v in on_limit.items():
        bad = {**on_limit, k:v+(-1e-7 if k.startswith('min') else 1e-7)}
        assert screen(bad)[1:] == (False, k=='min_R_N')


def interior():
    # The displacement s(t)=(t-0.6)^2 has a minimum at t=.6.
    # R=2+3s+.6 ds/dt has its minimum at t=.4. The four equal gaps
    # g(t)=(t-.5)^2-.2 have a combined peak of 8 N at the central probe.
    code = """
#include <algorithm>
#include <cassert>
#include <cmath>
using namespace std;
struct Point{double gap[4],rate[4],u[8]{};};
int main(){
    struct { double mp=1,g=2,k=3,c=.6,kg=10,alpha=0; } L;
    double top=-1e10,bottom=1e10,lowest=1e10,high=0,deep=0;
    double topTime=0,bottomTime=0,lowTime=0,highTime=0,deepTime=0;
""" + (HERE / 'interior.inc').read_text().replace(
        'FRACTIONS', ','.join(map(str, CONFIG['interior_fractions']))) + """
    Point a{},b{};
    a.u[3]=.36; a.u[7]=-1.2;
    b.u[3]=.16; b.u[7]=.8;
    for(int j=0;j<4;j++){
        a.gap[j]=b.gap[j]=.05;
        a.rate[j]=-1; b.rate[j]=1;
    }
    inspect(a,b,1.,0.);
    assert(abs(top-.36)<1e-12 && topTime==0);
    assert(abs(bottom)<1e-12 && abs(bottomTime-.6)<1e-12);
    assert(abs(lowest-1.88)<1e-12 && abs(lowTime-.4)<1e-12);
    assert(abs(high-8.)<1e-12 && highTime==.5);
    assert(abs(deep-.2)<1e-12 && deepTime==.5);
}
"""
    with TemporaryDirectory() as tmp:
        src = Path(tmp) / 'analytic.cpp'
        src.write_text(code)
        exe = Path(tmp) / 'test'
        subprocess.run(['clang++','-std=c++17',str(src),'-o',str(exe)],check=True)
        subprocess.run([str(exe)],check=True)


def main(folder):
    for r in read(folder / 'inputs.csv'):
        assert digest(ROOT / r['path']) == r['sha256'], r['path']
    outputs = {}
    for line in (folder/'SHA256SUMS').read_text().splitlines():
        expected, name = line.split('  ')
        assert digest(folder/name) == expected
        outputs[name] = expected
    assert set(outputs)|{'SHA256SUMS'} == {p.name for p in folder.iterdir()}
    runs = list(read(folder / 'probe.csv'))
    assert len(runs)==408 and len({(r['model'],r['task']) for r in runs})==34
    checks(next(r for r in runs if r['mount']=='C25D25'))
    interior()
    # Check analytical and decision invariants independently of the bundle generator.
    with ZipFile(folder / 'table_vi.zip') as z:
        assert len(z.namelist())==len(set(z.namelist()))
        for name in z.namelist():
            if name in outputs:
                assert hashlib.sha256(z.read(name)).hexdigest() == outputs[name]
        def rows(name):
            return list(csv.DictReader(io.StringIO(z.read(name+'.csv').decode())))
        p = rows('paired_results')
        margins = rows('screen_margins')
        assert len(p)==len(margins)==6000
        flips = []
        for r in margins:
            assert r['coarse_eligible']==r['fine_eligible']
            if r['status']!='complete':
                continue
            for k in ('peak_N','gear_mm','max_mm','min_mm','min_R_N'):
                if (float(r['coarse_'+k])>=0) != (float(r['fine_'+k])>=0):
                    flips.append((r['model'],r['task'],k))
        assert flips==[('linear','mixed_0484','peak_N'),('linear','mixed_0997','gear_mm')]
        counts = Counter((r['model'],r['reason']) for r in rows('exclusion_reasons'))
        assert counts=={('linear','no_open_sample'):4,('rotated','no_open_sample'):29,
                        ('rotated','leg_stop'):12, ('rotated','gap_turn_guard'):3}
        assert [int(r['net']) for r in rows('counts')]==[26,27,22,23]
        assert [int(r['relaxed_C20D10']) for r in rows('counts')]==[745,746,690,696]
        assert [int(r['only_C25D25'])-int(r['only_C20D10']) for r in rows('table_vi')]==[-23,-25,74,26]
        for g in ('linear','rotated'):
            before = [r for r in p if r['model']==g]
            assert all(r['eligible']==r['without_reaction'] for r in before if r['mount']!='C20D10')
        subset = [r for r in runs if r['level']=='2' and r['mount']=='C20D10'
                  and 'geometry_switch' in r['selection']]
        assert len(subset)==8
        assert all((float(r['probe_min_R_N'])<0)==(r['model']=='linear') for r in subset)
    print('Checked source and output inventories, 11 altered gates, five limits, '
          'interior extrema, exclusions, transitions and selection')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('folder',type=Path)
    main(parser.parse_args().folder)
