#!/usr/bin/env python3
"""Direct generators for the two bands in sides-zh.md (edge multiplicities)."""
import argparse
import csv
from itertools import combinations
from math import comb

def graph(n, layers, offset):
    if layers < 1 or offset == 0 or offset > 1:
        raise ValueError("require positive layers and an offset < 0 or equal to 1")
    if (offset == 1 and n < 12) or (offset < 0 and n < -2*offset+6):
        raise ValueError("n is outside the proven range")
    w = {e: layers for e in combinations(range(n), 2)}
    def edit(u,v,d): w[tuple(sorted((u,v)))]+=d
    if offset < 0:
        s = -offset
        odd = ((s-1)*n+s+1)%2
        k = s+1-odd
        h = n-k
        F = set(combinations(range(k),2))
        F.update(tuple(sorted((k+i,k+(i+d)%h))) for i in range(h) for d in range(1,(s-1)//2+1))
        if s%2==0:
            F.update((k+i,k+i+h//2) for i in range(h//2))
        if odd:
            for i in range(s//2):
                u,v=k+i,k+i+h//2
                F.remove((u,v));F.add((2*i,u));F.add((2*i+1,v))
        for u,v in F:edit(u,v,-1)
    else:
        p=0
        def A(p):return layers*p*(p-1)+5*p
        while A(p)+2<2*n:p+=2
        exceptional=A(p)<2*n
        D=n-5*p//2-int(exceptional)
        C=[[0]*p for _ in range(p)];deg=[0]*p;left=D
        for u,v in combinations(range(p),2):
            x=min(left,layers);left-=x
            C[u][v]=C[v][u]=x;deg[u]+=x;deg[v]+=x
        assert left==0
        while max(deg)-min(deg)>1:
            u=deg.index(max(deg));v=deg.index(min(deg))
            j=next(j for j in range(p) if j not in (u,v) and C[u][j]>C[v][j])
            C[u][j]-=1;C[j][u]-=1;C[v][j]+=1;C[j][v]+=1
            deg[u]-=1;deg[v]+=1
        for u,v in combinations(range(p),2):edit(u,v,-C[u][v])
        order=sorted(range(p),key=lambda u:(-deg[u],u))
        if exceptional:edit(order[0],p,1)
        for i,v in enumerate(range(p+int(exceptional),n)):
            edit(order[(2*i)%p],v,1);edit(order[(2*i+1)%p],v,1)
    return w

def verify():
    cases=checks=support=0
    def test(n,lam,offset):
        nonlocal cases,checks,support
        w=graph(n,lam,offset)
        deg=[0]*n;dd=[0]*n
        for (u,v),z in w.items():
            assert z>=0
            deg[u]+=z;deg[v]+=z
            dd[u]+=max(lam-z,0);dd[v]+=max(lam-z,0)
        dist=2*(lam*(n-2)+offset)+1
        assert min(deg[u]+deg[v]-2*z for (u,v),z in w.items())>=dist
        if offset<0:
            s=-offset;target=lam*comb(n,2)-((s-1)*n+s+1)//2
        else:
            p=0
            while lam*p*(p-1)+5*p+2<2*n:p+=2
            target=lam*comb(n,2)+n+p//2
        assert sum(w.values())==target
        for h in range(3,n+1):
            k=lam*(h*(n-h)+comb(h,2)-(h*h)//4)-min(h*max(dd),sum(dd)//2)
            assert k>=dist
            support+=1
        cases+=1;checks+=len(w)
    for lam in (1,2,5,20,101):
        for n in range(12,101):test(n,lam,1)
        for s in range(1,16):
            for n in range(2*s+6,2*s+18):test(n,lam,-s)
    assert sum(graph(33,1,-1).values())==527
    assert sum(graph(33,1,1).values())==565
    assert sum(graph(17,1,1).values())==155
    print(f"{cases:,} schedules, {checks:,} swap constraints, and {support:,} support bounds checked.")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--n',type=int);p.add_argument('--layers',type=int,default=1)
    p.add_argument('--offset',type=int,default=1);p.add_argument('--csv');p.add_argument('--verify',action='store_true')
    a=p.parse_args()
    if a.verify:verify()
    if a.csv:
        w=graph(a.n,a.layers,a.offset)
        with open(a.csv,'w',newline='') as f:
            out=csv.writer(f);out.writerow(('u','v','multiplicity'))
            out.writerows((u,v,m) for (u,v),m in w.items() if m)
        print(f'{sum(w.values())} measurements written to {a.csv}')
if __name__=='__main__': main()
