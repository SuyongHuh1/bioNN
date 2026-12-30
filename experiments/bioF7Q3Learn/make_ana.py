"""보드의 회로(solo.cpp)에서 전류로 해야 할 일 넷을 바깥으로 뺀 libana.so를 만든다. 고리를 걸지 않으면 원래와 같다"""
import subprocess, os; from pathlib import Path; H = Path(__file__).resolve().parent; B = H.parent/'bioF7Q3Board'
s = (B/'solo.cpp').read_text()
def sub(a, b, n=1):
    global s; assert s.count(a) == n,(s.count(a),a[:90]); s = s.replace(a,b)
sub('static int SOLO=0;','''static int SOLO=0; typedef void(*Hook)(int what,int n,const double*in,double*out); static Hook HK=nullptr; static int SUM=0; static double AT[4]; ''')      # what: 1 경주 2 비율 둘 3 말의 쓰기 4 묶임의 쓰기. AT: 지금 다루는 자리(세포, 줄, 단서)
# 쓰기: 말(2)과 묶임(4)은 소자다
sub('template<int K> void pulse(float&w,float d,float z,bool plain=false){ pulse_<K>(w,d,z,plain); w=qz(w,QB); }','template<int K> void pulse(float&w,float d,float z,bool plain=false){ if(HK&&(K&6)&&d!=0){ wrote[ph]++; double in[]={w,d,AT[0],AT[1],AT[2]},o=0; HK(K==2?3:4,5,in,&o); w=o; return; } pulse_<K>(w,d,z,plain); w=qz(w,QB); }')
sub('return k.lev>0?max(x,1.f/k.lev):qz(w,QB); }','return HK&&(K&6)?x:k.lev>0?max(x,1.f/k.lev):qz(w,QB); }')
sub('if(k.lev>0) pulse<2>(x.w,wv*k.up,x.z); else x.w=qz(min(1.f,x.w+wv*jolt(k.up)),QB);','if(k.lev>0||HK){ AT[0]=i; AT[1]=s; pulse<2>(x.w,wv*k.up,x.z); } else x.w=qz(min(1.f,x.w+wv*jolt(k.up)),QB);')
sub('if(k.lev>0) pulse<2>(x.w,-q_*k.up,x.z); else x.w=qz(x.w-q_*jolt(k.up),QB);','if(k.lev>0||HK){ AT[0]=i; AT[1]=s; pulse<2>(x.w,-q_*k.up,x.z); } else x.w=qz(x.w-q_*jolt(k.up),QB);')
sub('{ float z=site(); c.line[s]={l.e[s&1],fresh_<2>','{ float z=site(); AT[0]=i; AT[1]=s; c.line[s]={l.e[s&1],fresh_<2>')
sub('float h=it->second; if(!f) pulse<4>','float h=it->second; AT[0]=i; AT[2]=a; if(!f) pulse<4>')
sub('float&h=hold[a][i]; pulse<4>','float&h=hold[a][i]; AT[0]=i; AT[2]=a; pulse<4>')
sub('if(l.e>=0){ pulse<2>(l.w,-k.leak,l.z,true);','if(l.e>=0){ AT[0]=i; AT[1]=&l-&q[i].line[0]; pulse<2>(l.w,-k.leak,l.z,true);')
sub('if(x.w<=0) x={};','if(x.w<=(HK?.02f:0.f)) x={};'); sub('if(l.w<=0) l={};','if(l.w<=(HK?.02f:0.f)) l={};'); sub('it->second=h; if(h<=0)','it->second=h; if(h<=(HK?.02f:0.f))'); sub('h=min(1.f,h); if(h>0)','h=min(1.f,h); if(h>(HK?.02f:0.f))')      # 읽어서 거의 안 흐르면 없는 것
# 비율 둘: 가입 점수와 깎는 몫
i = s.index('int H=(int)lround(256*k.even*(hit-luck))'); 
sub('int H=(int)lround(256*k.even*(hit-luck))','if(SUM||HK){ vector<double> in{(double)now_,(double)miss}; float P=0,N_=0; for(auto&l:O){ auto*x=match(i,l); if(x){ float v=k.even*(1-how(l.g,x->e)); P+=v; in.push_back(v); } else if(full(i,l.g)){ float v=1+k.even*l.p; N_+=v; in.push_back(-v); } } if(HK){ double o[2]; HK(2,in.size(),in.data(),o); share=o[0]; join=o[1]; } else join=(P-N_)/max(1e-6f,P+N_); } else { int H=(int)lround(256*k.even*(hit-luck))')
j = s.index('/16.f-1:max(-1.f,(float)N/D);'); s = s[:j]+'/16.f-1:max(-1.f,(float)N/D); }'+s[j+len('/16.f-1:max(-1.f,(float)N/D);'):]
# 경주: 다음 디지털 사건까지 전류를 모은다
sub('      float dt=max(0.,t1-now);','''      if(HK&&alone){ if(kind==4) kind=0; t1=until; if(!back_.empty()) t1=back_.top().t,kind=2; for(size_t x=0;x<lit.size();x++) if(lit[x].end<t1) t1=lit[x].end,kind=3,wb=x; auto&b=lit[0]; int ready=-1; for(size_t z=0;z<b.C.size();z++) if(!b.done[z]&&b.I[z]>0&&b.V[z]>=need(b.C[z])){ ready=z; break; }
        if(ready>=0){ b.done[ready]=1; back_.push({qt(now+k.back),b.C[ready],b.a}); continue; }
        vector<double> in{t1-now,(double)b.C.size()}; for(size_t z=0;z<b.C.size();z++){ int i=b.C[z]; size_t at=in.size(); in.push_back(i); in.push_back(b.V[z]); in.push_back(0); int n=0; if(!b.done[z]) for(auto&l:b.O) if(l.live){ float y=part(1)?1-l.p:1; if(!q[i].on){ if(l.call>0) in.push_back(-1),in.push_back(y*l.call),n++; } else if(auto*x=match(i,l)) in.push_back(x->w),in.push_back(y),n++; } in[at+2]=n; }
        vector<double> o(2+b.C.size()); HK(1,in.size(),in.data(),o.data()); for(size_t z=0;z<b.C.size();z++) if(!b.done[z]) b.V[z]=o[2+z]; if(o[0]>=0){ int z=(int)o[0]; now=min(t1,qt(now+o[1])); b.done[z]=1; back_.push({qt(now+k.back),b.C[z],b.a}); continue; } now=max(now,t1); if(!kind) return; if(kind==2){ Ans x=back_.top(); back_.pop(); answer(x.i,x.a); } else { Beat b2=move(lit[wb]); lit.erase(lit.begin()+wb); while(!back_.empty()) back_.pop(); finish(b2.a,b2.O,b2.fired,b2.self); if(BL) state(b2); } continue; }
      float dt=max(0.,t1-now);''')
s += '\nextern "C" void hook(Hook h){ HK=h; } extern "C" void sums(int x){ SUM=x; }\n'
(H/'ana.cpp').write_text(s); subprocess.run(['g++','-O2','-ffp-contract=off','-std=c++17','-shared','-fPIC','-o',str(H/'libana.so'),str(H/'ana.cpp')],check=True)
