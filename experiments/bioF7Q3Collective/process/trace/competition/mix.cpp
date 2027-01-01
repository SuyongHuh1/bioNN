#define LIB
#include "model.hpp"
int main(int argc,char**argv){
 cout<<"seed,mode,weak,loss,event,relation,final,path,agree,rareHits,rareTotal\n";
 for(int seed=atoi(argv[1]);seed<=atoi(argv[2]);seed++){
    World w(seed);Analog b(seed,settings(),3);int n=0;
    for(int i:w.events){b.see(i/7,i%7,w.T[i]);if(++n%77==0)b.rest();}
    for(int j=0;j<20;j++)b.rest();
    for(char mode:string(argv[5])){
        Model m(b,mode,seed,atof(argv[3]),atof(argv[4]));vector<int> reference;
        if(mode)for(int epoch=0;epoch<4;epoch++){
            State z{};int j=0;for(int i:w.events)m.train(i/7,i%7,z,w.T[i],j++==0);
        }
        for(int weak:{0,1,2})for(int loss:{0,10,25,50,75,90,100}){
            auto d=m;d.prune(seed,loss,weak);
            bool idle=true;
            for(auto &head:d.h)for(int k=0;k<4;k++){
                if(head.b[k])idle=false;
                for(float v:head.R[k])if(v)idle=false;
            }
            int table[84];
            for(int i=0;i<84;i++)table[i]=d.base.ask(i/7,i%7);
            int ev=0,rel=0,hit=0,exact=0,agree=0,rare=0,rhit=0,idxq=0;
            for(int i=0;i<28;i++){
                int cnt=0;for(int j:{i,i+28,i+56}){
                    State z{};int p=d.step(j/7,j%7,z);
                    ev+=p==w.T[j];cnt+=p==w.typ[j];
                }
                rel+=cnt>=2;
            }
            for(int c=0;c<3;c++)for(int a=0;a<4;a++){
              State prefix[36]{};int saved[36]{},first[6]{};
              for(int q=0;q<216;q++){
                int s=a,t=a;State z{};bool good=true,r=false;
                for(int j=0,g=q;j<3;j++,g/=6){
                    int i=idx(c,t,g%6);r|=w.T[i]!=w.typ[i];t=w.T[i];
                    if(j==1&&q>=36){s=saved[q%36];z=prefix[q%36];}
                    else if(j==0&&q>=36){s=first[q%6];}
                    else {
                        s=idle?table[idx(c,s,g%6)]:d.step(4*c+s,g%6,z);
                        if(j==0)first[q%6]=s; if(j==1){saved[q]=s;prefix[q]=z;}
                    }good&=s==t;
                }
                if(!loss&&!weak)reference.push_back(s);
                agree+=s==reference[idxq++];hit+=s==t;exact+=good;rare+=r;rhit+=r&&s==t;
            }
            }
            cout<<seed<<','<<mode<<','<<weak<<','<<loss<<','<<ev<<','<<rel<<','<<hit<<','<<exact<<','<<agree<<','<<rhit<<','<<rare<<'\n';
        }
    }
 }
}
