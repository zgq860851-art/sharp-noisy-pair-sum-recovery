#include <bits/stdc++.h>
using namespace std;
using U=uint64_t;
vector<pair<int,int>> edges;
vector<U> adj;
U full;
long long checked;
bool valid_kernel(){
    U remaining=full;
    bool have_free=false;
    while(remaining){
        U bit=remaining&-remaining;remaining^=bit;
        U pos=bit,neg=0,front=bit;bool bad=false;
        int color=0;
        while(front){
            U neighbors=0, scan=front;
            while(scan){int u=__builtin_ctzll(scan);scan&=scan-1;neighbors|=adj[u];}
            if(neighbors&(color?neg:pos))bad=true;
            front=neighbors&remaining;remaining^=front;
            if(color)pos|=front;else neg|=front;
            color^=1;
        }
        if(!bad){
            if(have_free||__builtin_popcountll(pos)==__builtin_popcountll(neg))return false;
            have_free=true;
        }
    }
    return true;
}
bool dfs(int at,int left){
    if(!left){++checked;return valid_kernel();}
    for(int i=at;i+left<=(int)edges.size();++i){
        auto [u,v]=edges[i];adj[u]^=U(1)<<v;adj[v]^=U(1)<<u;
        if(!dfs(i+1,left-1))return false;
        adj[u]^=U(1)<<v;adj[v]^=U(1)<<u;
    }
    return true;
}
int main(int argc,char**argv){
    if(argc<2)return 2;
    ifstream in(argv[1]);int u,v,n=0; string line;getline(in,line);
    while(getline(in,line)){auto j=line.find(',');u=stoi(line.substr(0,j));v=stoi(line.substr(j+1));edges.emplace_back(u,v);n=max({n,u+1,v+1});}
    if(argc>2)edges.pop_back(); // negative control: remove one fixed edge before erasure
    full=(U(1)<<n)-1;adj.resize(n);
    for(auto [u,v]:edges){adj[u]|=U(1)<<v;adj[v]|=U(1)<<u;}
    bool ok=dfs(0,6);
    cout<<"n="<<n<<" m="<<edges.size()<<" real recovery "<<(ok?"PASS":"FAIL")<<" checked="<<checked<<endl;
    return ok==(argc==2)?0:1;
}
