#!/usr/bin/env python3
"""Exact values for C_n(2,3) from the paper, with no graph expansion.
Keep verify.py beside this file. No external package required.
Usage: python landmarks.py 7 9 10 22 301 302 303 1000000000000
"""
from fractions import Fraction
from math import comb
from argparse import ArgumentParser
from verify import predicted, EXCEPTIONS

def basis(n):
    if n < 7:
        raise ValueError("C_n(2,3) is considered for n >= 7.")
    special = {7:(0,1,3), 8:(0,1,4), 9:(0,1,2,4), 10:(0,1,2,3,4),
               11:(0,1,3,4), 16:(0,1,2,6)}
    if n in special:
        return special[n]
    q,r = divmod(n,6)
    if r==4:
        return (0,4,8)
    if r==0:
        return (0,1,2,3*q)
    if r==1:
        return (0,1,3*q-1,3*q)
    return (0,1,2,6)

def stats(n):
    W = basis(n)
    rooted = EXCEPTIONS.get(n,predicted(n))
    total = n*rooted//4
    return {"n":n,"dimension":len(W),"one_basis":W,
            "all_resolving_triples":{7:21,8:32}.get(n,n if len(W)==3 else 0),
            "rooted_resolving_four_sets":rooted,"all_resolving_four_sets":total,
            "four_set_success_probability":str(Fraction(total,comb(n,4)))}

if __name__=="__main__":
    import json
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("orders",nargs="+",type=int)
    for n in parser.parse_args().orders:
        print(json.dumps(stats(n)))
