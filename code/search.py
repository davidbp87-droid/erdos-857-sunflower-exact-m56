import sys, itertools, time
from pysat.solvers import Cadical195
from pysat.card import CardEnc, EncType
n=int(sys.argv[1]); k=int(sys.argv[2]); target=int(sys.argv[3])
sun=set()
for pat in itertools.product(range(k+2),repeat=n):
    sets=[0]*k
    for i,p in enumerate(pat):
        if p==0:
            for j in range(k): sets[j]|=1<<i
        elif p<=k: sets[p-1]|=1<<i
    if len(set(sets))==k: sun.add(tuple(sorted(sets)))
clauses=[[-(s+1) for s in q] for q in sun]
top=1<<n
enc=CardEnc.atleast(lits=list(range(1,(1<<n)+1)),bound=target,top_id=top,encoding=EncType.totalizer)
clauses+=enc.clauses; top=max(top,enc.nv)
print('n',n,'k',k,'target',target,'sunflowers',len(sun),'vars',top,'clauses',len(clauses),flush=True)
t0=time.time()
with Cadical195(bootstrap_with=clauses) as solver:
    solver.set_phases([(s+1) if bin(s).count('1')>=n//2 else -(s+1) for s in range(1<<n)])
    sat=solver.solve()
    print('SAT' if sat else 'UNSAT','time',round(time.time()-t0,2),flush=True)
    if sat:
        model=set(solver.get_model())
        fam=[s for s in range(1<<n) if s+1 in model]
        print('size',len(fam),fam)
