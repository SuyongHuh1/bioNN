from pathlib import Path
s=Path('y.cpp').read_text().split('void diagnose')[0]
s=s.replace('int probe(','''vector<Edit> exceptions;
int found[48],baseval[48];int calls=0,usedBranch=0;
int probe(''').replace('int a[3][60]={}', 'if(track==1){fill_n(found,48,0);fill_n(baseval,48,0);}int a[3][60]={}').replace('track==2?54:172','(track==2||track==3)?54:172').replace('if(track){','if(track==1||track==2){').replace('if(track==1)seenP[i][p]=1;', 'if(track==1){found[i]|=1<<p;baseval[i]|=next[12+i]<<p;}').replace(' win=((win',''' for(auto b:exceptions)if(pattern(u,b.i)==b.p&&value(u,lag,b.i,b.j)==b.v){next[12+b.i]=1-(fun[b.i]>>b.p&1);if(track==1)usedBranch=1;}
 win=((win''')
Path('online.cpp').write_text(s+'''
int main(int argc,char**argv){
 int part=atoi(argv[1]);ofstream f("online"+to_string(part)+".csv");
 f<<"seed,mode,n,learned,late,retained,branches,probes,reuse\\n";
 for(int seed=15000+part;seed<15240;seed+=8)for(int mode=0;mode<5;mode++){
 init(seed);mt19937 g(seed*41);int word[256];iota(word,word+256,0);shuffle(word,word+256,g);
 int labels[32];for(int i=0;i<32;i++)labels[i]=i%2;for(int i:{0,16})shuffle(labels+i,labels+i+16,g);
 exceptions.clear();memset(seen,0,sizeof seen);fill_n(cacheK,48,0);fill_n(cacheY,48,0);
 Edit none{-1,0,0,0};int acq[32]={},learned=0,probes=0,reuse=0;
 for(int q=0;q<32;q++){
 int t=labels[q],w=word[q];mt19937 gen(seed*100+q);
 auto mutate=[&](){int p[4];for(int i=0;i<4;i++){do{p[i]=gen()%144;}while(find(p,p+i,p[i])!=p+i);sgn[p[i]/3]^=1<<(p[i]%3);}};
 auto check=[&](Edit e){probes++;return probe(w,t,e,3)&1;};
 masks();bool hit=check(none),added=false;
 for(int a=1;a<128&&!hit;a++){mutate();masks();hit=check(none);}
 if(!hit&&mode==1){
 int temp[48];copy_n(sgn,48,temp);
 for(int j=0;j<16&&!hit;j++){mutate();masks();hit=check(none);}
 if(!hit){copy_n(temp,48,sgn);masks();}
 }
 if(!hit&&mode>=2){
 memset(reach,0,sizeof reach);memset(oldp,0,sizeof oldp);probe(w,t,none,2);vector<Edit> choices;
 for(int i=0;i<48;i++)for(int p=0;p<16;p++)if(oldp[i][p])
 for(int v=0;v<2;v++)for(U b=reach[i][p][v]&~seen[i][p][v];b;b&=b-1){
 int j=__builtin_ctzll(b);if(mode!=3||j==i%12)choices.push_back({i,p,j,v});}
 shuffle(choices.begin(),choices.end(),gen);
 auto rank=[](Edit e){return 2*(e.i/12)+(e.j!=e.i%12);};
 if(mode==4)stable_sort(choices.begin(),choices.end(),[&](Edit a,Edit b){return rank(a)<rank(b);});
 for(int j=0;j<min(16,(int)choices.size());j++)if(check(choices[j])){exceptions.push_back(choices[j]);hit=added=true;break;}
 }
 if(hit){
 learned++;acq[q]=1;usedBranch=0;
 assert(probe(w,t,none,1)&1);reuse+=usedBranch&&!added;
 for(int i=0;i<48;i++){cacheY[i]|=baseval[i]&~cacheK[i];cacheK[i]|=found[i];}
 }
 if(q==15||q==31){
 masks();int late=0,kept=0;
 for(int j=0;j<=q;j++){int z=probe(word[j],labels[j],none,4);if(acq[j])assert(z&1);late+=z==3;kept+=acq[j]&&(z==3);}
 f<<seed<<','<<mode<<','<<q+1<<','<<learned<<','<<late<<','<<kept<<','<<exceptions.size()<<','<<probes<<','<<reuse<<'\\n';
 }
 }
 }}
''')
