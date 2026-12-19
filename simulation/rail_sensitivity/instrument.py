"""Expose attitude at the total force peak without altering integration."""
import subprocess
from pathlib import Path

ANGLES=['peak_roll_rad','peak_pitch_rad']


def build(rr,exe,variant=None):
    source=(rr.HERE/'landing.cpp').read_text()
    for old,new in [
        ('double peak=0,tp=0','double peakRoll=0,peakPitch=0,peak=0,tp=0'),
        ('peak=p.force;tp=t;', 'peak=p.force;tp=t;peakRoll=p.u[1];peakPitch=p.u[2];'),
        ('base.p.x,base.p.v})print(v);','base.p.x,base.p.v,peakRoll,peakPitch})print(v);')]:
        assert source.count(old)==1
        source=source.replace(old,new)
    path=exe.with_suffix('.cpp')
    path.write_text(variant(source) if variant else source)
    subprocess.run(['clang++','-O3','-std=c++17','-ffp-contract=off','-Wall','-Wextra',
                    str(path),'-o',str(exe)],check=True)
    if rr.KEYS[-2:]!=ANGLES:
        rr.KEYS.extend(ANGLES)
