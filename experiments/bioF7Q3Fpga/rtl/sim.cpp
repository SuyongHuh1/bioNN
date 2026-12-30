// C++ 회로가 적어 둔 실제 신호를 Verilog 접점에 넣고, 한 박자 뒤의 상태를 견준다
#include "word_sim.h"
#include <cstdio>
using namespace cxxrtl_design;
int main(int n,char**v){ FILE*f=fopen(v[1],"r"); p_word t; int ov,ow,ob,on,m,fr,q,tg,sh,nv,nw,nb,nn,s; long N=0,bad=0,up=0,dn=0,ec=0,gone=0;
  auto tick=[&]{ t.p_clk.set<bool>(false); t.step(); t.p_clk.set<bool>(true); t.step(); };
  while(fscanf(f,"%d %d %d %d %d %d %d %d %d %d %d %d %d %d",&ov,&ow,&ob,&on,&m,&fr,&q,&tg,&sh,&nv,&nw,&nb,&nn,&s)==14){
    t.p_v.set<bool>(ov); t.p_nv.set<bool>(on<16); t.p_w.set<unsigned>(ow); t.p_ev.set<unsigned>(5); t.p_by.set<unsigned>(ob); t.p_no.set<unsigned>(on&15);
    t.p_lit.set<bool>(true); t.p_fire.set<bool>(true); t.p_a__on.set<bool>(true); t.p_a.set<unsigned>(m?5:6); t.p_quiet.set<bool>(q); t.p_tag.set<unsigned>(tg); t.p_fresh__ok.set<bool>(fr); t.p_share.set<unsigned>(sh); t.p_take.set<bool>(false); tick();
    bool V=t.p_v.get<bool>(),NV=t.p_nv.get<bool>(); unsigned W=t.p_w.get<unsigned>(),B=t.p_by.get<unsigned>(),O=t.p_no.get<unsigned>();
    bool ok=V==(bool)nv&&(!nv||(W==(unsigned)nw&&B==(unsigned)nb&&NV==(nn<16)&&(nn>=16||O==(unsigned)nn))); N++; up+=nw>ow; dn+=nv&&nw<ow; ec+=!m&&nv&&nw==ow; gone+=!nv; if(!ok&&bad++<5) printf("다름: 전 %d %d %d %d | %d %d %d %d %d | C++ %d %d %d %d | RTL %d %u %u %d/%u\n",ov,ow,ob,on,m,fr,q,tg,sh,nv,nw,nb,nn,V,W,B,NV,O); }
  printf("견준 사건 %ld, 다른 것 %ld (굳음 %ld, 깎임 %ld, 반대했으나 그대로 %ld, 지워짐 %ld)\n",N,bad,up,dn,ec,gone); }
