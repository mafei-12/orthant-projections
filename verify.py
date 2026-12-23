"""Checks for the orthant projection paper. Uses only the Python standard library.
Run: python verify.py --max-n 24
Optional independent hull check: python verify.py --hulls (NumPy and SciPy).
All formulas for the constants and all planar areas use integer/rational arithmetic.
"""

import argparse
from fractions import Fraction as F
from functools import cache
from itertools import product
from math import comb, exp, factorial as fac, pi, sqrt
from operator import add


def hull(points):
    """Monotone chain for lattice or rational points."""
    points = sorted(set(map(tuple, points)))
    def half(seq):
        out = []
        for x, y in seq:
            while len(out) >= 2:
                (a, b), (c, d) = out[-2:]
                if (c-a)*(y-b) > (d-b)*(x-a):
                    break
                out.pop()
            out.append((x, y))
        return out[:-1]
    return half(points) + half(reversed(points))


def area(points):
    p = hull(points)
    return abs(sum(F(a*d-b*c, 2) for (a, b), (c, d)
                   in zip(p, p[1:] + p[:1])))


def image_pair(weights):
    """Block image of a product of diamonds, with and without sign changes."""
    vert = [(0, 0), (1, 0), (0, 1)]
    pos, full = [(0, 0)], [(0, 0)]
    for (a, b), weight in zip(vert, weights, strict=True):
        if not weight:
            continue
        pos_block = [(weight*(x-a), weight*(y-b)) for x, y in vert]
        full_block = pos_block + [(-x, -y) for x, y in pos_block]
        pos = hull(tuple(map(add, p, q)) for p, q in product(pos, pos_block))
        full = hull(tuple(map(add, p, q)) for p, q in product(full, full_block))
    return pos, full


def rational_checks():
    p, q = image_pair((1, 1, 0))
    assert (area(p), area(q)) == (2, 10)
    # Check the half-plane description independently of the shoelace calculation.
    normals = [(1, 0, 2), (1, 1, 2), (1, -1, 3), (1, 2, 3)]
    lines = [(a, b, t*c) for a, b, c in normals for t in (-1, 1)]
    corners = set()
    for (a,b,c),(e,f,g) in product(lines, repeat=2):
        det = a*f-b*e
        if not det:
            continue
        x,y = F(c*f-b*g, det), F(a*g-e*c, det)
        if all(abs(i*x+j*y) <= k for i,j,k in normals):
            corners.add((x,y))
    assert corners == set(q)
    first = [(1,0),(0,1),(-1,0),(0,-1)]
    second = [(-1,0),(-1,1),(1,0),(1,-1)]
    sums = {(x+u,y+v) for (x,y),(u,v) in product(first,second)}
    assert corners <= sums
    assert all(abs(i*x+j*y) <= k for x,y in sums for i,j,k in normals)
    assert 3*2-(-1)**2 == 5  # det(T T^t), the squared area scale
    assert F(5*9**2,10**2) > 4  # permutation-invariant example
    print("Four-dimensional example. Positive hull", p, "area", area(p))
    print("Four-dimensional example. Full hull    ", q, "area", area(q))
    p, q = image_pair((1, 1, 1))
    assert (area(p), area(q)) == (F(9, 2), 24)
    assert area(q)/area(p) == F(16, 3)
    print("Six-dimensional example. Ratio", area(q)/area(p))
    count = 0
    for i in range(13):
        for j in range(13-i):
            w = [i, j, 12-i-j]
            p, q = image_pair(w)
            assert area(q)/area(p) == 6 - 2*sum(F(t, 12)**2 for t in w)
            count += 1
    print("Planar ratios checked exactly for", count, "barycentric vectors.")


@cache
def moment(q, k, j):
    """E[(q+U_1+...+U_k)^j] by repeated integration on the unit cube."""
    return F(fac(j)*sum((-1)**(k-h)*comb(k, h)*(q+h)**(k+j)
                        for h in range(k+1)), fac(j+k))


@cache
def sharp(n):
    """Exact rational constant for simplex images via facet integration."""
    if n == 1:
        return F(2)
    d = n + 1
    total = F(0)
    for k in range(d-1):
        for q in range(1, (d-k)//2 + 1):
            p = d - k - q
            moment_sum = sum((-1)**j * comb(q-1, j) * d**(q-1-j) *
                             moment(q, k, p-1+j) for j in range(q))
            assert moment_sum > 0
            mult = comb(d, k) * comb(d-k, q) * (1 if p == q else 2)
            total += F(mult*(2*d-k)*2**k, fac(p-1)*fac(q-1)) * moment_sum
    return total * F(fac(d-2), 2*d**(d-1))


def main_term(n):
    t = (sqrt(5)-1)/2
    rho = 2*(1+1/t)*exp(t-1)
    a, b = (13+8*t)/3, 2/t-1
    return rho**(n+1)/(t*sqrt(2*pi*(n+1)*a*b))


def independent_hulls():
    """No facet formula used to generate any points in this test."""
    import numpy as np
    from scipy.spatial import ConvexHull
    for n in range(2, 6):
        simplex = np.vstack((np.zeros(n), np.eye(n)))
        vertices = np.zeros((1, n))
        for i in range(n+1):
            edges = np.delete(simplex, i, axis=0) - simplex[i]
            block = np.vstack((edges, -edges))
            cloud = (vertices[:, None] + block[None]).reshape(-1, n)
            cloud = np.unique(cloud, axis=0)
            vertices = cloud[ConvexHull(cloud).vertices]
        value = fac(n)*ConvexHull(vertices).volume/(n+1)**n
        assert abs(value/float(sharp(n))-1) < 1e-9
        # Qhull may keep redundant points on flat faces. Count exposed points
        # using the exact integer characterization in the zero-sum coordinates.
        v = np.column_stack((-vertices.sum(axis=1), vertices)).astype(int)
        assert np.all(np.maximum(np.abs(v)-1, 0).sum(axis=1) <= n+1)
        exposed = (((v > 1).sum(axis=1) == 1) &
                   ((v < -1).sum(axis=1) == 1) &
                   ((np.abs(v) == 1).sum(axis=1) == n-1))
        assert exposed.sum() == (n+1)*n*2**(n-1)
        print("hull n=%d exposed=%d ratio=%.12g" % (n, exposed.sum(), value))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-n", type=int, default=24)
    parser.add_argument("--hulls", action="store_true")
    args = parser.parse_args()
    rational_checks()
    assert [sharp(i) for i in (2, 3, 4)] == [F(16, 3), F(127, 8), F(6208, 125)]
    if args.hulls:
        independent_hulls()
    print("n  C_n  C_n^(1/n)   C_n/main_term   exact_fraction")
    for n in range(2, args.max_n+1):
        v = sharp(n)
        assert 2**n < v < comb(2*n, n)
        print(f"{n}  {float(v):.10g}  {float(v)**(1/n):.9f}  "
              f"{float(v)/main_term(n):.9f}  {v}")


if __name__ == "__main__":
    main()
