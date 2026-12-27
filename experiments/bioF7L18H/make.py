"""Generate a copy of L18G with read-only continuations outside its decision path."""
from pathlib import Path
import subprocess,sys
s=subprocess.check_output([sys.executable,'make.py'],cwd='../bioF7L18G',text=True)
def insert(marker,code):
    global s
    assert s.count(marker)==1
    s=s.replace(marker,code+'\n'+marker)
insert('int skip=0,begin[5]', 'unique_ptr<Z> frozen[5]; int updates[5]={};')
# Replay the actual exogenous input b. No new RNG draws, no future answers.
insert('digest=digest*65537+b;', '''
 for(int h=1;h<=4;h++)if(frozen[h]&&(!skip||skip==h)&&step-begin[h]<=256){
    Z &f=*frozen[h];int rr=aim(b);
    copy(z.wv,z.wv+8,f.wv);
    f.feel(rr);
    f.learnRead(f.da.data(),f.R);
    updates[h]++;
 }
''')
insert('if(skip&&d==256)exit(0);', r'''
    if(d==0)frozen[id]=make_unique<Z>(z);
    assert(frozen[id] && updates[id]==d);
    auto a=*frozen[id],m=z,n=*frozen[id];
    m.rv=a.rv; n.rv=z.rv;
    auto aa=test(a),ma=test(m),na=test(n);
    assert(aa.counts==na.counts && t.counts==ma.counts);
    int nd=0;double dr=0;
    for(int j=0;j<N;j++)for(int k=0;k<8;k++)nd+=a.s.w[j][k]!=z.s.w[j][k];
    for(size_t j=0;j<z.rv.size();j++)dr+=(a.rv[j]-z.rv[j])*(a.rv[j]-z.rv[j]);
    printf("cross,%d,%.3f,%d,%d,%d,%d,%d,%ld,%.17g,%.17g,%.17g,%.17g,%d,%d,%d,%d,%d,%.17g\n",
           seed,PG,policy,id,step,d,skip>0,W,aa.loss,ma.loss,na.loss,t.loss,
           aa.correct,ma.correct,na.correct,t.correct,nd,dr);
''')
# Post hoc, fixed schedule. z has no temporary weights applied at these two points.
insert('unique_ptr<Z> frozen[5];','unique_ptr<Z> committed[5];')
insert('updates[h]++;', '''
    Z &c=*committed[h];
    memcpy(c.s.w,z.s.w,sizeof c.s.w);
    copy(z.wv,z.wv+8,c.wv);
    c.feel(rr);
    c.learnRead(c.da.data(),c.R);
''')
insert('if(skip&&d==256)exit(0);',r'''
    if(d==0)committed[id]=make_unique<Z>(z);
    auto shadow=*committed[id];
    memcpy(shadow.s.w,z.s.w,sizeof shadow.s.w);
    auto st=test(shadow);
    assert(st.counts==t.counts);
    printf("shadow,%d,%.3f,%d,%d,%d,%d,%d,%.17g,%d\n",seed,PG,policy,id,step,d,skip>0,st.loss,st.correct);
''')
print(s)
