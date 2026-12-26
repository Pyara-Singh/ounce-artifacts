"""Where will a GPS satellite be? Fit its orbit to one day of real tracking, predict the next two days, check.

Input: three days of IGS precise GPS orbits (SP3), computed by the International GNSS Service from ground-station
tracking. Gravity: the EGM96 model file, to degree and order 4. Also the pull of the Sun and Moon (the low
precision series in Montenbruck and Gill, "Satellite Orbits", 3.3.2) and the push of sunlight (one fitted factor).
Python standard library only.

    python3 -I orbit.py DATA_DIR [--sats G01,G02] [--what-matters]
"""

import gzip
import hashlib
import math
import pathlib
import struct
import sys

MU_EARTH = 3.986004415e14
R_EARTH = 6378136.3
MU_SUN = 1.32712440018e20
MU_MOON = 4.9028000661e12
AU = 149597870700.0
STEP = 100.0  # integration step, seconds; the orbit files give a position every 900 s
PER_EPOCH = 9
EPOCHS_PER_DAY = 96
DEG = math.pi / 180.0
ARCSEC = DEG / 3600.0


def mjd(year, month, day):
    if month <= 2:
        year, month = year - 1, month + 12
    a = year // 100
    return int(365.25 * (year + 4716)) + int(30.6001 * (month + 1)) + day + 2 - a + a // 4 - 1524.5 - 2400000.5


def read_sp3(path):
    """Epochs (seconds of GPS time since MJD 0), and per satellite its Earth-fixed positions in metres."""
    epochs, sats, bad = [], {}, set()
    with gzip.open(path, "rt", encoding="ascii") as handle:
        for line in handle:
            if line.startswith("* "):
                y, mo, d, h, mi, s = line[1:].split()
                epochs.append(mjd(int(y), int(mo), int(d)) * 86400.0 + int(h) * 3600 + int(mi) * 60 + float(s))
            elif line.startswith("PG"):
                name = line[1:4]
                xyz = (float(line[4:18]) * 1000, float(line[18:32]) * 1000, float(line[32:46]) * 1000)
                # leave out a satellite that was moved (M) or predicted rather than tracked (P), or has no position
                if 0.0 in xyz or line[78:79] == "M" or line[79:80] == "P":
                    bad.add(name)
                sats.setdefault(name, []).append(xyz)
    return epochs, sats, bad


def read_gravity(path, degree=4):
    """Unnormalised C and S coefficients up to `degree` from an ICGEM .gfc file."""
    c = [[0.0] * (degree + 1) for _ in range(degree + 1)]
    s = [[0.0] * (degree + 1) for _ in range(degree + 1)]
    c[0][0] = 1.0
    with open(path, encoding="latin-1") as handle:
        for line in handle:
            parts = line.split()
            if len(parts) >= 5 and parts[0] == "gfc":
                n, m = int(parts[1]), int(parts[2])
                if 2 <= n <= degree:
                    norm = math.sqrt(
                        (1 if m == 0 else 2) * (2 * n + 1) * math.factorial(n - m) / math.factorial(n + m)
                    )
                    c[n][m] = norm * float(parts[3].replace("D", "E"))
                    s[n][m] = norm * float(parts[4].replace("D", "E"))
    return c, s


def matmul(a, b):
    return [[a[i][0] * b[0][j] + a[i][1] * b[1][j] + a[i][2] * b[2][j] for j in range(3)] for i in range(3)]


def rot_x(t):
    c, s = math.cos(t), math.sin(t)
    return [[1.0, 0.0, 0.0], [0.0, c, s], [0.0, -s, c]]


def rot_y(t):
    c, s = math.cos(t), math.sin(t)
    return [[c, 0.0, -s], [0.0, 1.0, 0.0], [s, 0.0, c]]


def rot_z(t):
    c, s = math.cos(t), math.sin(t)
    return [[c, s, 0.0], [-s, c, 0.0], [0.0, 0.0, 1.0]]


def earth_fixed_from_j2000(gps_seconds):
    """Precession (IAU 1976), the four largest nutation terms and sidereal time. Polar motion is left out."""
    t = ((gps_seconds + 51.184) / 86400.0 + 2400000.5 - 2451545.0) / 36525.0
    zeta = (2306.2181 * t + 0.30188 * t * t + 0.017998 * t**3) * ARCSEC
    z = (2306.2181 * t + 1.09468 * t * t + 0.018203 * t**3) * ARCSEC
    theta = (2004.3109 * t - 0.42665 * t * t - 0.041833 * t**3) * ARCSEC
    precession = matmul(rot_z(-z), matmul(rot_y(theta), rot_z(-zeta)))
    node = (125.04452 - 1934.136261 * t) * DEG
    sun = (280.4665 + 36000.7698 * t) * DEG
    moon = (218.3165 + 481267.8813 * t) * DEG
    dpsi = ARCSEC * (
        -17.20 * math.sin(node) - 1.32 * math.sin(2 * sun) - 0.23 * math.sin(2 * moon) + 0.21 * math.sin(2 * node)
    )
    deps = ARCSEC * (
        9.20 * math.cos(node) + 0.57 * math.cos(2 * sun) + 0.10 * math.cos(2 * moon) - 0.09 * math.cos(2 * node)
    )
    eps = (84381.448 - 46.8150 * t) * ARCSEC
    nutation = matmul(rot_x(-eps - deps), matmul(rot_z(-dpsi), rot_x(eps)))
    # sidereal time from UT1, taken as UTC = GPS - 18 s
    ut = (gps_seconds - 18.0) / 86400.0 + 2400000.5 - 2451545.0
    tu = ut / 36525.0
    gmst = 67310.54841 + (876600 * 3600 + 8640184.812866) * tu + 0.093104 * tu * tu - 6.2e-6 * tu**3
    gast = (gmst % 86400.0) * (2 * math.pi / 86400.0) + dpsi * math.cos(eps)
    return matmul(rot_z(gast), matmul(nutation, precession))


def sun_and_moon(gps_seconds):
    t = ((gps_seconds + 51.184) / 86400.0 + 2400000.5 - 2451545.0) / 36525.0
    cos_e, sin_e = math.cos(23.43929111 * DEG), math.sin(23.43929111 * DEG)
    sin, cos = math.sin, math.cos

    m = (357.5256 + 35999.049 * t) * DEG
    lon = (282.9400 + 357.5256 + 35999.049 * t) * DEG + (6892 * sin(m) + 72 * sin(2 * m)) * ARCSEC
    dist = (149.619 - 2.499 * cos(m) - 0.021 * cos(2 * m)) * 1e9
    x, y = dist * cos(lon), dist * sin(lon)
    sun = (x, cos_e * y, sin_e * y)

    l0 = 218.31617 + 481267.88088 * t - 1.3972 * t
    ml = (134.96292 + 477198.86753 * t) * DEG
    ms = (357.52543 + 35999.04944 * t) * DEG
    f = (93.27283 + 483202.01873 * t) * DEG
    d = (297.85027 + 445267.11135 * t) * DEG
    dlon = (
        22640 * sin(ml)
        + 769 * sin(2 * ml)
        - 4586 * sin(ml - 2 * d)
        + 2370 * sin(2 * d)
        - 668 * sin(ms)
        - 412 * sin(2 * f)
        - 212 * sin(2 * ml - 2 * d)
        - 206 * sin(ml + ms - 2 * d)
        + 192 * sin(ml + 2 * d)
        - 165 * sin(ms - 2 * d)
        + 148 * sin(ml - ms)
        - 125 * sin(d)
        - 110 * sin(ml + ms)
        - 55 * sin(2 * f - 2 * d)
    )
    lon = l0 * DEG + dlon * ARCSEC
    arg = f + dlon * ARCSEC + (412 * sin(2 * f) + 541 * sin(ms)) * ARCSEC
    lat = ARCSEC * (
        18520 * sin(arg)
        - 526 * sin(f - 2 * d)
        + 44 * sin(ml + f - 2 * d)
        - 31 * sin(-ml + f - 2 * d)
        - 25 * sin(-2 * ml + f)
        - 23 * sin(ms + f - 2 * d)
        + 21 * sin(-ml + f)
        + 11 * sin(-ms + f - 2 * d)
    )
    dist = 1000.0 * (
        385000
        - 20905 * cos(ml)
        - 3699 * cos(2 * d - ml)
        - 2956 * cos(2 * d)
        - 570 * cos(2 * ml)
        + 246 * cos(2 * ml - 2 * d)
        - 205 * cos(ms - 2 * d)
        - 171 * cos(ml + 2 * d)
        - 152 * cos(ml + ms - 2 * d)
    )
    x, y, zz = dist * cos(lon) * cos(lat), dist * sin(lon) * cos(lat), dist * sin(lat)
    moon = (x, cos_e * y - sin_e * zz, sin_e * y + cos_e * zz)
    return sun, moon


class Model:
    def __init__(self, start, days, gravity):
        self.c, self.s = gravity
        self.nodes = []  # one per half step: Earth orientation, Sun, Moon
        for i in range(int(days * 86400 / STEP) * 2 + 1):
            when = start + i * STEP / 2
            sun, moon = sun_and_moon(when)
            self.nodes.append((earth_fixed_from_j2000(when), sun, moon))

    def gravity(self, x, y, z, degree, order):
        """Earth's pull in Earth-fixed coordinates (Cunningham's recursion, Montenbruck and Gill 3.2)."""
        r2 = x * x + y * y + z * z
        rr = R_EARTH / r2
        x0, y0, z0, rho = x * rr, y * rr, z * rr, R_EARTH * rr
        top = degree + 1
        v = [[0.0] * (top + 1) for _ in range(top + 1)]
        w = [[0.0] * (top + 1) for _ in range(top + 1)]
        v[0][0] = R_EARTH / math.sqrt(r2)
        for m in range(order + 2):
            if m > 0:
                v[m][m] = (2 * m - 1) * (x0 * v[m - 1][m - 1] - y0 * w[m - 1][m - 1])
                w[m][m] = (2 * m - 1) * (x0 * w[m - 1][m - 1] + y0 * v[m - 1][m - 1])
            if m < top:
                v[m + 1][m] = (2 * m + 1) * z0 * v[m][m]
                w[m + 1][m] = (2 * m + 1) * z0 * w[m][m]
            for n in range(m + 2, top + 1):
                v[n][m] = ((2 * n - 1) * z0 * v[n - 1][m] - (n + m - 1) * rho * v[n - 2][m]) / (n - m)
                w[n][m] = ((2 * n - 1) * z0 * w[n - 1][m] - (n + m - 1) * rho * w[n - 2][m]) / (n - m)
        ax = ay = az = 0.0
        for n in range(degree + 1):
            for m in range(min(n, order) + 1):
                c, s = self.c[n][m], self.s[n][m]
                if m == 0:
                    ax -= c * v[n + 1][1]
                    ay -= c * w[n + 1][1]
                    az -= (n + 1) * c * v[n + 1][0]
                else:
                    fac = 0.5 * (n - m + 1) * (n - m + 2)
                    ax += 0.5 * (-c * v[n + 1][m + 1] - s * w[n + 1][m + 1]) + fac * (
                        c * v[n + 1][m - 1] + s * w[n + 1][m - 1]
                    )
                    ay += 0.5 * (-c * w[n + 1][m + 1] + s * v[n + 1][m + 1]) + fac * (
                        -c * w[n + 1][m - 1] + s * v[n + 1][m - 1]
                    )
                    az += (n - m + 1) * (-c * v[n + 1][m] - s * w[n + 1][m])
        g = MU_EARTH / (R_EARTH * R_EARTH)
        return g * ax, g * ay, g * az

    def acceleration(self, node, x, y, z, srp, forces):
        rot, sun, moon = self.nodes[node]
        degree, order, third_bodies, sunlight = forces
        r0, r1, r2 = rot
        gx, gy, gz = self.gravity(
            r0[0] * x + r0[1] * y + r0[2] * z,
            r1[0] * x + r1[1] * y + r1[2] * z,
            r2[0] * x + r2[1] * y + r2[2] * z,
            degree,
            order,
        )
        ax = r0[0] * gx + r1[0] * gy + r2[0] * gz
        ay = r0[1] * gx + r1[1] * gy + r2[1] * gz
        az = r0[2] * gx + r1[2] * gy + r2[2] * gz
        if third_bodies:
            for mu, (bx, by, bz) in ((MU_SUN, sun), (MU_MOON, moon)):
                dx, dy, dz = bx - x, by - y, bz - z
                d3 = (dx * dx + dy * dy + dz * dz) ** 1.5
                b3 = (bx * bx + by * by + bz * bz) ** 1.5
                ax += mu * (dx / d3 - bx / b3)
                ay += mu * (dy / d3 - by / b3)
                az += mu * (dz / d3 - bz / b3)
        if sunlight:
            sx, sy, sz = sun
            norm = math.sqrt(sx * sx + sy * sy + sz * sz)
            along = (x * sx + y * sy + z * sz) / norm
            off = x * x + y * y + z * z - along * along
            if along > 0 or off > R_EARTH * R_EARTH:  # not in the Earth's shadow
                dx, dy, dz = x - sx, y - sy, z - sz
                d = math.sqrt(dx * dx + dy * dy + dz * dz)
                k = srp * (AU / d) ** 2 / d
                ax += k * dx
                ay += k * dy
                az += k * dz
        return ax, ay, az

    def run(self, state, epochs, forces):
        """Positions at each of the first `epochs` 900 s marks, by fourth-order Runge-Kutta."""
        x, y, z, u, v, w, srp = state
        acc = self.acceleration
        h, half, sixth = STEP, STEP / 2, STEP / 6
        out = [(x, y, z)]
        node = 0
        for _ in range(epochs - 1):
            for _ in range(PER_EPOCH):
                a1, b1, c1 = acc(node, x, y, z, srp, forces)
                u2, v2, w2 = u + half * a1, v + half * b1, w + half * c1
                a2, b2, c2 = acc(node + 1, x + half * u, y + half * v, z + half * w, srp, forces)
                u3, v3, w3 = u + half * a2, v + half * b2, w + half * c2
                a3, b3, c3 = acc(node + 1, x + half * u2, y + half * v2, z + half * w2, srp, forces)
                u4, v4, w4 = u + h * a3, v + h * b3, w + h * c3
                a4, b4, c4 = acc(node + 2, x + h * u3, y + h * v3, z + h * w3, srp, forces)
                x += sixth * (u + 2 * u2 + 2 * u3 + u4)
                y += sixth * (v + 2 * v2 + 2 * v3 + v4)
                z += sixth * (w + 2 * w2 + 2 * w3 + w4)
                u += sixth * (a1 + 2 * a2 + 2 * a3 + a4)
                v += sixth * (b1 + 2 * b2 + 2 * b3 + b4)
                w += sixth * (c1 + 2 * c2 + 2 * c3 + c4)
                node += 2
            out.append((x, y, z))
        return out


def solve(a, b):
    n = len(b)
    a = [row[:] + [b[i]] for i, row in enumerate(a)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(a[r][i]))
        a[i], a[p] = a[p], a[i]
        for r in range(i + 1, n):
            f = a[r][i] / a[i][i]
            for c in range(i, n + 1):
                a[r][c] -= f * a[i][c]
    x = [0.0] * n
    for i in reversed(range(n)):
        x[i] = (a[i][n] - sum(a[i][c] * x[c] for c in range(i + 1, n))) / a[i][i]
    return x


def first_velocity(points, dt):
    """Slope at the first point of the polynomial through the first nine."""
    n = 9
    total = [0.0, 0.0, 0.0]
    for j in range(n):
        if j == 0:
            weight = -sum(1.0 / k for k in range(1, n))
        else:
            weight = 1.0 / j
            for k in range(1, n):
                if k != j:
                    weight *= k / (k - j)
        for axis in range(3):
            total[axis] += weight * points[j][axis] / dt
    return total


FULL = (4, 4, True, True)
# each row leaves something out of the full model
WHAT_MATTERS = (
    ("a perfectly round Earth alone", (0, 0, False, False)),
    ("+ the Earth's bulge (J2)", (2, 0, False, False)),
    ("+ the lumps in Earth's gravity, to 4x4", (4, 4, False, False)),
    ("+ the Sun and the Moon", (4, 4, True, False)),
    ("+ the push of sunlight (all)", FULL),
)


def fit(model, seen):
    """Least squares for position, velocity and sunlight factor over the first day of positions."""
    state = list(seen[0]) + first_velocity(seen, STEP * PER_EPOCH) + [1e-7]
    nudge = [10.0, 10.0, 10.0, 0.001, 0.001, 0.001, 1e-8]
    for _ in range(2):
        base = model.run(state, EPOCHS_PER_DAY, FULL)
        columns = []
        for i in range(7):
            moved = state[:]
            moved[i] += nudge[i]
            other = model.run(moved, EPOCHS_PER_DAY, FULL)
            columns.append([(o[k] - b[k]) / nudge[i] for o, b in zip(other, base) for k in range(3)])
        residual = [s[k] - b[k] for s, b in zip(seen, base) for k in range(3)]
        normal = [[sum(p * q for p, q in zip(ci, cj)) for cj in columns] for ci in columns]
        right = [sum(p * q for p, q in zip(ci, residual)) for ci in columns]
        state = [s + d for s, d in zip(state, solve(normal, right))]
    return state


def main(argv):
    data = pathlib.Path(argv[1])
    wanted = None
    if "--sats" in argv:
        wanted = argv[argv.index("--sats") + 1].split(",")
    what_matters = "--what-matters" in argv

    gravity = read_gravity(data / "EGM96.gfc")
    epochs, sats, bad = [], {}, set()
    for path in sorted(data.glob("*.SP3.gz")):
        e, s, b = read_sp3(path)
        epochs += e
        bad |= b
        for name, rows in s.items():
            sats.setdefault(name, []).extend(rows)
    days = len(epochs) // EPOCHS_PER_DAY
    assert all(abs(epochs[i + 1] - epochs[i] - STEP * PER_EPOCH) < 1e-6 for i in range(len(epochs) - 1))
    model = Model(epochs[0], days, gravity)
    rotations = [model.nodes[i * PER_EPOCH * 2][0] for i in range(len(epochs) - 1)]
    rotations.append(earth_fixed_from_j2000(epochs[-1]))

    for name in sorted(sats):
        if wanted and name not in wanted:
            continue
        if name in bad or len(sats[name]) != len(epochs):
            print(f"{name} left out: moved, predicted or missing in the input")
            continue
        # Earth-fixed to J2000 is the transpose of the rotation
        seen = [
            tuple(r[0][k] * p[0] + r[1][k] * p[1] + r[2][k] * p[2] for k in range(3))
            for r, p in zip(rotations, sats[name])
        ]
        state = fit(model, seen)
        # positions at every 900 s mark up to the last one in the files
        path = model.run(state, len(epochs), FULL)
        error = [math.dist(a, b) for a, b in zip(path, seen)]
        fit_rms = math.sqrt(sum(e * e for e in error[:EPOCHS_PER_DAY]) / EPOCHS_PER_DAY)
        day2 = max(error[EPOCHS_PER_DAY : 2 * EPOCHS_PER_DAY])
        day3 = max(error[2 * EPOCHS_PER_DAY :])
        bits = hashlib.sha256(b"".join(struct.pack("<3d", *p) for p in path)).hexdigest()[:16]
        print(
            f"{name} fit_rms_m={fit_rms:.3f} worst_day2_m={day2:.3f} worst_day3_m={day3:.3f} "
            f"sunlight={state[6]:.6e} bits={bits}"
        )
        if what_matters:
            for label, forces in WHAT_MATTERS:
                short = model.run(state, EPOCHS_PER_DAY, forces)
                worst = max(math.dist(a, b) for a, b in zip(short, seen))
                print(f"{name} after one day, {label}: off by up to {worst:.3f} m")
        sys.stdout.flush()


if __name__ == "__main__":
    main(sys.argv)
