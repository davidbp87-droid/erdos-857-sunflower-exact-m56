#!/usr/bin/env python3
"""Generate DIMACS CNFs for the UNSAT sides m(n,k) <= target, i.e. no
k-sunflower-free family of size >= target, for (n,k,target) in
(5,5,29),(6,5,52),(6,6,60),(7,6,112).  Stdlib only.
Encoding: variable s+1 for each subset s of [n]; one clause forbidding
each k-sunflower (core/petal pattern enumeration, as in search.py);
totalizer cardinality constraint sum >= target (Bailleux-Boufkhad,
both directions).  Added 2026-12-25 so the UNSAT results carry DRAT
certificates (proofs/*.drat, binary DRAT from CaDiCaL 3.1.1, checked
with drat-trim: s VERIFIED for all four).  Regenerate + check:
  python3 code/make_cnf.py
  cadical proofs/m76_t112.cnf proofs/m76_t112.drat   # UNSAT
  drat-trim proofs/m76_t112.cnf proofs/m76_t112.drat # s VERIFIED
"""
import itertools, os
HERE=os.path.dirname(os.path.abspath(__file__))
class Enc:
    def __init__(self,top): self.top=top; self.clauses=[]
    def new(self): self.top+=1; return self.top
    def _merge(self,A,B,cap):
        la,lb=len(A),len(B); m=min(cap,la+lb)
        O=[self.new() for _ in range(m)]
        for i in range(la+1):
            for j in range(lb+1):
                if i+j>m: continue
                if i+j>=1:
                    c=[]
                    if i>=1: c.append(-A[i-1])
                    if j>=1: c.append(-B[j-1])
                    c.append(O[i+j-1]); self.clauses.append(c)
                if i+j+1<=m:
                    c=[-O[i+j]]
                    if i<la: c.append(A[i])
                    if j<lb: c.append(B[j])
                    self.clauses.append(c)
        return O
    def _build(self,lits,cap):
        if len(lits)==1: return [lits[0]]
        h=len(lits)//2
        return self._merge(self._build(lits[:h],cap),self._build(lits[h:],cap),cap)
    def atleast(self,lits,k):
        O=self._build(lits,k); self.clauses.append([O[k-1]])
def main():
    out=os.path.join(HERE,"..","proofs"); os.makedirs(out,exist_ok=True)
    for n,k,target in [(5,5,29),(6,5,52),(6,6,60),(7,6,112)]:
        sun=set()
        for pat in itertools.product(range(k+2),repeat=n):
            sets=[0]*k
            for i,p in enumerate(pat):
                if p==0:
                    for j in range(k): sets[j]|=1<<i
                elif p<=k: sets[p-1]|=1<<i
            if len(set(sets))==k: sun.add(tuple(sorted(sets)))
        e=Enc(1<<n); e.clauses=[[-(s+1) for s in q] for q in sorted(sun)]
        e.atleast(list(range(1,(1<<n)+1)),target)
        path=os.path.join(out,f"m{n}{k}_t{target}.cnf")
        with open(path,"w") as f:
            f.write(f"p cnf {e.top} {len(e.clauses)}\n")
            for c in e.clauses: f.write(" ".join(map(str,c))+" 0\n")
        print(path,"sunflowers",len(sun),"vars",e.top,"clauses",len(e.clauses))
if __name__=="__main__": main()
