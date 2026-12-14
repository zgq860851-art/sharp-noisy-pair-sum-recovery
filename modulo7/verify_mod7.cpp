#include <algorithm>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <functional>
#include <iostream>
#include <set>
#include <string>
#include <utility>
#include <vector>
using namespace std;
using Edge=pair<int,int>;
using Graph=vector<Edge>;
Edge edge(int u,int v){return minmax(u,v);}
struct Seed{int s,r,l,h,k; Graph e;};
vector<Seed> load(){
 ifstream f("seeds.txt"); assert(f);
 vector<Seed> v(1);
 for(int i=1;i<=6;++i){
  Seed a; int trial;f>>a.s>>a.r>>a.l>>a.h>>a.k>>trial;
  assert(f&&a.s==i&&a.l+a.h==7*a.r+i);
  for(int j=0;j<3*a.l;++j){int u,w;char c;f>>u>>c>>w;assert(f&&c==',');a.e.push_back({u,w});}
  v.push_back(a);
 }
 return v;
}
void seed_check(const Seed& S){
 int n=S.l+S.h; set<Edge> input;
 vector<unsigned> adj(n);vector<int> deg(n);
 for(auto [u,v]:S.e){
  assert(0<=u&&u<S.l&&S.l<=v&&v<n&&input.insert({u,v}).second);
  adj[u]|=1U<<v;adj[v]|=1U<<u;++deg[u];++deg[v];
 }
 for(int u=0;u<n;++u)assert(deg[u]==(u<S.l+2*S.k?3:4));
 unsigned mask=0,cuts4=0;int num=0,c=0;
 for(unsigned j=1;j<1U<<(n-1);j++){
  int u=__builtin_ctz(j),step=((mask>>u)&1U)?-1:1;
  c+=step*(deg[u]-2*__builtin_popcount(mask&adj[u]));num+=step;mask^=1U<<u;
  if(num>=2&&num<=n-2){
   assert(c>=4);
   if(c==4){++cuts4;assert(num==2||num==n-2);}
  }
 }
 cout<<"seed s="<<S.s<<" n="<<n<<" inspected "<<((1U<<(n-1))-1-n)
     <<" nontrivial cuts modulo complement; "<<cuts4<<" size-four cuts, all isolate an adjacent degree-3 pair\n";
}
Graph matching(const Graph& es){
 Graph found;
 function<bool(size_t,uint64_t)> go=[&](size_t i,uint64_t used){
  if(found.size()==3)return true;
  for(;i<es.size();++i){
   auto [u,v]=es[i];uint64_t s=(1ULL<<u)|(1ULL<<v);
   if(used&s)continue;
   found.push_back({u,v});if(go(i+1,used|s))return true;found.pop_back();
  }
  return false;
 };
 assert(go(0,0));return found;
}
Graph construct(const Seed& S,int r,bool add_extra=false){
 assert(r>=S.r&&(!add_extra||S.s==4));
 auto g=S.e;auto ports=matching(g);int n=S.l+S.h;
 for(int j=S.r;j<r;++j){
  for(auto [x,y]:ports){auto p=find(g.begin(),g.end(),edge(x,y));assert(p!=g.end());g.erase(p);}
  for(int x=0;x<4;++x)for(int y=0;y<3;++y)if(x!=y)g.push_back({n+x,n+4+y});
  for(int i=0;i<3;++i){
   auto [x,y]=ports[i];
   g.push_back(edge(x,n+4+i));g.push_back(edge(y,n+(i+1)%3));ports[i].second=n+4+i;
  }
  n+=7;
 }
 for(int i=0;i<S.k;i++)g.push_back({S.l+2*i,S.l+2*i+1});
 if(add_extra)g.push_back({S.l+2,S.l+3});
 return g;
}
// Test every possible set of four disagreeing tests. On each surviving
// bipartite component a difference is a sign times a single coefficient.
pair<bool,int> verify_differences(int n,const Graph& E,int B){
 using U=uint64_t;
 assert(n<63);
 vector<U> adj(n);
 for(auto [u,v]:E){assert(!(adj[u]&(1ULL<<v)));adj[u]|=1ULL<<v;adj[v]|=1ULL<<u;}
 U all=(1ULL<<n)-1; int count=0,m=E.size();
 for(int a=0;a<m;a++)for(int b=a+1;b<m;b++)for(int c=b+1;c<m;c++)for(int d=c+1;d<m;d++){
  count++; int dropped[]={a,b,c,d};
  for(int i:dropped){auto [u,v]=E[i];adj[u]^=1ULL<<v;adj[v]^=1ULL<<u;}
  U remaining=all; vector<int> weights;
  while(remaining){
   U wave=remaining&-remaining,p=0,q=0;bool bip=true,par=false;
   while(wave){
    U next=0,t=wave;while(t){int i=__builtin_ctzll(t);t&=t-1;next|=adj[i];}
    (par?q:p)|=wave;remaining&=~wave;
    if(next&(par?q:p))bip=false;
    wave=next&remaining;par=!par;
   }
   if(bip)weights.push_back(__builtin_popcountll(p)-__builtin_popcountll(q));
  }
  bool collision=false;
  if(B<0){
   collision=(weights.size()>1)||(weights.size()==1&&weights[0]==0);
  }else if(!weights.empty()){
   set<pair<int,bool>> states={{0,false}};
   for(int w:weights){
    set<pair<int,bool>> out;
    for(auto [s,used]:states)for(int x=-B;x<=B;x++)out.insert({s+w*x,used||x!=0});
    states.swap(out);
   }
   collision=states.count({0,true});
  }
  for(int i:dropped){auto [u,v]=E[i];adj[u]^=1ULL<<v;adj[v]^=1ULL<<u;}
  if(collision)return {false,count};
 }
 return {true,count};
}
int main(int argc,char**argv){
 auto v=load();
 if(argc==4){int s=stoi(argv[1]),r=stoi(argv[2]),B=stoi(argv[3]);assert(s>=1&&s<=6&&B>=1);
  auto g=construct(v.at(s),r,s==4&&B>=r-1);
  cout<<"u,v\n";for(auto [u,w]:g)cout<<u<<","<<w<<"\n";return 0;}
 for(int s=1;s<=6;s++)seed_check(v[s]);
 int total=0;
 for(int r: {3,4}) for(int s=1;s<=6;s++){
  const auto& S=v[s];int n=7*r+s;
  auto verify_case=[&](bool extra,int B,bool expected){
   auto g=construct(S,r,extra);
   const int base[]={0,2,4,6,7,9,11};
   assert(int(g.size())==12*r+base[s]+extra);
   auto [ok,cnt]=verify_differences(n,g,B);
   assert(ok==expected);total+=cnt;
   cout<<"r="<<r<<" s="<<s<<" m="<<g.size()<<" B=";
   if(B<0)cout<<"real";else cout<<B;
   cout<<" pass="<<ok<<" erasure_sets="<<cnt<<"\n";
  };
  if(s==4){verify_case(false,r-2,true);verify_case(false,r-1,false);verify_case(true,-1,true);}
  else verify_case(false,-1,true);
 }
 cout<<"total erasure sets tested "<<total<<"\n";
}
