#define main oldmain
#include "ac.cpp"
#undef main
// Train from scratch, then freeze first half. Same p=6 held.
W fit(Net n,W a,int t,int r,int start){
 mt19937 g(23000000+t*32+r),h(391000+t*32+r);g();W b=a;int row=-1;vector<int> live;
 for(int q=0;q<4096;q++){
 if(row<0)row=g()%16;
 if(!(n.err(b,t)>>row&1)){a=b;live.clear();row=-1;continue;}
 if(q==4095)break;
 for(int k=int(live.size())-1;k>=0;k--)if(h()%8>=6){
 int j=live[k];b[j/16]^=1<<(j%16);live[k]=live.back();live.pop_back();}
 int j=start+g()%(n.n()-start);
 auto it=find(live.begin(),live.end(),j);if(it==live.end())live.push_back(j);else live.erase(it);
 b[j/16]^=1<<(j%16);}
 return a;
}
int main(){
 ofstream f("transfer.csv");f<<"L,r,source,target,related,front,exact,feasible\n";
 for(int L:{4,8}){
 Net n{L};vector<W>trained,initial,teacher;vector<int>reps;
 for(int r=0;r<512;r++){
 mt19937 g(43190+L*10000+r);W w={},a={};for(int i=0;i<L;i++)a[i]=g();
 int t;do{for(int i=0;i<L;i++)w[i]=g();t=n.out(w);}while(!depends(t));
 W z=fit(n,a,t,r,0);if(!n.err(z,t)){trained.push_back(z);initial.push_back(a);teacher.push_back(w);reps.push_back(r);}}
 assert(trained.size()==(L==4?245:156));
 for(int i=0;i<int(reps.size());i++){
 int r=reps[i],t=n.out(teacher[i]);mt19937 g(130500+L*1000+r);int k=L/2;
 for(int related:{1,0}){
 W w=teacher[i];int u=0;bool ok=false;
 for(int a=0;a<5000;a++){for(int j=related?k:0;j<L;j++)w[j]=g();u=n.out(w);
 if(u!=t&&u!=(t^65535)&&depends(u)){ok=true;break;}}
 if(!ok)continue;
 W b={};for(int j=k;j<L;j++)b[j]=g();
 for(int mode=0;mode<4;mode++){
 W z=mode==0?initial[i]:mode==1?trained[i]:mode==2?trained[(i+1)%trained.size()]:teacher[i];
 for(int j=0;j<k;j++)b[j]=z[j];
 // necessary information test: same front output must imply same target
 U x[4]={0xaaaa,0xcccc,0xf0f0,0xff00},y[4];
 for(int l=0;l<k;l++){int v=b[l];for(int j=0;j<4;j++,v>>=4)y[j]=cell(x[0]^-(v&1),x[1]^-((v>>1)&1),x[2]^-((v>>2)&1),x[3]^-((v>>3)&1));copy_n(y,4,x);}
 int seen[16]={};bool possible=true;
 for(int row=0;row<16;row++){int v=0;for(int j=0;j<4;j++)v=v*2+((x[j]>>row)&1);seen[v]|=1<<((u>>row)&1);if(seen[v]==3)possible=false;}
 W end=fit(n,b,u,r+1000,16*k);int win=!n.err(end,u);assert(!win||possible);if(related&&mode==3)assert(possible);
 f<<L<<','<<r<<','<<t<<','<<u<<','<<related<<','<<mode<<','<<win<<','<<possible<<'\n';
 }
 }
 }
 }
}
