#!/usr/bin/env python3
"""Verify fixed seed certificates and generate sharp three-error schedules.
Python 3.10+. Vertices are zero-indexed. No third-party dependencies.
"""
from argparse import ArgumentParser
from pathlib import Path
from collections import Counter
from math import comb
import csv

SEEDS = Path(__file__).parent


def seed(i):
    vals = list(map(int, (SEEDS / f"seed{i}.txt").read_text().split()))
    l, h, k, mode, m = vals[:5]
    assert len(vals) == 5 + 2 * m
    cross = list(zip(vals[5::2], vals[6::2]))
    if i == 0:
        inside = [(l + j, l + (j + 1) % 10) for j in range(10)]
    elif i == 2:
        inside = [(l,l+1), (l,l+2)] + [(l+j,l+j+1) for j in range(3,13,2)]
    else:
        inside = [(l+j,l+j+1) for j in range(0,2*k,2)]
    return list(range(l)), list(range(l,l+h)), cross, inside, mode


def check_degrees(left,right,cross,inside):
    assert len(set(left+right)) == len(left)+len(right)
    assert all(u in left and v in right for u,v in cross)
    assert all(u in right and v in right and u!=v for u,v in inside)
    assert len({frozenset(e) for e in cross+inside})==len(cross+inside)
    deg=Counter(u for edge in cross+inside for u in edge)
    assert all(deg[u]==4 for u in left)
    assert all(deg[v] in (5,6) for v in right)


def verify_cuts(left,right,cross,mode):
    n=len(left)+len(right)
    adj=[set() for _ in range(n)]
    for u,v in cross:
        adj[u].add(v);adj[v].add(u)
    tree=[0]; parents={0:None}
    for v in tree:
        for u in sorted(adj[v]):
            if u not in parents:
                tree.append(u); parents[u]=v
    assert len(tree)==n
    branch=[1<<v for v in range(n)]
    vertex_cuts=[]; edge_cuts=[]
    for v in reversed(tree[1:]):
        z=branch[v];branch[parents[v]] |= z
        vertex_cuts.append(z)
        edge_cuts.append(sum(1<<i for i,(u,w) in enumerate(cross) if ((z>>u)^(z>>w))&1))
    full=(1<<n)-1
    count=0
    def rec(start, z, e, k):
        nonlocal count
        for i in range(start,n-1):
            zz=z^vertex_cuts[i];ee=e^edge_cuts[i]
            count+=1
            if ee.bit_count()<=6:
                if zz.bit_count()>n//2:zz^=full
                s=zz.bit_count()
                if mode==3:
                    assert s<=3,(zz,ee)
                elif s>1:
                    assert s==2 and ee.bit_count()==6,(zz,ee)
                    u=(zz&-zz).bit_length()-1;v=(zz^(1<<u)).bit_length()-1
                    assert v in adj[u] and len(adj[u])==len(adj[v])==4
                # Complement represents the same cut, including during recursion.
            if k<6:rec(i+1,zz,ee,k+1)
    rec(0,0,0,1)
    assert count==sum(comb(n-1,k) for k in range(1,7))
    return count


def ports(cross):
    for i in range(len(cross)):
        for j in range(i+1,len(cross)):
            for k in range(j+1,len(cross)):
                for l in range(k+1,len(cross)):
                    es=[cross[t] for t in (i,j,k,l)]
                    if len({u for e in es for u in e})==8:return es
    raise AssertionError("four-port matching missing")


def extend(left,right,cross,inside,ps):
    n=len(left)+len(right);ll=list(range(n,n+5));rr=list(range(n+5,n+9))
    new=[(u,v) for i,u in enumerate(ll) for j,v in enumerate(rr) if i!=j]
    pp=[]
    for j,(u,v) in enumerate(ps):
        new.extend([(u,rr[j]),(ll[(j+1)%4],v)])
        pp.append((u,rr[j]))
    old=[e for e in cross if e not in ps]
    return left+ll,right+rr,old+new,inside,pp


def make(r,s,B):
    assert r>=2 and s in (4,8) and B>=1
    if B<=r-2:
        i=3 if s==4 else 4;base=2
    elif s==8:
        i=2;base=2
    elif r==2:
        i=0;base=2
    else:
        i=1;base=3
    left,right,cross,inside,_=seed(i)
    if r>base:
        ps=ports(cross)
        for _ in range(r-base):left,right,cross,inside,ps=extend(left,right,cross,inside,ps)
    assert len(left)+len(right)==9*r+s
    assert len(cross)+len(inside)==20*r+(9 if s==4 else 18)+(B>=r-1)
    check_degrees(left,right,cross,inside)
    return cross+inside


def main():
    p=ArgumentParser()
    p.add_argument('--verify',action='store_true')
    p.add_argument('--r',type=int);p.add_argument('--s',type=int);p.add_argument('--B',type=int)
    p.add_argument('--csv',type=Path)
    a=p.parse_args()
    if a.verify:
        total=0
        for i in range(5):
            left,right,cross,inside,mode=seed(i);check_degrees(left,right,cross,inside)
            assert max(Counter(u for e in inside for u in e).values())<=2
            ds=Counter(v for _,v in cross); hs={u for e in inside for u in e}
            if i:assert all(v in hs for v in right if ds[v]==4)
            if i:assert min(Counter(u for edge in cross for u in edge).values())>=4
            count=verify_cuts(left,right,cross,mode);total+=count
            print(f"seed {i}: n={len(left)+len(right)}, m={len(cross)+len(inside)}, {count:,} tree cut patterns")
        print(f"Total exact seed cut patterns: {total:,}")
        for r in range(2,30):
            for s in (4,8):
                for B in (1,max(1,r-2),r-1,r+1):make(r,s,B)
        print("224 generated graph order, size, degree and simplicity checks passed")
        for i in (2,3):
            left,right,cross,inside,mode=seed(i)
            a1,b1,e1,h1,_=extend(left,right,cross,inside,ports(cross))
            check_degrees(a1,b1,e1,h1)
            print(f"Expanded seed {i}: {verify_cuts(a1,b1,e1,mode):,} additional tree cut patterns")
    if a.csv:
        edges=make(a.r,a.s,a.B)
        with a.csv.open('w',newline='') as f:
            w=csv.writer(f);w.writerow(('u','v'));w.writerows(edges)
        print(f"Wrote {len(edges)} measurements to {a.csv}")
    if not a.verify and not a.csv:p.print_help()

if __name__=='__main__': main()
