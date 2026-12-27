"""Generate a diagnostic copy of the MD5 path. Leave the source untouched."""
from pathlib import Path
s = Path('../bioF7K2/run.cpp').read_text()
def edit(old, new):
    global s
    assert s.count(old)==1, old
    s=s.replace(old,new)

edit('struct Z{',r'''
using U64=unsigned long long;
U64 hashbuf(const void* ptr,size_t n){
 const unsigned char*p=(const unsigned char*)ptr;
 U64 h=1;
 for(size_t j=0;j<n;j+=8){U64 a=0;memcpy(&a,p+j,min(size_t(8),n-j));h=(h^a)*1099511628211ull;}
 return h;
}
struct Count:mt19937{
 using mt19937::mt19937;
 unsigned pos=0,last=0;
 result_type operator()(){pos++;return last=mt19937::operator()();}
};
bool detail=false;
struct Z{''')
edit('mt19937 ord[8]', 'Count ord[8]')
edit('long W=0,','''int step=0;
 fprintf(stderr,"init %d %d %llx %llx %llx\\n",type,rev,hashbuf(bp->th,sizeof bp->th),hashbuf(z.th,sizeof z.th),hashbuf(z.s.w,sizeof z.s.w));
 long W=0,''')
edit('put(0,1);seen++;double r1=',r'''
 ++step; int start=seen+1;
 detail=getenv("AT") && to_string(type)+"."+to_string(rev)+"."+to_string(step)==getenv("AT");
 U64 cand=0,dir=0,sel=0,sc=0,active=0;
 for(auto&p:pv)if(p.q>=0)active=active*65537+4*p.q+p.o+1+p.on;
 put(0,1);seen++;double r1=''')
edit('bool bad=z.lines',r'''U64 fire=hashbuf(z.s.x+3,END*sizeof z.s.x[0]);
 U64 read=hashbuf(z.R,sizeof z.R),out=hashbuf(z.pl,sizeof z.pl),second=0;
 if(detail)fprintf(stderr,"input %d mix %u r1 %a\n",b,mix.pos,r1);
 bool bad=z.lines''')
edit('B+=(1.f-B)*r;',r'''float before=B;B+=(1.f-B)*r;
 if(detail&&r)fprintf(stderr,"back %d %d %d %d %a %a %a\n",t,i,k,e.j,before,r,B);''')
edit('X+=(1.f-X)*uu;',r'''float old=X;X+=(1.f-X)*uu;
 if(detail&&uu)fprintf(stderr,"weight %d %d %d %a %a %a\n",t,i,k,old,uu,X);''')
edit('static vector<double> tot;tot.assign',r'''
 cand=hashbuf(z.up.data(),4*M)^hashbuf(z.dn.data(),4*M)*31;
 static vector<double> tot;tot.assign''')
edit('if(H>0&&PRT',r'''if(H>0)dir=dir*65537+2*q+o+1;
 if(detail&&H>0)fprintf(stderr,"candidate %d %d %a %a\n",g,q,U,D);
 if(H>0&&PRT''')
edit('x[g]=(PG>0&&mix()/4294967296.>PG*tot[g])?1e18:prop[b/4]()/4294967296.*tot[g];',r'''{
 x[g]=(PG>0&&mix()/4294967296.>PG*tot[g])?1e18:prop[b/4]()/4294967296.*tot[g];
 if(detail)fprintf(stderr,"gate %d %u %a %a %a %a\n",g,mix.pos,mix.last/4294967296.,PG*tot[g],tot[g],x[g]);
 }''')
edit('x[g]-=c.first;',r'''x[g]-=c.first;
 if(detail&&x[g]<1e17)fprintf(stderr,"draw %d %d %d %a %a\n",g,c.second.first,c.second.second,c.first,x[g]);''')
edit('put(0,-1);if(any)',r'''
 if(got)for(int g=0;g<NB;g++)if(pv[g].q<0&&nw[g].q>=0){
 sel=sel*65537+2*nw[g].q+nw[g].o+1;
 if(detail)fprintf(stderr,"pick %d %d %d\n",g,nw[g].q,nw[g].o);}
 put(0,-1);if(any)''')
edit('double r2=z.feel(r);','double r2=z.feel(r);second=hashbuf(z.s.x+3,END*sizeof z.s.x[0]);')
edit('if(p.sc<-(RD?',r'''sc=sc*65537+hashbuf(&p.sc,8);
 if(detail)fprintf(stderr,"trial %d %d %d %a %d\n",p.q,p.o,p.on,p.sc,p.n);
 if(p.sc<-(RD?''')
edit('else rej++;p.q=-1;}}}',r'''else rej++;p.q=-1;}}
 fprintf(stderr,"%d %d %d %d %d %u %u %llx %llx %llx %llx %llx %llx %llx %llx %llx %llx %ld %ld %llx\n",
 type,rev,step,start,b,mix.pos,prop[b/4].pos,active,fire,read,out,cand,dir,sel,second,sc,hashbuf(z.rv.data(),8*z.rv.size()),W,rej,hashbuf(z.s.w,sizeof z.s.w));
 if(detail)exit(0);
 }''')
print(s)
