// Compiled after the test fixture and meters from scope.cpp (see swap.sh).
struct Read {
 int old,ok;
 double delta,hi;
 Read(const World&o,Analog& model,int t){
    Run r(model,o.seed);Probes p(r,o,t);
    old=p.train.out;
    auto teach=[&](){State z=prefix(r.m,o,o.seq(t));r.teach(o.a[A],G6,2,z);};
    teach();Probes q(r,o,t);
    delta=(q.b.gap-p.b.gap)-(q.c.gap-p.c.gap);
    hi=(q.h.gap-p.h.gap)-(q.i.gap-p.i.gap);
    for(int i=1;i<6;i++)teach();
    Probes end(r,o,t);
    ok=p.b.out==1&&p.c.out==1&&end.b.out==(o.w*t>0?2:1)&&end.c.out==(o.w*t>0?1:2);
 }
};
struct Snapshot {
 int win,active,top,other;
 double gap;
 Snapshot(Analog& m,int a){
   auto& q=m.m[a*7+G6];int b=q.best();
   active=b>=0&&q.c[b]>m.k.theta;
   win=m.ask(a,G6);float x[4];top=m.said(a,G6,x);gap=x[2]-x[1];
   x[2]=-INFINITY;other=max_element(x,x+4)-x;
   assert(win==(active?b:top));
 }
};
void probe(World &o,int t,bool flipped){
 auto a=o.a;
 Read alone(o,o.pre,t);
 Analog m=o.pre;int j=0;
 for(int k:o.seq(t)){m.see(a[k],G6,2,j==2?32:1);j++;}
 Analog prior=m;
 Snapshot b0(m,a[B]);
 m.see(a[A],G6,2);
 Snapshot b1(m,a[B]),c1(m,a[C]);
 auto delta=[&](int k){return shared(m,a[k])-shared(prior,a[k]);};
 double y=delta(B)-delta(C),hi=delta(H)-delta(I);
 for(int j=0;j<5;j++)m.rest();
 Snapshot b5(m,a[B]),source(m,a[A]);
 Read normal(o,m,t);
 auto cut=m;
 fill_n(cut.m[a[A]*7+G6].c,4,0.f);
 Read hide(o,cut,t);
 assert(source.win==normal.old && source.top==hide.old);
 cout<<o.seed<<','<<o.w<<','<<t<<','<<flipped<<','<<alone.delta<<','<<alone.hi<<','
    <<alone.ok<<','<<y<<','<<hi<<','<<b1.win<<','<<c1.win<<','
    <<source.active<<','<<source.top<<','<<source.win<<','<<normal.delta<<','<<hide.delta<<','
    <<b0.gap<<','<<b1.gap<<','<<b5.gap<<','<<b0.other<<','<<b1.other<<','<<b5.other<<','
    <<b0.active<<','<<b1.active<<','<<b5.active<<','<<b5.win<<'\n';
}
int main(){
 gate='K';setMode(-2);cout<<setprecision(10);
 cout<<"seed,w,t,flip,r,rhi,ok,wgt,whi,b,c,direct,shared,full,normal,hide,pre,now,rest,pcomp,ncomp,rcomp,pdir,ndir,rdir,b5\n";
 for(int s=67001;s<=67256;s++)for(int w:{-1,1}){
   World left(s,w,false,false),right(s,w,false,true);
   assert(left.a==right.a);
   for(int k=0;k<12;k++)assert((left.right[k]!=right.right[k])==(k==B||k==C));
   for(int t:{-1,1}){probe(left,t,false);probe(right,t,true);}
 }
}
