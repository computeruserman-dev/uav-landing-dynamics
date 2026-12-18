"""Algebra checks for x500_landing.tex. No integration or fitted parameters.

Use Python 3 and its standard library. The branch inputs below are independent
test values. They need not be reachable states of a particular drop.
"""
from fractions import Fraction as F
from itertools import product
from math import isclose, sqrt


def dot(left, right):
    assert len(left) == len(right)
    return sum(x * y for x, y in zip(left, right))


def check_geometry():
    # Equations 4, 12, 13, 17 and 26.
    a, b = F("0.1191"), F("0.1208")
    xy = ((a, b), (-a, b), (-a, -b), (a, -b))
    jac = ((1, -b, a, 1), (1, -b, -a, 1), (1, b, -a, 1), (1, b, a, 1))
    columns = list(zip(*jac))
    assert [[dot(i, j) for j in columns] for i in columns] == [
        [4, 0, 0, 4], [0, 4*b*b, 0, 0], [0, 0, 4*a*a, 0], [4, 0, 0, 4]
    ]
    for (x, y), row in zip(xy, jac):
        assert row == (1, -y, x, 1)
        assert dot(row, (-1, 0, 0, 1)) == 0
    for loads in product([0, 1, 3], repeat=4):
        n1, n2, n3, n4 = loads
        assert [dot(col, loads) for col in columns] == [
            sum(loads), b*(-n1-n2+n3+n4), a*(n1-n2-n3+n4), sum(loads)
        ]
    return xy, jac


def check_power(xy, jac):
    # Equations 9, 14, 15 and 23–25. Pad values test algebra only.
    mass, gravity, stiffness, alpha = F("2.35"), F("9.81"), 2500, F(1, 3)
    moving_mass, damping, spring = F(8), F(12), F(2000)
    stroke, stroke_rate, base_acc = F("0.014"), F("0.16"), F("-1.85")
    base_rate, deck_roll_rate, deck_pitch_rate = F("0.6"), F("0.31"), F("-0.7")
    plane_rates = [base_rate+x*deck_pitch_rate-y*deck_roll_rate for x, y in xy]
    count = 0
    for mask in product([0, 1], repeat=4):
        delta = [F((i+1)*active, 200) for i, active in enumerate(mask)]
        for dz, dphi, dtheta in product(map(F, [-5, -2, 0, 1, 2, 5]), repeat=3):
            velocity = (dz, dphi, dtheta, stroke_rate)
            rates = [w-dot(row, velocity) if active else 0
                     for w, row, active in zip(plane_rates, jac, mask)]
            forces = [stiffness*d*max(0, 1+alpha*u) for d, u in zip(delta, rates)]
            losses = [(n-stiffness*d)*u for n, d, u in zip(forces, delta, rates)]
            assert min(losses) >= 0
            total = sum(forces)
            thrust = mass*gravity if count % 2 else 0
            reaction = moving_mass*gravity + damping*stroke_rate + spring*stroke
            dds = base_acc - (reaction-moving_mass*gravity-total)/moving_mass
            assert moving_mass*dds+damping*stroke_rate+spring*stroke == moving_mass*base_acc+total
            body = (thrust-mass*gravity+total)*dz + sum(
                n*(x*dtheta-y*dphi) for n, (x, y) in zip(forces, xy))
            energy_rate = (body + moving_mass*dds*stroke_rate + mass*gravity*dz
                           + spring*stroke*stroke_rate + stiffness*dot(delta, rates))
            power = (thrust*dz + moving_mass*base_acc*stroke_rate + dot(forces, plane_rates)
                     - damping*stroke_rate**2 - sum(losses))
            assert energy_rate == power
            count += 1
    return count


def check_limits():
    # Equations 21 and 27. The frequency checks use arbitrary test values.
    mass, gravity, stiffness, speed = 2.35, 9.81, 2500, 1.5
    weight = mass*gravity
    sag = weight/(4*stiffness)
    turning = (weight+sqrt(weight**2+4*stiffness*mass*speed**2))/(4*stiffness)
    assert isclose(2*stiffness*turning**2, mass*speed**2/2+weight*turning, abs_tol=1e-10)
    assert round(1000*sag, 2) == 2.31 and round(1000*turning, 1) == 25.4
    for omega in [-5, 0, 2.1, 9]:
        impedance = 2000+1j*12*omega
        relative = -8*omega**2/(impedance-8*omega**2)
        assert abs(1-relative-impedance/(impedance-8*omega**2)) < 1e-12
    return sag, turning


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    n = check_power(*check_geometry())
    sag, turning = check_limits()
    print(f"81 load sets and {n} power balances passed.")
    print(f"Static sag {1000*sag:.2f} mm. Symmetric elastic turning point {1000*turning:.1f} mm.")
