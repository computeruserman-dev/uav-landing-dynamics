"""H038. Resolve the steep arrival map using prescribed passive contact phases."""
import cmath
from math import cos, radians, degrees
from pathlib import Path
import sys
from sweep import m, cfg, V, approach, run, write


def focus(folder):
    speed = .938
    w = cfg['omega_rad_s']['V']
    r = w/m.wp
    h = (1+2j*m.pad['zeta']*r)/(1-r*r+2j*m.pad['zeta']*r)
    q = speed*abs(h)/V
    assert q < 1
    rows, jobs = [], []
    for angle in range(82,100):
        # Invert the free root. Both attachments still receive the same nominal phase.
        theta = radians(angle)
        phase = degrees(theta+q*cos(theta)-cmath.phase(h))
        tc, _, closing = approach('V',speed,phase,'C')
        assert abs(radians(phase)+w*tc+cmath.phase(h)-theta)<1e-11
        delta = 1e-8  # degrees
        left,right = (approach('V',speed,phase+d,'C')[0] for d in (-delta,delta))
        slope = 1+degrees(w*(right-left))/(2*delta)
        assert abs(slope*closing/V-1)<1e-5
        rows.append(dict(phase_deg=phase,C_surface_deg=angle,C_base_deg=phase+degrees(w*tc),
                         C_contact_s=tc,C_closing_m_s=closing,slope=V/closing,finite_diff=slope))
        jobs.append(('focus','V',speed,phase))
    folder.mkdir()
    run(folder,4,jobs)
    write(folder/'approach.csv',rows)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    focus(Path(sys.argv[1]))
