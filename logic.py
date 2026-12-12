"""Independent unbounded linear-integer checks for the C_n(2,3) result.
Requires z3-solver. No quantifier instantiation, finite cut-off or timeout.
Run: python logic.py [--emit DIRECTORY]
"""
from argparse import ArgumentParser
from pathlib import Path
from z3 import And, Or, If, Ints, SolverFor, unsat, get_version_string

parser = ArgumentParser(description=__doc__)
parser.add_argument("--emit", type=Path, help="write standalone SMT-LIB queries")
out = parser.parse_args().emit
if out:
    out.mkdir(parents=True, exist_ok=True)
print("Z3", get_version_string())
q, a, c, x, y = Ints('q a c x y')
b = a + c
h = 3*q

def D(i, w, n):
    u = If(i >= w, i-w, w-i)
    t = If(2*u <= n, u, n-u)
    return If(t == 1, 2, (t+2)/3)

def prove(name, *conditions):
    s = SolverFor("QF_LIA")
    s.add(*conditions)
    if out:
        (out/(name + ".smt2")).write_text("(set-logic QF_LIA)\n" + s.to_smt2())
    answer = s.check()
    if answer != unsat:
        raise RuntimeError((name, answer, s.model() if str(answer) == 'sat' else s.reason_unknown()))
    print(name, "UNSAT", flush=True)

for r in range(6):
    n = 6*q+r
    # In the normalized sector every tested offset has |i-w| <= n.
    T = [0, a, b]
    pairs = [(a+2,a+3), (a+4,a+5), (a-3,a-2), (-5,-4), (-3,-2),
             (-1,4), (-2,3), (-4,6), (-3,2), (-3,3), (-4,1),
             (-1,5), (b+2,b+3), (b-1,b+1), (h,h+1), (h+3,h+4)]
    sector = And(q >= 5, a >= 1, a <= c, b+c <= n)
    prove(f"domain_{r}", sector, Or(*[
       Or(i-j>=n,j-i>=n,i==j, *[Or(v-w>n,w-v>n) for v in (i,j) for w in T])
       for i,j in pairs]))
    tests = [Or(*[D(i,w,n)!=D(j,w,n) for w in T]) for i,j in pairs]
    excluded = Or(a != 4,c != 4) if r == 4 else True
    prove(f"necessary_{r}", sector, excluded, *tests)
    W = [[0,1,2,h],[0,1,h-1,h],[0,1,2,6],[0,1,2,6],
         [0,4,8],[0,1,2,6]][r]
    prove(f"sufficient_{r}", q>=5, 0<=x, x<y, y<n,
          *[D(x,w,n)==D(y,w,n) for w in W])
print("PASS: all 18 queries are unsatisfiable.")
