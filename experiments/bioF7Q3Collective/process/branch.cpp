#define main first_test
#include "../cells/analog/analog.cpp"
#undef main
int main(){
        Knob k{}; k.D=48;k.lr=.1;k.ud=.1;k.wd=.3;k.co=.03;k.all=.01;k.act=1;k.shock=20;k.sure_=.5;k.gate=.2;k.beta=1;k.own=2;k.grain=.4;k.down=.25;k.theta=.2;k.free=1.2;k.age=1;k.fade=.1;

 cout<<"seed,loop,steps,ambiguous,first\n";
 for(int seed=15501;seed<=16000;seed++){
    int count=0,steps=0,amb=0,first=0;
    for(int test=0;test<2;test++){
      mt19937 gen(seed);
      // F has a non-cyclic alternative, or needs history to leave state zero.
      int p[4]={0,1,2,3};shuffle(p,p+4,gen);
      vector<pair<int,int>> edges;
      if(test==0) edges={{0,1},{1,2},{2,3},{3,3}};
      else edges={{0,1},{1,0},{0,2},{2,0}};
      Analog r(seed,k,3);
      for(int rep=0;rep<16;rep++)for(auto e:edges)r.see(p[e.first],6,p[e.second]);
      for(int j=0;j<5;j++)r.rest();
      int a=p[0];bool good=true;
      for(int j=0;j<4;j++){
        a=r.ask(a,6);
        bool right=a==p[edges[j].second];
        if(!test)steps+=right;
        else if(!j)first+=right;
        good&=right;
      }
      if(test)amb+=good;else count+=good;
    }
    cout<<seed<<','<<count<<','<<steps<<','<<amb<<','<<first<<'\n';
 }
}
