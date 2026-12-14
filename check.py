#!/usr/bin/env python3
"""Exact branch-and-bound for all binary vertex cuts in the cyclic construction."""
def block(a, r):
    v = 2*a+1
    L = lambda i, j: i*v+j
    R = lambda i, j: i*v+a+1+j
    E = [(L(i,j), R((i+(j==k))%r,k))
         for i in range(r) for j in range(a+1) for k in range(a)]
    return r*v, E

def check_cuts(a,r):
    n,e = block(a,r)
    assert len(set(e)) == a*(a+1)*r
    assert all(sum(i in edge for edge in e) == (a if i%(2*a+1)<=a else a+1)
               for i in range(n))
    lim = 2*a-2
    mask = (1<<a)-1
    off = a+1
    local=[]
    for b in range(1<<(2*a+1)):
        l=b&mask; h=b>>off; ll=(b&((1<<off)-1)).bit_count(); hh=h.bit_count()
        cut=ll*(a-hh)+(a+1-ll)*hh-(l^h).bit_count()
        if cut<=lim:
            local.append((l,h,cut,b.bit_count(),b))
    leaves=0
    def visit(i,first,prev,c,s):
        nonlocal leaves
        if i==r:
            leaves+=1
            if c+(prev^first).bit_count()<=lim:
                assert s<2 or s>n-2, (a,r,s,c)
            return
        for l,h,ic,sz,b in local:
            nc=c+ic+(prev^h).bit_count()
            if nc<=lim: visit(i+1,first,l,nc,s+sz)
    # Global complementation lets us fix one vertex outside the set.
    for l,h,c,s,b in local:
        if not b&1: visit(1,h,l,c,s)
    u,w=e[0]
    assert sum((i in (u,w))!=(j in (u,w)) for i,j in e)==lim+1
    print(f'a={a}, r={r}, n={n}, m={len(e)}, min nontrivial cut={lim+1}, surviving prefixes={leaves}')

def check_collision(a,r,B):
    assert r<=B+1
    n,e=block(a,r)
    z=[1 if i%(2*a+1)<=a else -1 for i in range(n)]
    z[0]=1-r
    assert sum(z)==0 and max(map(abs,z))<=B
    distance=sum(z[u]+z[v]!=0 for u,v in e)
    assert distance==a and distance<2*a-1
    print(f'alphabet collision: a={a}, r={r}, B={B}, d={distance}')

for a in range(3,7):
    for r in (2,3,4,6):
        check_cuts(a,r)
    for r,B in ((1,1),(2,1),(3,2),(4,3),(6,5)):
        check_collision(a,r,B)
