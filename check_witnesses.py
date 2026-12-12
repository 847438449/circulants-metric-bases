"""Check every claimed common distance vector in Section 2.1 for unbounded u."""
import z3 as z
u = z.Int("u")
def distance(i,w,n):
    v = z.If(i>=w,i-w,w-i)
    v = z.If(2*v<=n,v,n-v)
    return z.If(v==1,2,(v+2)/3)

count = 0
def test(a,delta,xy,vector):
    global count
    c = 3*u + (0 if a==2 else 2)
    b = a+c
    n = b+c+delta
    i,j = xy if xy else (b+2,b+3)
    solver = z.SolverFor("QF_LIA")
    errors = [i==j,i-j>=n,j-i>=n]
    for v in (i,j):
        for w,t in zip((0,a,b),vector):
            errors.extend([v-w>n,w-v>n,distance(v,w,n)!=t])
    solver.add(c>=7,n>=30,z.Or(*errors))
    result = solver.check()
    if result != z.unsat:
        raise RuntimeError((a,delta,result,solver.model() if result==z.sat else ""))
    count+=1

test(1,0,(-2,3),(1,1,u))
test(1,3,(-3,2),(1,2,u+1))
test(2,0,(-4,6),(2,2,u-1))
test(2,3,(-3,3),(1,2,u))
test(2,6,(-4,1),(2,2,u+1))
test(4,0,(-1,5),(2,2,u+1))
test(4,3,(-2,3),(1,2,u+1))
for a,d in [(1,6),(1,9),(4,6),(4,9),(4,12)]:
    v = u+2 if a==1 or d==6 else u+3
    test(a,d,None,(v,u+2,1))
print(f"PASS: {count} unbounded witness vectors.")
