#!/usr/bin/env python3
import argparse, csv, itertools, math
from collections import Counter

def schedule(n, lam):
    if n<12 or lam<1: raise ValueError("require n>=12, layers>=1")
    p=n%2
    while lam*p*(p+1)+3*p+4<n:p+=2
    k=p+1
    rem=(n-3*k-1)//2
    assert rem>=0
    w={(i,j):lam for i in range(n) for j in range(i+1,n)}
    d=[0]*k
    for i,j in itertools.combinations(range(k),2):
        x=min(lam,rem);w[i,j]-=x;d[i]+=x;d[j]+=x;rem-=x
    assert rem==0
    v=k+1
    for i,j in enumerate(d):
        for _ in range(2+j):
            w[i,v]+=1
            v+=1
    assert v==n
    return p,w

def verify():
    cases=0
    for n in range(12,101):
        for lam in (1,2,3,4,7,20,101):
            p,w=schedule(n,lam)
            deg=[0]*n
            for (i,j),m in w.items():
                deg[i]+=m;deg[j]+=m
            goal=2*lam*(n-2)+1
            assert sum(w.values())==lam*math.comb(n,2)+(n+p)//2
            assert p<2 or lam*(p-2)*(p-1)+3*(p-2)+4<n
            assert min(deg[i]+deg[j]-2*m for (i,j),m in w.items())==goal
            cases+=1
    print(f"{cases} schedules: exact sizes, parity and all pair-swap distances verified")
    total=0
    for n,lam in ((12,1),(12,2),(12,3),(13,1)):
        _,w=schedule(n,lam)
        E=[(i,j,m) for (i,j),m in w.items() if m]
        count=0; minimum=sum(w.values())
        for z in itertools.product((-1,0,1),repeat=n-1):
            last=-sum(z)
            if abs(last)>1 or (not last and all(v==0 for v in z)):continue
            z=z+(last,)
            if next(x for x in z if x)!=1: continue
            count+=1
            minimum=min(minimum,sum(m for i,j,m in E if z[i]+z[j]))
        assert minimum==2*lam*(n-2)+1
        print(f"n={n}, layers={lam}: {count:,} binary difference classes, min distance {minimum}")
        total+=count
    print(f"{total:,} total binary difference classes verified (up to sign)")

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--n',type=int)
    p.add_argument('--layers',type=int,default=1)
    p.add_argument('--csv')
    p.add_argument('--verify',action='store_true')
    a=p.parse_args()
    if a.verify:verify()
    if a.csv:
        q,w=schedule(a.n,a.layers)
        with open(a.csv,'w',newline='') as f:
            out=csv.writer(f);out.writerow(('u','v','multiplicity'))
            for (i,j),x in w.items():
                if x:out.writerow((i,j,x))
        print('p =',q, 'measurements =',sum(w.values()))

if __name__=='__main__':main()
