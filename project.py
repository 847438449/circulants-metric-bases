#!/usr/bin/env python3
"""An unbounded check of the complete triple classification via islpy.

Project *all* colliding pairs onto the parameters of sorted gaps.
The input contains no list of candidate collisions and no cutoff in n.
"""
import islpy as isl
from itertools import product

def pairs(condition):
    return isl.Set("{ [n,a,c,x,y] : "+condition+" }")

def parameters(condition):
    return isl.Set("{ [n,a,c] : "+condition+" }")

def separation(u,w,s):
    # 0 <= u,w < n. Restrict the choice of a lift by 2*s <= n.
    return (f"(0 <= 2*{s} <= n and ({s}={u}-({w}) or {s}=({w})-{u} "
            f"or {s}={u}-({w})+n or {s}=({w})-{u}+n))")

def tie(w):
    # The second disjunct is exactly the full class at graph distance two.
    same = ("((s!=1 and t!=1 and floor((s+2)/3)=floor((t+2)/3)) or "
            "((s=1 or 4<=s<=6) and (t=1 or 4<=t<=6)))")
    return pairs(f"exists s,t : {separation('x',w,'s')} and "
                 f"{separation('y',w,'t')} and {same}")

def project(S):
    return S.project_out(isl.dim_type.set,3,2).coalesce()

def empty(S,label):
    if not S.is_empty():
        raise RuntimeError((label,S.sample_point()))

def main():
    print("islpy",isl.__version__)
    S = pairs("7<=n and 1<=a<=c and a+2c<=n and 0<=x<y<n")
    domain = project(S)
    for w in ("0","a","a+c"):
        S = S.intersect(tie(w)).coalesce()
        print("unresolved at landmarks through",w,"pieces",S.n_basic_set())
    bad = project(S)
    print("projected pieces",bad.n_basic_set())
    claimed = parameters(
        "(n=7 and ((a=1 and c=2) or (a=2 and c=2))) or "
        "(n=8 and ((a=1 and c=3) or (a=2 and (c=2 or c=3)))) or "
        "(n>=22 and n%6=4 and a=c=4)")
    empty(claimed.subtract(domain), "out of range")
    empty(claimed.intersect(bad), "a claimed triple fails")
    rest = domain.subtract(claimed)
    # Reparameterization by residues controls intermediate expression size.
    # Every integer triple (n,a,c) lies in exactly one of these 27 charts.
    for i,j,k in product(range(3),repeat=3):
        M = isl.Map("{ [u,v,w] -> [n,a,c] : n=3u+%d and a=3v+%d and c=3w+%d }"
                    % (i,j,k))
        ruled_out = bad.apply(M.reverse()).compute_divs().coalesce()
        empty(rest.apply(M.reverse()).subtract(ruled_out),
              ("unlisted resolving triple in chart",i,j,k))
    print("PASS: domain, sufficiency and all 27 necessity checks, every n >= 7.")

if __name__=="__main__":
    main()
