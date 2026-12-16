#!/usr/bin/env python3
"""Deterministic schedules in the proved dense interval."""
from collections import Counter
from itertools import combinations
import argparse
import csv
import random

def construction(t,n):
    a=t+1
    if a<32 or not a+2<=n<=2*a:
        raise ValueError("require t >= 31 and t+3 <= n <= 2t+2")
    if n<2*a:
        h=a
        l=n-h
        r=a+1-l
        cross=[(i,l+j) for i in range(l) for j in range(h)]
        internal={tuple(sorted((i,(i+s)%h))) for i in range(h) for s in range(1,r//2+1)}
        if r%2:
            if h%2==0:
                internal.update((i,i+h//2) for i in range(h//2))
            else:
                cycle=[(i*(h//2))%h for i in range(h)]
                internal.update(tuple(sorted((cycle[i],cycle[i+1]))) for i in range(0,h-1,2))
                internal.add(tuple(sorted(cycle[-2:])))
    else:
        h=a+1
        l=a-1
        cross=[(i,l+j) for i in range(l) for j in range(h) if i!=j]
        internal={tuple(sorted((i,(i+1)%h))) for i in range(h)}
        count=l+(a%2==0)
        internal.update((i,i+count//2) for i in range(count//2))
    edges=cross+[(l+i,l+j) for i,j in sorted(internal)]
    return edges,l

def optimum(t,n):
    a=t+1
    return (a*(n+1)+1)//2 + (n==2*a and a%2==0)

def verify():
    total=0
    for a in range(32,81):
        for n in range(a+2,2*a+1):
            edges,l=construction(a-1,n)
            cnt=Counter(tuple(sorted(e)) for e in edges)
            deg=Counter(v for e in edges for v in e)
            assert len(cnt)==len(edges)==optimum(a-1,n)
            assert all(0<=u<v<n for u,v in edges)
            assert all(deg[u]+deg[v]-2*cnt[u,v]>=2*a-1 for u,v in combinations(range(n),2))
            assert all(deg[i]==a for i in range(l))
            assert all(a+1<=deg[i]<=a+2 for i in range(l,n))
            total+=1
    print(f'{total:,} graphs: order, size, degrees, simplicity, and all pair-swap distances checked')
    rng=random.Random(418)
    checked=0
    for a in (32,33,49,64):
        for n in sorted({a+2,a+3,a+a//3,2*a-3,2*a-2,2*a-1,2*a}):
            edges,l=construction(a-1,n)
            # Plausible hard cases: two sign shores and a small or large balanced perturbation.
            originals=[[1 if i<l else -1 for i in range(n)], [0]*n]
            for j in range(100):
                support=rng.sample(range(n),rng.randint(1,n))
                for original in originals:
                    z=original[:]
                    for i in support:z[i]=rng.randint(-3,3)
                    z[support[-1]]-=sum(z)
                    if any(z):
                        assert sum(z[u]+z[v]!=0 for u,v in edges)>=2*a-1
                        checked+=1
    print(f'{checked:,} synthetic nonzero balanced difference vectors checked (not exhaustive)')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--t',type=int);p.add_argument('--n',type=int)
    p.add_argument('--csv');p.add_argument('--verify',action='store_true')
    args=p.parse_args()
    if args.verify:verify()
    if args.csv:
        edges,l=construction(args.t,args.n)
        with open(args.csv,'w',newline='') as f:
            w=csv.writer(f);w.writerow(('u','v'));w.writerows(edges)
        print(f'{len(edges)} measurements written to {args.csv}')
