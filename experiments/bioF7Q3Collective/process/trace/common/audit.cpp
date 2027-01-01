// Mechanism audit on the same evaluated seeds. No parameter changes.
struct Audit{
 long long cases=0,ticks=0,disagree=0,first=0,head=0,other=0,retained=0;
 void check(NetStudy m,const Task&t,int worlds){
   for(int j=0;j<m.active;j++)head+=nz(m.slots[j].b.run);
   ageAll(m);
   int bank[3];for(int i=0;i<3;i++)bank[i]=m.selectTest(t.h[i],false);
   for(int w=0;w<worlds;w++)for(int l=0;l<4;l++)for(int path=0;path<reps;path++)for(int i=0;i<3;i++){
     NetStudy::Q kept{};int x=path%4,y=x;
     bool differed=false;
     auto tick=[&](int op){
       NetStudy::Q reset{};
       x=m.emit(bank[i],x,t.op[op],kept);
       y=m.emit(bank[i],y,t.op[op],reset);
       ticks++;
       if(x!=y){disagree++;if(!differed)first++;differed=true;}
     };
     for(int k=0;k<delays[l];k++)tick(t.cmd[l][path][k]);
     tick(BR);tick(t.cmd[l][path][delays[l]]);tick(POST);cases++;
   }
 }
 void phase(NetStudy& m,const Task&t,int p,int w=1){
    History touched;
    auto prior=m;
    for(int r=1;r<=86;r++){
      part(m,t.lessons(p,w<0,r),r,touched);
      if(r==86||((p==1||p==3)&&(r==1||r==2||r==6||r==16)))check(m,t,p==3?1:2);
    }
    if(p==2){
       int a=prior.selectTest(t.h[0],false),b=prior.selectTest(t.h[1],false),c=prior.selectTest(t.h[2],false);
       assert(a!=b&&a!=c&&b!=c);
       for(int j:{b,c}){
         other++;
         retained+=sameOperand(prior.slots[j],m.slots[j]);
       }
    }
 }
};
int main(int argc,char**argv){
 assert(argc==3);gate='K';setMode(-2);
 int q=0;while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
 assert(q==50);
 for(int s=atoi(argv[1]);s<=atoi(argv[2]);s++){
   Audit a;Task t(s);NetStudy m(s,'S');
   for(int p=0;p<3;p++)a.phase(m,t,p);
   for(int w:{1,-1}){auto copy=m;a.phase(copy,t,3,w);}
   assert(a.cases==24*4*64*3&&a.ticks==24*64*3*(0+2+8+32+12));
   cout<<s<<','<<a.cases<<','<<a.ticks<<','<<a.disagree<<','<<a.first<<','<<a.head<<','<<a.other<<','<<a.retained<<'\n';
 }
}
