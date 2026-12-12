#!/usr/bin/env python3
"""Finite part of the paper. Requires only Python 3.10+.
Default: verify the entire certificate, including the 24 interpolation values.
Optional --csv FILE writes a fresh table. The check never reads that table.
"""
import argparse
import csv
import math
from collections import deque
from itertools import combinations

EXCEPTIONS = {
    7:20, 8:31, 9:36, 10:0, 11:32, 12:94, 13:56, 14:28, 15:56,
    16:71, 17:168, 18:154, 19:64, 20:254, 21:244, 22:256, 24:123,
    25:36, 27:316, 31:28, 33:324
}
SMALL = {7: [(1,2,4), (2,2,3)], 8: [(1,3,4), (2,2,4), (2,3,3)]}

def require(condition, *details):
    if not condition:
        raise AssertionError(details)

def bfs(n, steps=(2,3)):
    row = [-1]*n
    row[0] = 0
    queue = deque([0])
    while queue:
        v = queue.popleft()
        for jump in steps:
            for u in ((v+jump)%n, (v-jump)%n):
                if row[u] == -1:
                    row[u] = row[v]+1
                    queue.append(u)
    require(min(row) >= 0, "disconnected", n, steps)
    return row

def resolves(row, W):
    n = len(row)
    return len({tuple(row[v-w] for w in W) for v in range(n)}) == n

def triples(row):
    n = len(row)
    hits = []
    tested = 0
    for a in range(1, n//3+1):
        for c in range(a, (n-a)//2+1):
            tested += 1
            if resolves(row, (0,a,a+c)):
                hits.append((a,c,n-a-c))
    return tested, hits

def rooted_four(row):
    # Bit j stands for the j-th pair on which the landmark 0 ties.
    n = len(row)
    pairs = [(x,y) for x,y in combinations(range(n),2) if row[x] == row[y]]
    miss = [sum(1 << j for j,(x,y) in enumerate(pairs) if row[x-w] == row[y-w])
            for w in range(n)]
    total = 0
    for i in range(1,n-2):
        for j in range(i+1,n-1):
            residual = miss[i] & miss[j]
            if residual:
                total += sum(not (residual & mask) for mask in miss[j+1:])
            else:
                total += n-1-j
    return total

def predicted(n):
    q,r = divmod(n,6)
    three_times = [6*q*q+162, 12*q+12, 4*q**3+60*q*q+248*q-636,
                   12*q*q+120*q+24, 4*q**3+36*q*q+251*q-429,
                   4*q**3+30*q*q+146*q+24][r]
    require(three_times % 3 == 0, "nonintegral",n)
    return three_times//3

def sample_table(data):
    for r in range(6):
        values = [data[6*q+r] for q in range(48,52)]
        # Newton interpolation at 48,49,50,51 in the binomial basis.
        delta = values.copy()
        coeff = []
        while delta:
            coeff.append(delta[0])
            delta = [y-x for x,y in zip(delta,delta[1:])]
        print("residue",r,"samples",values,"forward differences",coeff)
        for q in range(48,120):
            require(sum(t*math.comb(q-48,i) for i,t in enumerate(coeff))
                    == predicted(6*q+r),"Newton",r,q)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--csv", help="fresh output table")
    p.add_argument("--last", type=int, default=311,
                   help="largest order (default 311, use e.g. 33 for a short test)")
    args = p.parse_args()
    require(args.last >= 7,"last")
    data = {}
    exceptional = {}
    small_count = 0
    total = 0
    for n in range(7,args.last+1):
        row = bfs(n)
        for i,d in enumerate(row):
            t = min(i,n-i)
            require(d == (2 if t == 1 else (t+2)//3), "distance",n,i)
        if n < 30:
            k, hits = triples(row)
            small_count += k
            expected = SMALL.get(n, [(4,4,n-8)] if n>=22 and n%6==4 else [])
            require(hits == expected, "triple",n,hits,expected)
            if hits:
                print("order",n,"sorted gaps",hits)
        if n == 10:
            require(resolves(row,(0,1,2,3,4)), "ten")
        if n >= 30:
            h = 3*(n//6)
            W = [(0,1,2,h),(0,1,h-1,h),(0,1,2,6),(0,1,2,6),
                 (0,4,8),(0,1,2,6)][n%6]
            require(resolves(row, W),"construction",n,W)
        count = rooted_four(row)
        if n <= 25:
            direct = sum(resolves(row, (0,)+v) for v in combinations(range(1,n),3))
            require(count == direct, "direct",n,count,direct)
        total += math.comb(n-1,3)
        data[n] = count
        require(n*count % 4 == 0, "rooting",n)
        if count != predicted(n):
            exceptional[n] = count
        require(count == EXCEPTIONS.get(n,predicted(n)), "count",n,count)
    require(exceptional == {n:v for n,v in EXCEPTIONS.items() if n<=args.last},
            "exceptions",exceptional)
    if args.last >= 29:
        require(small_count == 703, small_count)
    print("normalized triples for 7 <= n <=",min(29,args.last),":",small_count)
    print("rooted 4-sets for 7 <= n <=",args.last,":", total)
    print("exceptions", exceptional)
    if args.last >= 311:
        sample_table(data)
    if args.csv:
        with open(args.csv,"w",newline="",encoding="utf-8") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(["n","rooted_four","all_four","rooted_polynomial","exception"])
            for n,count in data.items():
                writer.writerow([n,count,n*count//4,predicted(n),int(n in exceptional)])
    print("PASS" if args.last>=311 else "PARTIAL PASS (run through 311 for the full check)")

if __name__ == "__main__":
    main()
