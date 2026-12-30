# fixed.cpp에서: 한 번에 단서 하나만 울린다. 울림이 끝나야 다음 것이 시작한다. 시간은 1/32틱 격자에 놓인다
s=open('base.cpp').read()
def sub(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
sub('static float RN=0','static int SOLO=0; static float RN=0')
sub('return t>o.t;}','return t!=o.t?t>o.t:i>o.i;}')
sub('void flow(double until){ while(true){','bool alone=false; void flow(double until){ while(true){ if(alone&&lit.empty()) return;')
sub('if(!due.empty()&&due.back().first<t1)','if(!alone&&!due.empty()&&due.back().first<t1)')
sub('void start(int a,double t0,bool self){','void start(int a,double t0,bool self){ if(SOLO) t0=now=qt(now);')
sub('load(b); lit.push_back(move(b)); }','load(b); lit.push_back(move(b)); if(SOLO){ alone=true; flow(1e18); alone=false; } }')
s+='\nextern "C" void solo(int x){ SOLO=x; }\n'
open('solo.cpp','w').write(s)
# 몫 둘을 정수 나눗셈으로 (보드와 같은 답이 나오게), 끝난 울림의 답은 버린다, 울림마다 줄과 상태를 적는다
s=open('solo.cpp').read()
sub('float share=qz(min(1.f,now_/max(1.f,miss)),QS);','int n_=(int)now_,m_=max(1,(int)miss); float share=QS?min(16,(32*n_+m_)/(2*m_))/16.f:min(1.f,now_/max(1.f,miss));')
sub('join=qz(max(-1.f,(k.even*(hit-luck)-miss)/max(1.f,k.even*(hit-luck)+miss)),QS);','{ int H=(int)lround(256*k.even*(hit-luck)),M=(int)lround(256*miss),D=max(256,H+M),N=max(-D,H-M); join=QS?(33*D+32*N)/(2*D)/16.f-1:max(-1.f,(float)N/D); }')
sub('else if(kind==3){ Beat b=move(lit[wb]); lit.erase(lit.begin()+wb); finish(b.a,b.O,b.fired,b.self); }','else if(kind==3){ Beat b=move(lit[wb]); lit.erase(lit.begin()+wb); if(SOLO) while(!back_.empty()) back_.pop(); finish(b.a,b.O,b.fired,b.self); if(BL) state(b); }')
sub('static int SOLO=0;','static int SOLO=0; static FILE*BL=nullptr;')
sub('  bool alone=false;' if '  bool alone=false;' in s else 'bool alone=false;','''map<int,int> lab_[128]; int over=0,most=0; int lab(int g,int e){ if(e<0) return 0; auto&M=lab_[2*g+name[e][0]]; auto it=M.find(e); if(it==M.end()) it=M.insert({e,(int)M.size()}).first; most=max(most,it->second); return it->second; }
  // 상태를 한 줄로: 세포마다 말 8개, 이어서 묶임. 꺼진 것은 0
  void entries(vector<unsigned>&v){ for(int i=0;i<(int)q.size();i++) for(int g=0;g<L;g++){ auto&x=q[i].line[g]; unsigned z=0; if(q[i].on&&x.e>=0) z=1u|(unsigned)lround(x.w*64)<<1|lab(g/2,x.e)<<8|(x.by&15)<<12|(x.no>=0?1u<<16|(x.no&15)<<17:0); v.push_back(z); } for(int i=0;i<(int)q.size();i++) for(int a=0;a<A;a++){ auto it=hold[a].find(i); v.push_back(it==hold[a].end()?0:(unsigned)lround(it->second*64)); } }
  unsigned digest(unsigned h){ vector<unsigned> v; entries(v); for(unsigned x:v) h=((h<<5|h>>27)+x)^0x9E3779B9u; return h; }
  void state(Beat&b){ unsigned f=0,r=0,on=0; for(int i:b.fired) f|=1u<<i; for(auto&l:b.O) if(l.heard) r|=1u<<l.g; for(int i=0;i<(int)q.size();i++) on|=(unsigned)q[i].on<<i; if(getenv("FULL")){ vector<unsigned> v; entries(v); fprintf(BL,"E"); for(unsigned x:v) fprintf(BL," %u",x); fprintf(BL,"\\n"); } fprintf(BL,"S %u %u %u %u\\n",f,r,on,digest(f|r<<9|on<<17)); }
  void lines(Beat&b){ unsigned geo=0; for(int i=0;i<S*S;i++){ float dx=i%S-px[b.a],dy=i/S-py[b.a]; if(dx*dx+dy*dy<=arm[b.a]*arm[b.a]) geo|=1u<<i; } fprintf(BL,"B %d %u %d\\n",b.a,geo,(int)b.O.size()); for(auto&l:b.O){ vector<int> E(l.es); sort(E.begin(),E.end()); E.erase(unique(E.begin(),E.end()),E.end()); fprintf(BL,"L %d %d %d %d %d",l.g,(int)l.quiet,(int)lround(l.call*16),(int)lround(l.p*256),(int)E.size()); for(int e:E) fprintf(BL," %d %d %d %d",name[e][0],lab(l.g,e),(int)lround(how(l.g,e)*256),(int)(e==l.e[name[e][0]])); fprintf(BL,"\\n"); } }
  bool alone=false;''')
sub('load(b); lit.push_back(move(b)); if(SOLO)','load(b); if(BL) lines(b); lit.push_back(move(b)); if(SOLO)')
sub('if(!any) sleep(i); } ph=0; }','if(!any) sleep(i); } ph=0; if(BL){ unsigned on=0; for(int i=0;i<(int)q.size();i++) on|=(unsigned)q[i].on<<i; fprintf(BL,"N %u %u\\n",on,digest(on<<17)); } }')
s+='''
extern "C" void blog(const char*p){ if(BL) fclose(BL); BL=*p?fopen(p,"w"):nullptr; }
extern "C" int most(Net*m){ return m->most; }
extern "C" int entries(Net*m,unsigned*o){ vector<unsigned> v; m->entries(v); memcpy(o,v.data(),4*v.size()); return v.size(); }
// 보드에서 읽은 세포의 말과 묶임을 회로에 넣는다. 제 접점과 표시는 그대로 둔다
extern "C" void implant(Net*m,const unsigned*v){ int n=m->q.size(); for(int i=0;i<n;i++){ auto&c=m->q[i]; bool any=false; for(int s=0;s<m->L;s++){ unsigned z=*v++; auto&x=c.line[s]; x={}; if(z&1){ any=true; x.w=(z>>1&127)/64.f; int L=z>>8&15; for(auto&p:m->lab_[s]) if(p.second==L) x.e=p.first; x.by=z>>12&15; x.no=z>>16&1?(int)(z>>17&15):-1; } } c.on=any; c.mem.clear(); } for(auto&h:m->hold) h.clear(); for(int i=0;i<n;i++) for(int a=0;a<m->A;a++){ unsigned z=*v++; if(z) m->hold[a][i]=z/64.f,m->q[i].mem.insert(a); } }
'''
open('solo.cpp','w').write(s)
