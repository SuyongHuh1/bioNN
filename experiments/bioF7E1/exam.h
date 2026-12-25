// F7-E1 시험지. U3~U7의 과제를 회로와 떼어 묶었다. 회로는 cue()가 주는 순서대로 느끼고 answer()를 겪으면 된다.
// 회로가 갖추어야 할 것은 셋이다: 자극이 바뀌었을 때 느끼기, 그대로 머물기(또는 고요함), 다음 장면 떠올리기.
#pragma once
#include <bits/stdc++.h>
struct Exam{
 enum{XOR=1,BOTH,TWO,THREE,ORDER,RECENT,VARY};
 int W,M,D,G,n=32;bool held[64]={};           // held: 겪게 하지 않는 조합
 int nx[2][8],hA[8][4],hB[4][4],ga[8],gb[4],PS[24][8],PO[12][8][8],uA[4][4],g5[12],dur[3],same[8];std::mt19937 f;
 struct Step{const int*s;int t;};             // s가 0이면 고요함
 // W 세계, M 자극의 수(ORDER, RECENT. VARY에서는 가장 많을 때), D 자극 하나의 틱, G 첫 자극과 둘째 자극 사이에 끼는 틱(XOR). 그동안 늘 똑같은 무늬가 켜져 있다
 Exam(int seed,int type,int rev,int W,int M=2,int D=3,int G=0):W(W),M(M),D(D),G(G),f(seed*41+type*2+rev+5150){using namespace std;
  auto four=[](int*p,mt19937&g){for(int q=0;q<8;q++)p[q]=q<4;shuffle(p,p+8,g);};
  auto uniq=[&](int(*X)[8],int m,mt19937&g){for(int k=0;k<m;k++){bool ok;do{four(X[k],g);ok=1;for(int l=0;l<k;l++)ok&=!equal(X[k],X[k]+8,X[l]);}while(!ok);}};
  {mt19937 g(seed+31337);uniq(nx,2,g);}
  {mt19937 g(seed*2+rev+7070707);int t[12][8];uniq(t,8,g);uniq(t,4,g);auto bal=[&](int*p,int m){for(int i=0;i<m;i++)p[i]=i<m/2;shuffle(p,p+m,g);};int rl[32];bal(ga,8);bal(gb,4);for(auto&x:hA)bal(x,4);for(auto&x:hB)bal(x,4);bal(rl,32);
   bool ok;do{fill(held,held+64,false);int s=0,cb[4]={};for(int i=0;i<8;i++){int c[4]={0,1,2,3};shuffle(c,c+4,g);held[i*4+c[0]]=1;s+=ga[i]^gb[c[0]];cb[c[0]]++;}ok=s==4;for(int v:cb)ok&=v==2;}while(!ok);} // 첫 자극마다 둘째 하나를 뺀다. 답은 반반
  {mt19937 g(seed*2+rev+8080808),h(seed*3+type+9090);uniq(PS,24,g);for(int&d:dur)d=W!=THREE?3+h()%4:3+h()%2;
   for(auto&x:uA){int p[4]={0,0,1,1};shuffle(p,p+4,g);copy(p,p+4,x);}int pp[3][4];for(auto&p:pp){iota(p,p+4,0);shuffle(p,p+4,g);}for(int k=0;k<4;k++)g5[4+k]=g5[8+k]=k<2;shuffle(g5+4,g5+8,g);shuffle(g5+8,g5+12,g);
   if(W==THREE){n=64;for(int b=0;b<64;b++)held[b]=(pp[0][b/16]+pp[1][b/4%4]+pp[2][b%4])%4==0;}}
  {mt19937 g(seed*2+rev+8080808);vector<vector<int>> U;for(int k=0;k<12;k++)for(int v=0;v<(k?4:8);v++){vector<int> p(8);do{for(int q=0;q<8;q++)p[q]=q<4;shuffle(p.begin(),p.end(),g);}while(count(U.begin(),U.end(),p));U.push_back(p);copy(p.begin(),p.end(),PO[k][v]);}} // 순서 과제의 자극은 모두 다른 무늬
  {mt19937 g(seed*2+rev+6060606);bool ok;do{four(same,g);ok=1;for(auto&x:PS)ok&=!equal(same,same+8,x);}while(!ok);}}
 std::vector<Step> cue(int b){std::vector<Step> r;if(W<=THREE){int id[3]={W==THREE?b/16:b/4,W==THREE?8+b/4%4:8+b%4,16+b%4};for(int k=0;k<(W==THREE?3:2);k++){if(k==1&&G)r.push_back({same,G});r.push_back({PS[id[k]],dur[k]});}}
  else{int m=W==VARY?2+f()%(M-1):M;r.push_back({PO[0][b/4],D});for(int k=1;k<m-1;k++)r.push_back({PO[k][f()%4],D});r.push_back({PO[11][b%4],D});} // 사이의 자극은 겪을 때마다 아무렇게나
  r.push_back({0,12});return r;}
 void answer(int b,int*s)const{int A=b/4,B=b%4,z=ga[A%8]^gb[B];for(int q=0;q<8;q++)switch(W){
   case BOTH:s[q]=q<4?(q&1)^z:hA[A][q-4];break;case RECENT:s[q]=q<4?(q&1)^z:hB[B][q-4];break;case TWO:s[q]=q<4?hA[A][q]:hB[B][q-4];break;
   case THREE:s[q]=q<4?uA[b/16][q]:q<6?(q&1)^g5[4+b/4%4]:(q&1)^g5[8+b%4];break;default:s[q]=nx[z][q];}}
};
