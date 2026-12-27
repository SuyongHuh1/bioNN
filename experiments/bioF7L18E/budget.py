# Applied by make.py only to the development MD5 path.
edit('long W=0,','''mt19937 inputs(seed+13000000),toggles(seed+14000000),gates(seed+15000000),draws(seed+16000000),filter(seed+17000000);
 unsigned long long digest=0;
 int step=0,hit=-1,at=-1,tries=0,canceled=0;
 long W=0,''')
edit('while(!done&&seen<lim*KT){int b=nxt>=0?nxt:mix()%(4*KT);','''while(step<lim){
      ++step;int b=inputs()%(4*KT);digest=digest*65537+b;
      double gate[16],draw[16],toggle[16];
      for(int g=0;g<16;g++){
       gate[g]=gates()/4294967296.;draw[g]=draws()/4294967296.;toggle[g]=toggles()/4294967296.;
      }''')
edit('p.on=mix()/4294967296.<PO;', 'p.on=toggle[&p-pv.data()]<PO;')
edit('if(bad){err++;bool fr=', 'if(bad&&W<4){err++;bool fr=')
a=s.index('if(PRT==3){static mt19937')
b=s.index('{double S=0;for(double v:tot)',a)
s=s[:a]+'''if(PRT==3){
 // Permute the binary exclusion flags within each pool, preserving candidate order.
 vector<int> ids[16];vector<char> flags[16];
 for(int i=0;i<cd.size();i++){
   auto [q,o]=cd[i].second;int g=q/8*NB/N;
   ids[g].push_back(i);flags[g].push_back(z.stir(q,o));
 }
 vector<char> drop(cd.size());
 for(int g=0;g<NB;g++){
   shuffle(flags[g].begin(),flags[g].end(),filter);
   for(int i=0;i<ids[g].size();i++)drop[ids[g][i]]=flags[g][i];
 }
 fill(tot.begin(),tot.end(),0);size_t w=0;
 for(size_t i=0;i<cd.size();i++)if(!drop[i]){
   tot[cd[i].second.first/8*NB/N]+=cd[i].first;cd[w++]=cd[i];
 }
 cd.resize(w);
}
''' + s[b:]
edit('mix()/4294967296.>PG*tot[g])?1e18:prop[b/4]()/4294967296.*t2[g]', 'gate[g]>PG*tot[g])?1e18:draw[g]*t2[g]')
edit('if(got){nxt=b;for(int g=0;g<NB;g++)if(pv[g].q<0)pv[g]=nw[g];}', '''if(got)for(int g=0;g<NB;g++)if(pv[g].q<0&&nw[g].q>=0){pv[g]=nw[g];tries++;}''')
edit('if(p.sc<-(RD?', 'if(W>=4){p.q=-1;canceled++;continue;}if(p.sc<-(RD?')
edit('z.bump(p.q,p.o);W++;if((W&1)', 'z.bump(p.q,p.o);W++;if(W==4){hit=step;at=pc(mask());}if((W&1)')
edit('else rej++;p.q=-1;}}}', 'else rej++;p.q=-1;}}if(W==4&&step==hit)for(auto&p:pv)if(p.q>=0){p.q=-1;canceled++;}}')
# Discard pending trials even when their pool index precedes the last commit.
edit('if(DIAG==2)printf("E,','''if(W==4)for(auto&p:pv)if(p.q>=0){p.q=-1;canceled++;}
     if(lim==4096){
       int pending=0;for(auto&p:pv)pending+=p.q>=0;
       assert(tries==W+rej+canceled+pending && step==4096 && seen==nOne+2*nTwo);
       printf("budget,%d,%.3f,%d,%d,%d,%ld,%d,%d,%d,%d,%ld,%d,%d,%ld,%ld,%llu\\n",
        seed,PG,PRT,int(QP),NOIN,W,hit,at,pc(mask()),tries,rej,canceled,pending,nOne,nTwo,digest);
       exit(0);
     }
     if(DIAG==2)printf("E,''')
