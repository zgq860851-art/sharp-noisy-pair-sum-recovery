#!/usr/bin/env python3
"""Generate optimal fixed-total noisy pair-sum measurements, t >= 3.
CSV vertices are numbered 0 through n-1. Zero randomness, no seed tables.
The theorem's sufficient condition is n >= bound(t); smaller n is accepted
when this particular branch admits the same block construction.
"""
import argparse, csv
from collections import Counter
from itertools import combinations

def bound(t):
    a = t+1; c=max(1,a-4); d=2*a+1
    return d*((6*a-2+c-1)//c)+12*a-4

def block(a,b):
    h=a+b
    p={i:(i+b)%h for i in range(a)}
    rows=[]
    for i in range(h+1):
        missing={((i+j)%h) if i<h else j for j in range(b)}
        rows.append([v for v in range(h) if v not in missing])
    return rows,p

def construction(t,n,B):
    if t<3 or (B is not None and B<1): raise ValueError("require t >= 3, B >= 1 or real")
    a=t+1; d=2*a+1; c=max(1,a-4)
    m0=(a*(a+1)*n+d-1)//d
    q0=d*m0-a*(a+1)*n
    D0=(n-4*q0)//d
    q=q0+d*(q0<=a-2 and (B is None or B>=D0-1))
    k=(2*q+c-1)//c
    if (n-4*q)%d: raise AssertionError("residue")
    num=(n-4*q)//d
    if num<max(1,k) or (n-4*q)//d<2 or n<4*a:
        raise ValueError("this block construction does not certify the requested small case")
    b=[min(c,2*q-i*c) for i in range(k)]+[0]*(num-k)
    lows=[]; highs=[]; v=0
    for x in b:
        h=a+x
        lows.append(list(range(v,v+h+1))); v+=h+1
        highs.append(list(range(v,v+h))); v+=h
    edges=[]; ports=[]; deficient=[]
    for i,x in enumerate(b):
        rows,p=block(a,x)
        P=set(p.items())
        j=(i+1)%num
        edges.extend((lows[i][u],highs[i][w]) for u,row in enumerate(rows) for w in row if (u,w) not in P)
        nxt={u:(u+b[j])%(a+b[j]) for u in range(a)}
        ports.extend((lows[i][u],highs[j][nxt[u]]) for u in p)
        deficient.extend(highs[i][:x])
    cross=edges+ports
    inside=list(zip(deficient[::2],deficient[1::2]))
    assert v==n and len(cross)+len(inside)==m0+(q!=q0)
    return cross,inside,lows,highs,q

def checks():
    for a in (4,5,6):
        for b in range(max(1,a-4)+1):
            rows,p=block(a,b); h=a+b
            E=[(u,h+1+w) for u,row in enumerate(rows) for w in row if (u,w) not in p.items()]
            N=2*h+1
            mins=[N*N]*(N//2+1)
            for mask in range(1,1<<(N-1)):
                k=min(mask.bit_count(),N-mask.bit_count())
                d=sum(((mask>>u)^(mask>>w))&1 for u,w in E)
                mins[k]=min(mins[k],d)
            assert mins[1]>=a-1 and min(mins[2:])>=a
            print(f'block a={a} b={b}: min cuts by shore size {mins[1:]}')
    checks=0
    for t in range(3,33):
        a=t+1
        for n in range(bound(t),bound(t)+2*a+1):
            for B in (1,n,None):
                C,I,L,H,q=construction(t,n,B)
                E=C+I
                assert len({frozenset(e) for e in E})==len(E)
                deg=Counter(v for e in E for v in e)
                assert all(deg[v]==a for row in L for v in row)
                assert all(deg[v]==a+1 for row in H for v in row)
                assert len(I)==q
                checks+=1
    print(f'Generated {checks:,} exact edge lists with order/degree/simplicity checks; all passed.')

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--t',type=int);p.add_argument('--n',type=int);p.add_argument('--B',default='real');p.add_argument('--csv')
    p.add_argument('--check',action='store_true')
    args=p.parse_args()
    if args.check: checks()
    if args.csv:
        C,I,L,H,q=construction(args.t,args.n,None if args.B=='real' else int(args.B))
        with open(args.csv,'w',newline='') as f:
            w=csv.writer(f);w.writerow(('u','v'));w.writerows(C+I)
        print(f'{len(C)+len(I)} measurements written to {args.csv}')
if __name__=='__main__': main()
