from pathlib import Path
s=Path('f.cpp').read_text().split('int main(')[0]
s=s.replace('if(clamp&&p<16)','if(clamp&&p<16&&!(target<0&&p%2&&drop==-2))')
s+='''
int main(int argc,char**argv){
 int id=atoi(argv[1]);ofstream out("extra"+to_string(id)+".csv");
 out<<"seed,condition,free,internal,sign,partner,active\\n";
 for(int seed=8000+id;seed<8512;seed+=8){
 Net n(seed,0);mt19937 g(55500+seed);int order[32];for(int &i:order)i=g()%2;
 State blank;V T[2]={response(blank,n,0,0,true),response(blank,n,0,1,true)};
 auto eval=[&](State z,string name,int task,int rev,int rest){
 z.rest(rest);
 for(int free:{0,1}){
 V v={};double good=0,act=0;
 for(int b=0;b<2;b++){
 State y=z;
 for(int t=0;t<10;t++){
 y.step(n,3,task,b,-1,t<6,false,free?-2:-1);
 if(t<2)continue;
 auto x=y.x[(y.t-1)%4];
 for(int i=16;i<128;i++)v[(t-2)*112+i-16]+=(1-2*b)*x[n.idx[i]];
 for(int j=0;j<8;j++){int a=x[n.idx[2*j+1]];good+=a==(n.pat[task][1][j]^rev^b);act+=a;}
 }}
 double c=(1-2*rev)*cosi(v,T[task]);
 out<<seed<<','<<name<<','<<free<<','<<c<<','<<(c>0?1:c<0?0:.5)<<','<<good/128<<','<<act/128<<'\\n';
 }};
 State a[2],b[2];
 for(int i=0;i<2;i++){
 for(int j=0;j<16;j++){
 block(a[i],n,3,0,i,order[j]);block(b[i],n,3,1,i,order[16+j]);
 if(j==0||j==3)eval(a[i],"r"+to_string(j+1),0,i,64);
 }
 eval(a[i],"A",0,i,64);eval(b[i],"B",1,i,64);
 eval(a[i],"quiet",0,i,448);
 State sh=a[i],cut=a[i],cutall=a[i],match=a[i];mt19937 perm(seed+870);
 int candidate=0;
 for(int v=0;v<128;v++){
 vector<int> klist;int ncut=0;
 for(int j=0;j<8;j++){
 int src=n.e[v][j].j;
 if(v<16&&v%2&&src<16&&!(src%2)){cut.s[v][j]=0;ncut++;}
 if(v<16&&v%2)cutall.s[v][j]=0;
 if(v<16&&v%2)klist.push_back(j);
 }
 shuffle(klist.begin(),klist.end(),perm);for(int j=0;j<ncut;j++)match.s[v][klist[j]]=0;
 shuffle(sh.s[v],sh.s[v]+8,perm);
 }
 eval(sh,"shuffle",0,i,64);eval(cut,"cutDirect",0,i,64);eval(cutall,"cutAllIn",0,i,64);eval(match,"matched",0,i,64);
 State alt;
 for(int j=0;j<16;j++)block(alt,n,3,0,i^(j%2),order[j]);
 eval(alt,"alternating",0,i,64);
 for(int l=0;l<2;l++){
 State q=a[i];q.clear();
 for(int j=0;j<16;j++)block(q,n,3,1,l,order[16+j]);
 eval(q,"after",0,i,64);eval(q,"new",1,l,64);
 }
 }
 }
}
'''
Path('extra.cpp').write_text(s)
