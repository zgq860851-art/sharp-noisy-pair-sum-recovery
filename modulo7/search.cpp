#include<bits/stdc++.h>
using namespace std; using E=pair<int,int>;
bool verify(int l,int h,const vector<E>& es){
 int n=l+h;
 array<unsigned,32> a={}; int ds[32]={};
 for(auto [u,v]:es){a[u]|=1U<<v;a[v]|=1U<<u;ds[u]++;ds[v]++;}
 unsigned S=0; int k=0,c=0;
 for(unsigned j=1;j<1U<<(n-1);j++){
   int u=__builtin_ctz(j), step=((S>>u)&1U)?-1:1;
   c+=step*(ds[u]-2*__builtin_popcount(S&a[u]));k+=step;S^=1U<<u;
   if(k>=2&&k<=n-2&&(c<4||(c==4&&k!=2&&k!=n-2)))return false;
 }
 return true;
}
int main(){
 mt19937 rng(1775);
 vector<array<int,4>> params={{1,2,0,2},{2,3,0,4},{3,3,0,6},{4,2,2,1},{5,2,2,3},{6,2,2,5}};
 for(auto [s,r,j,k]:params) {
  int n=7*r+s,l=4*r+j,h=n-l;vector<E> E;
  for(int it=1;it<=100000;++it){
   E.clear(); bool failed=false;
   vector<int>D(h,4);for(int i=0;i<2*k;i++)D[i]=3;
   for(int u=0;u<l&&!failed;u++){
    set<int> used;
    for(int z=0;z<3;z++){
     vector<int> candidates;
     for(int v=0;v<h;v++) if(!used.count(v)&&D[v]>0) {
      if(D[v]==l-u){candidates={v};break;}
      for(int w=0;w<D[v];w++)candidates.push_back(v);
     }
     if(candidates.empty()){failed=true;break;}
     int v=candidates[rng()%candidates.size()];used.insert(v);--D[v];E.push_back({u,v+l});
    }
   }
   if(failed || *max_element(D.begin(),D.end()))continue;
   if(!verify(l,h,E))continue;
   cout<<s<<" "<<r<<" "<<l<<" "<<h<<" "<<k<<" "<<it<<"\n";
   for(auto [u,v]:E)cout<<u<<","<<v<<" ";cout<<"\n"<<flush;
   break;
  }
 }
}
