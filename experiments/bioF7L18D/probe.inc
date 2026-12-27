if(seen>=1024){
 using Edge=pair<int,int>;
 vector<Edge> group[2];
 bool cm[T];z.calm(cm);
 for(int q:z.valid){
   if(pv[q/8*NB/N].q>=0)continue;
   float u=z.mag(q)>=HI?0:z.up[q],d=z.mag(q)<=LO?0:z.dn[q];
   if(max(u,d)>0){
     int o=u>=d?1:-1;
     group[z.stir(q,o)].emplace_back(q,o);
   }
 }
 auto snapshot=z;
 auto eval=[&](vector<Edge> changes){
   auto z=snapshot;
   for(auto [q,o]:changes)z.bump(q,o);
   vector<int> a;
   vector<double> E;
   int flips=0,first=-1,calm=-1;
   for(int j=-1;j<32;j++){
     if(j>=0&&j/4==b/4)continue;
     E.push_back(-z.feel(aim(j==-1?b:j)));
     for(int t=0;t<END;t++){
       if(j<0){
         for(int i=0;i<N;i++)if(!z.forced(t,i)&&z.s.x[t+3][i]!=snapshot.s.x[t+3][i]){
             if(first<0)first=t;
             if(cm[t]&&calm<0)calm=t;
           }
           if(cm[t])for(int i=0;i<N;i++)if(!z.forced(t,i))
           flips+=z.s.x[t+3][i]!=snapshot.s.x[t+3][i];
       }else for(int i:rd)a.push_back(z.s.x[t+3][i]);
     }
   }
   if(changes.size()==1&&flips)fprintf(stderr,"%d,%d,%d,%d,%d,%d\n",seed,changes[0].first,first,cm[first],calm,flips);
   return make_tuple(a,E,flips);
 };
 auto [base,E0,zero]=eval({});
 assert(zero==0&&E0.size()==29&&E0[0]==-r1);
 mt19937 audit(seed+90210);
 vector<vector<int>> columns;
 for(int g:{0,1}){
   auto &v=group[g];shuffle(v.begin(),v.end(),audit);
   int count=v.size();if(count>16)v.resize(16);
   for(auto e:v){
     auto [a,E,f]=eval({e});
     double R=0;for(int j=1;j<=28;j++)R+=max(0.,E[j]-E0[j]);
     int D=0;for(int j=0;j<a.size();j++){a[j]-=base[j];D+=a[j]*a[j];}
     if(!g)columns.push_back(a);
     printf("edge,%d,%d,%d,%d,%d,%d,%d,%d,%.17g,%.17g,%d\n",seed,seen,b,g,count,e.first,e.second,f,E0[0]-E[0],R/28,D);
   }
 }
 auto&v=group[0];
 for(int k=1;k<v.size();k+=2){
   auto e=v[k-1],h=v[k];if(e.first/256==h.first/256)continue;
   auto [a,E,f]=eval({e,h});int dot=0,C2=0;
   for(int j=0;j<a.size();j++){
     int l=columns[k-1][j],r=columns[k][j],u=a[j]-base[j]-l-r;
     dot+=l*r;C2+=u*u;
   }
   printf("pair,%d,%d,%d,%d,%d\n",seed,e.first,h.first,dot,C2);
 }
 exit(0);
}
