"""Independent exact verifier: delete possible disagreement positions,
then look for a nonzero balanced integer vector in the remaining kernel."""
from itertools import combinations
from pathlib import Path
import csv

def survives(n, edges, dropped, B):
    adj=[[] for _ in range(n)]
    for i,(u,v) in enumerate(edges):
        if i not in dropped: adj[u].append(v); adj[v].append(u)
    signs=[0]*n
    vecs=[]
    for j in range(n):
        if signs[j]: continue
        signs[j]=1; vertices=[j]; bip=True
        for u in vertices:
            for v in adj[u]:
                if not signs[v]: signs[v]=-signs[u]; vertices.append(v)
                elif signs[v]==signs[u]: bip=False
        if bip: vecs.append((sum(signs[v] for v in vertices),vertices))
    # State holds the balance and whether any component received a nonzero value.
    states={(0,False):()}
    for w,_ in vecs:
        states={(s+w*c, used or c!=0): choices+(c,)
                for (s,used),choices in states.items() for c in range(-B,B+1)}
    if (0,True) not in states: return None
    z=[0]*n
    for (_,vs),c in zip(vecs,states[0,True]):
        for j in vs: z[j]=signs[j]*c
    assert any(z) and sum(z)==0 and max(map(abs,z))<=B
    assert sum(z[u]+z[v]!=0 for u,v in edges)<=len(dropped)
    return z

def certify(n,edges,t,B):
    cnt=0
    for d in combinations(range(len(edges)),2*t):
        cnt+=1
        z=survives(n,edges,set(d),B)
        if z is not None: return False,cnt,z
    return True,cnt,None

def cyclic(a,r):
    w=2*a+1
    return [(i*w+j,((i+(j==k))%r)*w+a+1+k)
            for i in range(r) for j in range(a+1) for k in range(a)]

def subdivided(r,extra):
    h=2*r
    core=[(0,1)]*3 if r==1 else (
      [(i,(i+1)%h) for i in range(h)] + [(i,i+r) for i in range(r)])
    edges=[(v,h+i) for i,e in enumerate(core) for v in e]
    if extra: edges.append((0,1))
    assert len({tuple(sorted(e)) for e in edges})==len(edges)
    return edges

def edge(u,v): return (min(u,v),max(u,v))

def prism(k):
    if k==2: return {(i,j) for i in range(4) for j in range(i+1,4)}
    assert k>=3
    return {edge(layer*k+i,layer*k+(i+1)%k) for i in range(k) for layer in range(2)} | {(i,k+i) for i in range(k)}

def expand(core, original_count, chosen):
    """Replace each chosen cubic vertex by a triangle."""
    mapping={}; triangles=[]
    for i,v in enumerate(chosen):
        P=tuple(range(original_count+2*i, original_count+2*i+2))+(v,)
        triangles.append(P)
        for u,p in zip(sorted(y if x==v else x for x,y in core if v in (x,y)), P, strict=True):
            mapping[v,u]=p
    E={edge(mapping.get((u,v),u),mapping.get((v,u),v)) for u,v in core}
    for P in triangles: E.update(edge(u,v) for u,v in combinations(P,2))
    return E,triangles

def subdivide(core,h,direct=()):
    out=[]
    for u,v in sorted(core):
        if (u,v) in direct: out.append((u,v))
        else: out.extend([(u,h),(v,h)]); h+=1
    return out

def graph(r,s,B):
    if s==0:
        ex=() if r>=B+2 else ((0,1),)
        return subdivide(prism(r),2*r)+list(ex)
    if s==1 and r>=B+1:
        return subdivide(prism(r),2*r)+[(0,5*r)]
    if s in (1,2):
        k=r-2
        G,T=expand(prism(k),2*k,[0,1,2])
        direct={edge(P[0],P[1]) for P in T}
        if s==1:
            all_tri={edge(u,v) for P in T for u,v in combinations(P,2)}
            direct.add(min(G-all_tri))
    elif s==3:
        k=r-1
        G,T=expand(prism(k),2*k,[0,k+1])
        direct={edge(P[0],P[1]) for P in T}
    else:
        k=r
        G,T=expand(prism(k),2*k,[0])
        direct={edge(T[0][0],T[0][1])}
    return subdivide(G,2*r+2,direct)

if __name__=='__main__':
    count=checks=0
    for r in (4,5,6,8):
        for s in range(5):
            for B in sorted({1,r-2,r-1,r,r+1,r+2,2*r}):
                n=5*r+s; E=graph(r,s,B)
                m=6*r+([int(r<=B+1),1+int(r<=B),3,4,5][s])
                assert len(E)==m and max(max(e) for e in E)==n-1
                ok,k,w=certify(n,E,1,B)
                assert ok,(r,s,B,w)
                count+=1; checks+=k
        print(f"r={r}: five residues verified")
    print(f"{count} graph/alphabet pairs; {checks} two-erasure sets; no collisions.")
