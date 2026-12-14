#include <bits/stdc++.h>
using namespace std;
using U=uint64_t;
using E=pair<int,int>;
using G=vector<E>;
struct Case{int l,h,q; vector<int> degree; int mode;};
struct Cert{
  int n,mode; vector<U> adj,sh; vector<array<U,2>> ec; uint64_t count=0;
  bool rec(int start,U mask,U a,U b,int k) {
    if(k){
      ++count;
      int cut=__builtin_popcountll(a)+__builtin_popcountll(b);
      if(cut<=6) {
        U v=mask; int s=__builtin_popcountll(v);
        if(s>n-s){v^=(1ULL<<n)-1;s=n-s;}
        if(mode==3){if(s>3)return false;}
        else if(s>1){
          if(s!=2||cut!=6)return false;
          int x=__builtin_ctzll(v), y=__builtin_ctzll(v&(v-1));
          if(!((adj[x]>>y)&1)||__builtin_popcountll(adj[x])!=4||__builtin_popcountll(adj[y])!=4)return false;
        }
      }
    }
    if(k<6)for(int i=start;i<(int)sh.size();++i)
      if(!rec(i+1,mask^sh[i],a^ec[i][0],b^ec[i][1],k+1))return false;
    return true;
  }
  uint64_t check(int N,int M,const G& g){
    n=N;mode=M;adj.assign(n,0);count=0;sh.clear();ec.clear();
    for(auto [u,v]:g){adj[u]|=1ULL<<v;adj[v]|=1ULL<<u;}
    vector<int> ord{0},par{-1}; vector<U>s(n);U seen=1;
    for(int i=0;i<(int)ord.size();++i){
      U a=adj[ord[i]]&~seen; seen|=a;
      while(a){ord.push_back(__builtin_ctzll(a));par.push_back(i);a&=a-1;}
    }
    if((int)ord.size()!=n)return 0;
    for(int i=n-1;i>=1;--i){
      U mask=s[i]|(1ULL<<ord[i]);s[par[i]]|=mask;
      array<U,2> bits{0,0};
      for(int j=0;j<(int)g.size();++j){auto[u,v]=g[j];if(((mask>>u)^(mask>>v))&1)bits[j/64]|=1ULL<<(j%64);}
      sh.push_back(mask);ec.push_back(bits);
    }
    return rec(0,0,0,0,0)?count:0;
  }
};
G form(Case c, mt19937& rng){
  for(;;){
    auto d=c.degree;G g;
    for(int u=0;u<c.l;++u){
      U used=0;
      for(int j=0;j<4;++j){
        int count=0;for(int v=0;v<c.h;++v)if(!((used>>v)&1))count+=d[v];
        if(!count)break;
        int x=uniform_int_distribution<int>(0,count-1)(rng);
        for(int v=0;v<c.h;++v)if(!((used>>v)&1)){x-=d[v];if(x<0){--d[v];used|=1ULL<<v;g.push_back({u,c.l+v});break;}}
      }
      if((int)g.size()!=4*(u+1))break;
    }
    if((int)g.size()==4*c.l)return g;
  }
}
int main(int argc,char**argv){
  vector<Case> cases={
     {10,12,10,{3,3,3,3,3,3,3,3,3,3,5,5},3},
     {16,15,6,{4,4,4,4,4,4,4,4,4,4,4,4,5,5,6},2},
     {13,13,7,vector<int>(13,4),2},
     {12,10,1,{4,4,5,5,5,5,5,5,5,5},2},
     {14,12,2,{4,4,4,4,5,5,5,5,5,5,5,5},2}};
  int j=stoi(argv[1]); auto c=cases[j];mt19937 rng(17133+j);Cert cert;
  for(int i=-1;i<200000;++i){
    G g;
    if(i<0&&j==0){for(int u=0;u<10;++u){for(int d:{0,1,3})g.emplace_back(u,c.l+(u+d)%10);g.emplace_back(u,c.l+10+u%2);}}
    else g=form(c,rng);
    if(auto count=cert.check(c.l+c.h,c.mode,g)){
      cerr<<"case "<<j<<", attempt "<<i<<", cuts "<<count<<endl;
      cout<<c.l<<" "<<c.h<<" "<<c.q<<" "<<c.mode<<" "<<g.size()<<endl;
      for(auto [u,v]:g)cout<<u<<" "<<v<<endl; return 0;
    }
  }
  return 1;
}
