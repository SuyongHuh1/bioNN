// core.v를 돌린다: ./sim 자극 -> 울림마다의 요약(R)과 삶이 끝날 때의 상태(D)
#include "Vcore.h"
#include <cstdio>
#include <vector>
int main(int n,char**v){ std::vector<unsigned> S; unsigned x; FILE*f=fopen(v[1],"r"); while(fscanf(f,"%x",&x)==1) S.push_back(x); S.push_back(0); Vcore t; unsigned q1=0; long c=0;
  auto tick=[&]{ t.clk=0; t.eval(); t.clk=1; t.eval(); }; t.rst=1; for(int i=0;i<4;i++) tick(); t.rst=0; t.go=1;
  while(!t.done){ t.sq=q1; q1=t.sa<S.size()?S[t.sa]:0; tick(); if(t.rw) printf("R %08x\n",t.rd); if(t.dw) printf("D %08x\n",t.dd); if(++c>400000000){ printf("X\n"); break; } }
  printf("C %u %u %u\n",t.cycles,t.beats,t.fires); }
