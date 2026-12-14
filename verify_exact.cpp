#include <algorithm>
#include <cassert>
#include <cstdlib>
#include <iostream>
#include <set>
#include <string>
#include <utility>
#include <vector>
using namespace std;
using Edge = pair<int,int>;
using Graph = vector<Edge>;
Edge edge(int u,int v){return {min(u,v),max(u,v)};}
struct Seed{int n; Graph g, matching;};
Seed special(int a) {
  int h=a-1; Graph g, matching;
  for(int i=0;i<h;++i) for(int j=0;j<a+2;++j)
    if(j!=i && j!=i+1) g.push_back({i,h+j});
  for(int j=1;j<a;++j) g.push_back({h+j-1,h+j});
  vector<int> c;
  for(int k=0;k<2;++k) for(int j=k;j<a+2;j+=2) c.push_back(h+j);
  for(int j=0;j<a+2;++j) g.push_back(edge(c[j],c[(j+1)%(a+2)]));
  for(int i=0;i<h;++i) matching.push_back({i,h+i+2});
  matching.push_back({h,h+1});
  return {2*a+1,g,matching};
}
Seed three_single() {
 return {7,{{0,1},{0,3},{0,4},{1,2},{1,4},{2,3},{3,4},{0,5},{1,5},{2,5},{2,6},{3,6},{4,6}},{}};
}
Seed three_double() {
  Graph g;
  for(int i=0;i<7;++i) g.push_back(edge(i,(i+1)%7));
  int f[]={7,6,0,7,7,7};
  for(int i=0;i<6;++i){g.push_back(edge(8+i,i));g.push_back(edge(8+i,i+1));g.push_back(edge(8+i,f[i]));}
  return {14,g,{{10,0},{9,6},{11,7}}};
}
Seed four() {
  Graph g={{0,3},{0,4},{0,5},{1,2},{1,4},{1,5},{2,3},{2,5},{3,4}};
  for(int i=0;i<3;++i) for(int u=0;u<6;++u)
    if(u!=i && u!=5-i) g.push_back({u,6+i});
  return {9,g,{{6,1},{7,2},{8,0},{3,4}}};
}
void validate(const Seed&s,int a){
  assert(s.n%(2*a+1)==0 && (int)s.g.size()==a*(a+1)*(s.n/(2*a+1))+1);
  vector<int> d(s.n);set<Edge> es;
  for(auto [u,v]:s.g){
    assert(0<=u && u<v && v<s.n);
    assert(es.insert({u,v}).second);
    ++d[u];++d[v];
  }
  for(int x:d) assert(x==a || x==a+1);
  for(auto [u,v]:s.g) assert(d[u]+d[v]>=2*a+1);
  set<int> endpoints;
  if(!s.matching.empty()) assert((int)s.matching.size()==a);
  for(auto [u,v]:s.matching){
    assert(es.count(edge(u,v)) && d[v]>=a+1);
    assert(endpoints.insert(u).second && endpoints.insert(v).second);
  }
}
Seed insert_block(Seed s,int a){
  int n=s.n; Graph g, next;
  set<Edge> drop;
  assert((int)s.matching.size()==a);
  for(auto [u,v]:s.matching)drop.insert(edge(u,v));
  for(Edge e:s.g)if(!drop.count(e))g.push_back(e);
  for(int j=0;j<=a;++j)for(int k=0;k<a;++k)
    if(j!=k)g.push_back({n+j,n+a+1+k});
  for(int i=0;i<a;++i){
    auto [u,v]=s.matching[i];
    g.push_back(edge(u,n+a+1+i));
    g.push_back(edge(v,n+(i+1)%a));
    next.push_back({u,n+a+1+i});
  }
  return {n+2*a+1,g,next};
}
// Evaluate all cuts (colorings modulo simultaneous color inversion).
// Gray-code toggles one vertex at a time; c always equals the cut size.
pair<int,int> cut_stats(const Graph&e,int n){
  assert(n>=2 && n<=29);
  vector<vector<int>>adj(n);
  for(auto [u,v]:e){adj[u].push_back(v);adj[v].push_back(u);}
  int cmin=int(e.size()),cmax=0,c=0;
  unsigned subset=0;
  for(unsigned i=1;i<(1U<<(n-1));++i){
    int u=__builtin_ctz(i), d=int(adj[u].size()), neighbors=0;
    for(int v:adj[u]) neighbors+=(subset>>v)&1U;
    if((subset>>u)&1U)c-=d-2*neighbors;
    else c+=d-2*neighbors;
    subset^=1U<<u;
    int count=__builtin_popcount(subset);
    if(count>=2 && count<=n-2)cmin=min(cmin,c);
    cmax=max(cmax,c);
  }
  return {cmin,int(e.size())-cmax};
}
Graph excise(const Graph& e,int x){
  Graph g;
  for(auto [u,v]:e)if(u!=x && v!=x)g.push_back({u-(u>x),v-(v>x)});
  return g;
}
Seed overbound(int a,int r){
  assert(a>=3 && r>=1);
  Seed s=a==3?(r==1?three_single():three_double()):(a==4?four():special(a));
  while(s.n<(2*a+1)*r)s=insert_block(s,a);
  return s;
}
int main(int argc,char**argv){
  if(argc==4 && string(argv[1])=="edges"){
    int a=atoi(argv[2]),r=atoi(argv[3]);
    auto s=overbound(a,r);
    validate(s,a);
    cout<<"u,v\n";for(auto [u,v]:s.g)cout<<u<<","<<v<<"\n";
    return 0;
  }
  auto odd=three_single();
  validate(odd,3);
  auto [cut,fr]=cut_stats(odd.g,odd.n);
  assert(cut==5);
  cout<<"a=3 r=1 nontrivial_cut="<<cut<<" degree_plus_deleted_vertex_frustration=";
  for(int i=0;i<odd.n;++i){
    auto h=excise(odd.g,i);
    int val=int(odd.g.size()-h.size())+cut_stats(h,odd.n-1).second;
    assert(val>=5);
    cout<<val<<(i+1==odd.n?'\n':',');
  }
  for(auto [a,r]: vector<Edge>{{3,2},{3,3},{4,1},{4,2},{5,1},{6,1},{7,1}}){
    auto s=overbound(a,r);
    validate(s,a);
    auto [x,b]=cut_stats(s.g,s.n);
    assert(x>=2*a-1 && b>=2*a-1);
    cout<<"a="<<a<<" r="<<r<<" n="<<s.n<<" m="<<s.g.size()
        <<" nontrivial_cut="<<x<<" frustration="<<b<<"\n";
  }
}
