"""Static and harmonic identities for Sections 10-13. No time integration."""
from cmath import exp
from itertools import product
from math import cos, sin, pi, sqrt, isclose

mc, jc, mb, jb = 34000, 1963840, 3200, 2048
L, l = 9.50, 1.28
k1, c1, k2, c2 = 2*1100000, 2*13050, 2*600000, 2*17220
signs = (-1, 1)


def check_inputs():
    for offset, slope in product([0, .12], [0, .002]):
        for j, k in product(signs, repeat=2):
            zj = offset+j*L*slope
            ujk = offset+(j*L+k*l)*slope
            assert abs(ujk-zj-k*l*slope) < 1e-14
            assert abs(zj-offset-j*L*slope) < 1e-14
    for nu in (.005, .0187, .0474, .1533, .5):
        for speed in (10, 200/3.6):
            w = 2*pi*nu*speed
            for dx in (2*l, 2*L):
                assert abs(exp(2j*pi*nu*dx)*exp(-1j*w*dx/speed)-1) < 1e-12
    # The integrated PSD is invariant under f = U nu.
    for A, n, lo, hi in [(1.0544e-5,3.3891,.005,.0187),
                        (3.5588e-3,1.9271,.0187,.0474),
                        (1.9784e-2,1.3643,.0474,.1533),
                        (3.9488e-4,3.4516,.1533,.5)]:
        nu = (lo+hi)/2
        amp = 1e-3*sqrt(2*A*nu**(-n)*(hi-lo))
        for speed in (10, 200/3.6):
            f = nu*speed
            density = 1e-6*A*(f/speed)**(-n)/speed
            assert isclose(amp**2/2, density*speed*(hi-lo))


def modes():
    frequencies = []
    for mass in (mc, jc/L**2):
        a, b = 2*k2/mass, (2*k1+k2)/mb
        low = (a+b-sqrt((a-b)**2+4*a*k2/mb))/2
        frequencies.append(sqrt(low)/(2*pi))
    frequencies.append(sqrt(2*k1*l*l/jb)/(2*pi))
    assert [round(x,3) for x in frequencies] == [1.180, 1.471, 9.443]
    print("Reduced frequencies (Hz)", frequencies)


def gains(speed, wavelength):
    # Solve (38) for unit rail amplitude and verify against all six balances.
    kap = 2*pi/wavelength
    w = speed*kap
    p, s = k1+1j*w*c1, k2+1j*w*c2
    def pair(mass, u):
        a = 2*s-mass*w*w
        det = a*(2*p+s-mb*w*w)-2*s*s
        return 4*s*p*u/det, 2*p*a*u/det
    z, bs = pair(mc, cos(kap*l)*cos(kap*L))
    lt, ba = pair(jc/L**2, 1j*cos(kap*l)*sin(kap*L))
    forces = {}
    for j in signs:
        zj = bs+j*ba
        forces[j] = s*(zj-z-j*lt)
        u = {k: exp(1j*kap*(j*L+k*l)) for k in signs}
        beta = p*l*(u[1]-u[-1])/(2*l*l*p-jb*w*w)
        F = {k: p*(u[k]-zj-k*l*beta) for k in signs}
        assert abs(sum(F.values())-forces[j]+mb*w*w*zj) < 1e-5
        assert abs(l*(F[1]-F[-1])+jb*w*w*beta) < 1e-5
    assert abs(sum(forces.values())+mc*w*w*z) < 1e-5
    assert abs(L*(forces[1]-forces[-1])+jc*w*w*lt/L) < 1e-5
    return z, lt


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    check_inputs()
    modes()
    z, lt = gains(10, 8)
    assert abs(z-complex(-.33559,-.88933)) < 6e-6
    assert abs(lt-complex(.62051,1.40209)) < 6e-6
    gains(200/3.6, 200/3.6/1.25)
    assert abs(gains(10,4*l)[0]) < 1e-12
    # MSS motionRAO.amp{3}(24,19,1) in the documented supply file.
    for A, w, row in [(.001*abs(z),2*pi*1.25,(.951,7.47,.0586)),
                      (.1*.4760066518072787,.7853982,(47.601,37.39,.0294))]:
        scales = round(1000*A,3),round(1000*A*w,2),round(A*w*w,4)
        assert scales == row
        print("Local scales (mm, mm/s, m/s^2)",scales)
    assert isclose(.001*1.25,.010*.125)
    print("Carrier checks passed.")
