"""Compare the two fresh CSV files, including the extra orders 312 through 360."""
import csv
from verify import require, predicted

def read_csv(filename):
    with open(filename, newline="", encoding="utf-8") as f:
        data = [{k:int(v) for k,v in row.items()} for row in csv.DictReader(f)]
        table = {row["n"]:row for row in data}
        require(len(data)==len(table),filename)
        return table

A = read_csv("counts.csv")
B = read_csv("crosscheck.csv")
require(set(A)==set(range(7,312)),"counts orders")
require(set(B)==set(range(7,361)),"crosscheck orders")
for n,v in B.items():
    target = A[n]["rooted_four"] if n in A else predicted(n)
    require(v["rooted_four"]==target,"four",n)
    threes = {7:9,8:12}.get(n,3 if n>=22 and n%6==4 else 0)
    require(v["rooted_three"]==threes,"three",n,v,threes)
print("PASS: rooted triples through 360, rooted four-sets compared through 311,")
print("and the polynomial formula independently rechecked at all 49 orders 312..360.")
