"""Test all displayed constructions and counts against graph searches."""
from landmarks import stats
from verify import bfs, require, resolves
import csv

with open("crosscheck.csv",encoding="utf-8") as f:
    data = list(csv.DictReader(f))
require([int(row['n']) for row in data]==list(range(7,361)))
for row in data:
    n = int(row["n"])
    s = stats(n)
    W = tuple(s["one_basis"])
    require(len(W)==len(set(W)) and 0<=min(W)<=max(W)<n,n,W)
    require(resolves(bfs(n),W),n,W)
    require(3*s["all_resolving_triples"]==n*int(row["rooted_three"]),n,s)
    require(4*s["all_resolving_four_sets"]==n*int(row["rooted_four"]),n,s)
    require(len(W)==(3 if int(row["rooted_three"]) else 4 if int(row["rooted_four"]) else 5),n,W)
print("PASS: basis, dimension, triple and four-set counts for 7 <= n <= 360.")
