from pathlib import Path
s=Path('../continual/extra.cpp').read_text()
s=s.replace('Bits trained,','''Bits locked,once,twice;
 void adjust(int j,float prev,float &x){
    if((mode=='1'||mode=='3')&&locked[j])x=prev+.25f*(x-prev);
 }
 void finish(){
    if(mode=='1'||mode=='2')locked|=once;
    if(mode=='3')locked|=twice;
    once.reset();twice.reset();
 }
 void replay(){
    if(mode!='4')return;
    int stage=seen.count()/4;
    for(int c=0;c<3;c++)for(int g=0;g<7;g++){
        if(!seen[c*28+g]||(c==context&&g==symbol))continue;
        State z{};int a=(stage+c*7+g)%4;
        for(int j=0;j<6;j++){
            auto copy=z;int y=m.step(4*c+a,g,copy);
            teach(4*c+a,g,y,z);a=y;
        }
    }
 }
 Bits trained,''')
s=s.replace('    b.see(a,g,y);','''    b.see(a,g,y);
    if(mode=='1'||mode=='3'){
        for(int i=0;i<48;i++)adjust(48*a+i,U[i],u[i]);
        for(int i=0;i<192;i++)adjust(576+192*g+i,W[i],w[i]);
    }''')
s=s.replace('c=b.m;b.rest();','''c=b.m;b.rest();
    if(mode=='1'||mode=='3'){
        for(int i=0;i<N[0];i++)adjust(i,u[i],b.u[i]);
        for(int i=0;i<N[1];i++)adjust(576+i,w[i],b.W[i]);
    }''')
s=s.replace('        for(int d=0;d<48;d++)if(h.R','''        if(mode=='1'||mode=='3'){
            for(int d=0;d<48;d++)adjust(2004+(4*g+j)*49+d,h.R[j][d],m.h[g].R[j][d]);
            adjust(2004+(4*g+j)*49+48,h.b[j],m.h[g].b[j]);
        }
        for(int d=0;d<48;d++)if(h.R''')
s=s.replace("if(mode=='O'&&k==2", "if(k==2")
s=s.replace('        if(v>0&&v<=cuts[k]*(count[k][i]?.5f:1.f)){','''        int id=offset[k]+i;
        bool shield=(mode=='2'||mode=='3')&&locked[id];
        if(k!=2&&count[k][i]&&v>0){twice[id]=twice[id]||once[id];once[id]=true;}
        if(v>0&&v<=cuts[k]*((count[k][i]||shield)?.5f:1.f)){
            locked[id]=once[id]=twice[id]=false;''')
s=s.replace('b.trainPath(p);','b.trainPath(p);b.finish();b.replay();')
s=s.replace('            int ev=','            b.finish();int ev=')
s=s[:s.index("            if(mode=='X')")]+s[s.index('            int mask='):]
s=s.replace("            b.assay(p,seed,i,hit);", """            cout<<','<<b.writes<<','<<b.deleted<<','<<b.locked.count();""")
s=s.replace('acquired,active,eligible,scope,reused,ko,rnd,overlap,writes,deleted,U,W,C,R','acquired,writes,deleted,locked')
s=s[:s.index(' void assay(')]+s[s.index('};\nvoid paths'):]
Path('main.cpp').write_text(s)
