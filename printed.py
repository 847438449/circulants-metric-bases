"""Execute the exact code printed in the paper and compare all 305 rows."""
from pathlib import Path
import csv

# The function is transcribed literally here to keep execution independent
# of any changes a reader might make to the typesetting source.
def count(n):
    t = [min(i, n-i) for i in range(n)]
    d = [2 if a == 1 else (a+2)//3 for a in t]
    pairs = [(i, j) for j in range(n) for i in range(j)
             if d[i] == d[j]]
    M = [sum(1 << h for h, (i,j) in enumerate(pairs)
             if d[i-w] == d[j-w]) for w in range(n)]
    return sum((M[i] & M[j] & M[l]) == 0
               for i in range(1,n) for j in range(i+1,n)
               for l in range(j+1,n))

if __name__=="__main__":
    text = Path('circulants.tex').read_text(encoding='utf-8')
    printed = text.split(r'\begin{verbatim}')[1].split(r'\end{verbatim}')[0].strip()
    if printed not in Path(__file__).read_text(encoding="utf-8"):
        raise ValueError("code differs from paper")
    with open("counts.csv",encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if [int(row['n']) for row in rows] != list(range(7,312)):
        raise ValueError("orders")
    for row in rows:
        n = int(row['n'])
        if int(row['rooted_four']) != count(n):
            raise ValueError(n)
    print("PASS: literal printed function agrees on all 305 orders.")
