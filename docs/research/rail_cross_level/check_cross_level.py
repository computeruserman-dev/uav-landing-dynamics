"""H024. Static algebra and spectral moments only. Run with Python 3.9+."""
from math import fsum, hypot, isclose, pi, sqrt

# Xin26, Eq. (11), Tables 1 and 2, cross level. H023 supplies the outer limits.
# Spatial frequency in cycles/m, spectral density in mm^2 per cycle/m.
BANDS = (
    (0.005, 0.0258, 3.6148e-3, 1.7278),
    (0.0258, 0.1163, 4.3685e-2, 1.0461),
    (0.1163, 0.5000, 4.5867e-3, 2.0939),
)
BF, A, D = 0.1208, 0.1191, 1.50  # m, X500 half-spans and assumed cant base
K, ALPHA = 2500.0, 1 / 3  # N/m and s/m, trial values


def rms(speed, cutoff, order):
    """Compute the height or time-derivative RMS. Cross-check by quadrature."""
    moment = 0.0
    check = 0.0
    for lo, hi, coefficient, exponent in BANDS:
        hi = min(hi, cutoff)
        if hi <= lo:
            continue
        power = 2 * order - exponent + 1
        moment += coefficient * (hi**power - lo**power) / power
        step = (hi - lo) / 16384
        nodes = (lo + (i + 0.5) * step for i in range(16384))
        check += step * fsum(coefficient * v**(-exponent) * (2 * pi * speed * v)**(2 * order)
                             for v in nodes)
    moment *= (2 * pi * speed)**(2 * order)
    assert isclose(moment, check, rel_tol=2e-8)
    return sqrt(moment)


def force(compression, rate):
    """Eq. (9) below the trial stroke limit."""
    assert compression < 0.030
    return K * max(0, compression) * max(0, 1 + ALPHA * rate)


def check_pair():
    # Fixed mean compression d and rate v. Both supports active, no clamping.
    for d in (0.001, 0.010):
        for v in (-0.4, 0.5):
            for e in (-0.0003, 0, 0.0003):
                for w in (-0.008, 0, 0.008):
                    right, left = force(d + e, v + w), force(d - e, v - w)
                    total = 2 * K * (d * (1 + ALPHA * v) + ALPHA * e * w)
                    diff = 2 * K * (e * (1 + ALPHA * v) + ALPHA * d * w)
                    assert isclose(right + left, total, abs_tol=1e-12)
                    assert isclose(right - left, diff, abs_tol=1e-12)
    # At zero mean overlap the unilateral reaction varies with absolute tilt.
    for e in (-0.0003, 0.0003):
        assert isclose(force(e, 0) + force(-e, 0), K * abs(e))
    # Right rail higher, track angle negative, right foot closer to the pad.
    track = -0.001 / D
    assert isclose(2 * BF * track, -0.00016106666666666666)


if __name__ == "__main__":
    check_pair()
    print("U(m/s)  upper(cycles/m)  track(mm)  rate(mm/s)  angle(mrad)  "
          "gap(mm)  gap rate(mm/s)  height variance lost(%)  rate variance lost(%)")
    for u in (10.0, 200 / 3.6):
        full = [rms(u, 0.5, j) for j in (0, 1)]
        for limit in (0.5, min(0.5, 3 / u)):
            height, rate = (rms(u, limit, j) for j in (0, 1))
            # Last geometric quantities use unity track-angle transmission only.
            print(*(f"{x:.6f}" for x in (
                u, limit, height, rate, height / D, 2 * BF * height / D,
                2 * BF * rate / D, 100 * (1 - (height / full[0])**2),
                100 * (1 - (rate / full[1])**2))))
    # Carrier comparison in H023, 1 mm track harmonic. mm/m gives mrad.
    pitch = hypot(0.62051, 1.40209) / 9.50
    print("Pitch gap (mm), equal-gap relative roll (mrad):", 2 * A * pitch, A * pitch / BF)
    print("Trial static leg compression (mm):", 1000 * 2.35 * 9.81 / (4 * K))
    print("Roll peak (mrad), gap peak (mm), rate peak at 0.65 and 1.25 Hz (mm/s)")
    for angle in (0.16, 0.50, 1.50):
        gap = 2 * BF * angle
        print(angle, gap, *(gap * 2 * pi * f for f in (0.65, 1.25)))
