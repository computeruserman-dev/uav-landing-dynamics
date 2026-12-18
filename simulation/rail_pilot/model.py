"""H025. Harmonic pilot of H023 Eqs. (4)-(25), SI units, Python 3.9+."""
import cmath
import json
import sys
from math import cos, sin, pi, radians
from typing import NamedTuple
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / 'config/rail_pilot/benchmark.json'
cfg = json.loads(CONFIG.read_text())
ac, pad, rail, cases, num = (cfg[k] for k in
                            ('aircraft', 'trial_mount', 'rail', 'cases', 'numerics'))
sys.path.insert(0, str(ROOT / 'docs/dynamics'))
import check_carriers as carrier  # reuse the checked H023 Eq. (38) transfer

m, g = ac['mass_kg'], ac['gravity_m_s2']
a, bf, h = ac['a_m'], ac['bf_m'], ac['h_m']
ix, iy = ac['Ix_kg_m2'], ac['Iy_kg_m2']
kg, limit = ac['k_per_foot_N_m'], ac['gear_limit_m']
feet = ((a,bf), (-a,bf), (-a,-bf), (a,-bf))
mp = m / pad['aircraft_to_pad_mass']
wp = 2*pi*pad['unloaded_Hz']
kp = mp*wp**2
nu = 1/rail['wavelength_m']
freq = rail['speed_m_s']*nu
w = 2*pi*freq
if not (0.005 <= nu <= 0.5 and 0 < freq <= rail['max_Hz']):
    raise ValueError('Outside pilot input band')
Z, LT = carrier.gains(rail['speed_m_s'], rail['wavelength_m'])


def zero(f, lo, hi):
    """Bracket a monotone sign change. Preserve exact endpoint zeros."""
    left, right = f(lo), f(hi)
    if left == 0:
        return lo
    if right == 0:
        return hi
    if left*right > 0:
        raise ValueError('No crossing')
    for _ in range(52):
        mid = (lo+hi)/2
        if f(mid)*left > 0:
            lo = mid
        else:
            hi = mid
    return (lo+hi)/2


class Landing:
    """Use (z, phi, theta, s, vz, vphi, vtheta, vs). A/B freeze s and vs."""
    def __init__(self, kind, phase=0, speed=cases['descent_m_s'], roll=None,
                 zeta=pad['zeta'], alpha=ac['alpha_s_m'],
                 extension=pad['extension_m'], compression=pad['compression_m']):
        if kind not in ('A','B','C') or speed <= 0 or zeta <= 0 or alpha < 0:
            raise ValueError('Unsupported case')
        self.kind, self.speed, self.phase = kind, speed, phase
        self.isolated = kind == 'C'
        self.cp = 2*zeta*mp*wp
        self.alpha = alpha
        self.extension, self.compression = extension, compression
        track = rail['track_peak_m']*cmath.exp(1j*(radians(phase)-cmath.phase(Z)))
        if kind == 'A':
            track, roll = 0j, None
        self.base = track*Z
        self.pitch = track*LT/carrier.L
        self.roll = 0j if roll is None else rail['roll_peak_rad']*cmath.exp(1j*radians(roll))
        self.stroke = (-mp*w*w*self.base/(kp-mp*w*w+1j*w*self.cp)
                       if self.isolated else 0j)
        if abs(self.stroke) >= min(extension, compression):
            raise ValueError('Unloaded stroke reaches a stop')
        if self.isolated and m*g/kp >= compression:
            raise ValueError('Loaded static stroke infeasible')

    def approach(self):
        """Analytic free motion. The speed guard guarantees a unique root per tip."""
        surfaces = [self.base-self.stroke+x*self.pitch-y*self.roll for x,y in feet]
        bound = max(map(abs, surfaces))
        if self.speed <= w*bound:
            raise ValueError('Potential multiple or grazing approach roots')
        span = bound/self.speed + 0.001
        roots = [zero(lambda t: -self.speed*t-(p*cmath.exp(1j*w*t)).real,
                      -span, span) for p in surfaces]
        tc = min(roots)
        s = self.stroke*cmath.exp(1j*w*tc)
        state = (h-self.speed*tc, 0., 0., s.real, -self.speed, 0., 0., -w*s.imag)
        return tc, state, [i for i,t in enumerate(roots) if t-tc <= num['tie_s']]

    def evaluate(self, t, u, details=False):
        z, phi, theta, s, vz, vp, vt, vs = u
        r = complex(cos(w*t),sin(w*t))
        b, roll, pitch = self.base*r, self.roll*r, self.pitch*r
        dz, dp, dt = z-h-b.real+s, phi-roll.real, theta-pitch.real
        dv, dr, dq = vz+w*b.imag+vs, vp+w*roll.imag, vt+w*pitch.imag
        force = mx = my = 0.
        if details:
            gaps, rates, loads = [], [], []
            energy = (m*vz*vz+ix*vp*vp+iy*vt*vt+mp*vs*vs+kp*s*s)/2 + m*g*(z-h)
            power = -mp*w*w*b.real*vs-self.cp*vs*vs
            clamped = False
        for x,y in feet:
            gap, rate = dz+x*dt-y*dp, dv+x*dq-y*dr
            n = -kg*gap*max(0.,1-self.alpha*rate) if gap < 0 else 0.
            force += n
            mx -= y*n
            my += x*n
            if details:
                gaps.append(gap)
                rates.append(rate)
                loads.append(n)
                if gap < 0:
                    clamped |= n == 0
                    energy += 0.5*kg*gap*gap
                    power += n*(-w*(b.imag+x*pitch.imag-y*roll.imag)) + (n+kg*gap)*rate
        acc = (force-kp*s-self.cp*vs)/mp-w*w*b.real if self.isolated else 0.
        rhs = (vz, vp, vt, vs, force/m-g, mx/ix, my/iy, acc)
        if not details:
            return rhs
        return Sample(t,u,rhs,gaps,rates,loads,force,energy,power,clamped,b.real,-w*b.imag)

    def step(self, p, dt):
        t, u, k1 = p.t, p.u, p.rhs
        half = dt/2
        k2 = self.evaluate(t+half, tuple(x+half*k for x,k in zip(u,k1)))
        k3 = self.evaluate(t+half, tuple(x+half*k for x,k in zip(u,k2)))
        k4 = self.evaluate(t+dt, tuple(x+dt*k for x,k in zip(u,k3)))
        v = tuple(x+dt*(i+2*j+2*k+l)/6 for x,i,j,k,l in zip(u,k1,k2,k3,k4))
        return self.evaluate(t+dt, v, True)


class Sample(NamedTuple):
    t: float
    u: tuple
    rhs: tuple
    gaps: list
    rates: list
    loads: list
    force: float
    energy: float
    power: float
    clamped: bool
    b: float
    db: float

    @property
    def compression(self):
        return sum(-gap for gap in self.gaps if gap < 0)


def interpolate(model, p, q, f):
    """Cubic Hermite interpolation of positions with consistent velocities."""
    dt = q.t-p.t
    u = []
    v = []
    for x,y,r,s in zip(p.u[:4],q.u[:4],p.u[4:],q.u[4:]):
        a2 = 3*(y-x)-dt*(2*r+s)
        a3 = 2*(x-y)+dt*(r+s)
        u.append(x+f*(dt*r+f*(a2+f*a3)))
        v.append(r+f*(2*a2+3*a3*f)/dt)
    return model.evaluate(p.t+dt*f, tuple(u+v), True)


def advance(model, p, dt, levels):
    """Bisect intervals containing a contact switch. Keep the outer output grid."""
    q = model.step(p,dt)
    if levels and any((x<0) != (y<0) for x,y in zip(p.gaps,q.gaps)):
        mid = advance(model,p,dt/2,levels-1)
        return advance(model,mid,dt/2,levels-1)
    return q


def simulate(model, dt, cycles, levels=num['switch_bisections']):
    tc, u, initial = model.approach()
    steps = round(1/(freq*dt))
    if abs(freq*dt*steps-1) > 1e-10:
        raise ValueError('Choose a step dividing one cycle')
    hist = [model.evaluate(tc,u,True)]
    for j in range(steps*cycles):
        p = hist[-1]
        q = advance(model,p,dt,levels)
        if min(q.gaps) <= -limit or q.u[3] >= model.compression or q.u[3] <= -model.extension:
            def remaining(f):
                point = interpolate(model,p,q,f)
                return min(limit+min(point.gaps), model.compression-point.u[3],
                           model.extension+point.u[3])
            stop = interpolate(model,p,q,zero(remaining,0.,1.))
            hist.append(stop)
            reason = ('gear' if min(stop.gaps) <= -limit+1e-10 else
                      'compression' if stop.u[3] > 0 else 'extension')
            return hist, initial, reason
        hist.append(q)
    return hist, initial, ''
