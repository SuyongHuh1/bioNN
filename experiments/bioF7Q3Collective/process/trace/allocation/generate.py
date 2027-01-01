from pathlib import Path
s=Path('../longterm/code.cpp').read_text()
s=s.replace('char gate;', 'char gate;')
i=s.index(' int context=-1')
j=s.index(' Bits trained',i)
s=s[:i]+'''
 int context=-1,symbol=-1;
 unsigned char q[1372]{};
 Bits once,twice;
 float scale[1372]{};
 int perm[48];
 bool tagged(int i)const{
    return mode=='S'||mode=='T'||mode=='X'||(mode=='F'&&perm[i%49]<24);
 }
 void prepare(int g){
    int load[48]={};
    for(int i=0;i<1372;i++)if(i%49<48&&q[i]>=2)load[i%49]++;
    for(int i=196*g;i<196*g+196;i++)if(i%49<48){
        int d=i%49;
        scale[i]=(mode=='A'||mode=='T'||mode=='X')?4.f/(4+load[mode=='X'?perm[d]:d]):1.f;
    }
 }
 void finish(){
    for(int i=196*symbol;i<196*symbol+196;i++)if(i%49<48){
        if(aux(i)==0)q[i]=0;
        else if(twice[i])q[i]=min(3,q[i]+1);
        else if(q[i])--q[i];
    }
    once.reset();twice.reset();
 }
''' +s[j:]
s=s.replace('mode(rule),cuts(cut){}','''mode(rule),cuts(cut){
    iota(perm,perm+48,0);mt19937 r(t.seed+55921);shuffle(perm,perm+48,r);
 }''')
while "if(mode=='1'||mode=='3')" in s:
    i=s.index("if(mode=='1'||mode=='3')")
    s=s[:i]+s[s.index('}',i)+1:]
s=s.replace('for(int d=0;d<48;d++)if(h.R[j][d]!=m.h[g].R[j][d])mark(3,(4*g+j)*49+d);','''for(int d=0;d<48;d++){
            int i=(4*g+j)*49+d;
            float old=h.R[j][d], &x=m.h[g].R[j][d];
            if(old==x)continue;
            float rate=scale[i];
            if(q[i]&&tagged(i)&&abs(x)<abs(old))rate/=1+q[i];
            if(rate!=1)x=old+rate*(x-old);
            if(x!=old)mark(3,i);
        }''')
i=s.index('        int id=offset[k]+i;')
j=s.index('            int j=offset[k]+i;',i)
s=s[:i]+'''        float threshold=cuts[k]*(count[k][i]?.5f:1.f);
        if(k==3&&i%49<48){
            if(count[k][i]&&v>0){twice[i]=twice[i]||once[i];once[i]=true;}
            if(tagged(i))threshold/=1+q[i];
        }
        if(v>0&&v<=threshold){
            if(k==3){once[i]=twice[i]=false;q[i]=0;}
'''+s[j:]
s=s.replace('symbol=p.g;', 'symbol=p.g;prepare(symbol);').replace('b.symbol=g;','b.symbol=g;b.prepare(g);')
s=s.replace("gate=mode;NetRun b(t,'O',cut);","gate=mode=='O'?'O':'K';NetRun b(t,mode,cut);")
i=s.index('    for(char mode:modes){')
j=s.index('void mixture(',i)
s=s[:i]+Path('trial.inc').read_text()+s[j:]
s=s.replace('seed,mode,step,cue,hit,total,pairs,mask,acquired,writes,deleted,locked','seed,mode,arm,freq3,mid,first,last,final,pairs,stable,activeR,reused,writes,deleted')
Path('test.cpp').write_text(s)
