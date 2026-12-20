p='learner.h'
s=open(p).read().replace('mt19937 extra;', '''double mass=-1,eff=0; int depthSum=0;
 float mergeCredit(float x,float y,bool path){
 if(method==4||method==7)return x+y;
 if(method==3||method==6||method==(path?1:2))return x+(1.f-x)*y;
 return max(x,y);
 }
 mt19937 extra;''').replace('void flip(int q){','void flip(int q){depthSum+=distOut[q/8];').replace('if(p>=3&&w&&r>back[p][e.j])back[p][e.j]=r;', 'if(p>=3&&w)back[p][e.j]=mergeCredit(back[p][e.j],r,true);').replace('if(u>score[q]){if(mode==D&&!score[q])list[cnt++]=q;score[q]=u;}', '''if(u>0){if(mode==D&&!score[q])list[cnt++]=q;score[q]=mergeCredit(score[q],u,false);}''')
a=s.index(' if(mode!=D){');b=s.index(' blank+=!cnt;',a)
s=s[:a]+''' if(mass<0){
 mass=0;double squares=0;
 for(double x:score){assert(isfinite(x)&&x>=0);mass+=x;squares+=x*x;}
 eff=squares?mass*mass/squares:0;
 }
 if(mode!=D){
 int k=0;bool any=false;
 for(int q=0;q<M;q++)if(score[q]>0){
 any=true;
 if(double(g())/4294967296.<-expm1(-rate*score[q])){flip(q);k++;}}
 blank+=!any;zero+=!k;multi+=k>1;proposals+=k;return;
 }
''' +s[b:]
open(p,'w').write(s)
p='main.cpp';s=open(p).read().replace('18900:19000','19000:19200').replace('method==0?D:F','method<5?D:F').replace('Learner z','if(argc>2&&method==1)method=5; Learner z').replace('blank,miss,many,fill,cap','blank,mass,eff,depthSum').replace("<<z.miss<<','<<z.many<<','<<z.fill<<','<<z.cap","<<z.mass<<','<<z.eff<<','<<z.depthSum")
open(p,'w').write(s)
