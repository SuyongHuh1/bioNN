from pathlib import Path
s=Path('../split/f.hpp').read_text()
assert s.count('x[teacher]-x[o]<.75f')==1
s=s.replace('char gate;', '''char gate;
float criterion=.75f;
int tagArm;
int label[256];
void assignLabels(vector<int> ids,mt19937 &r,int n){
 shuffle(ids.begin(),ids.end(),r);
 for(int j=0;j<int(ids.size());j++)label[ids[j]]=j<n?1:j<2*n?2:0;
}
void selectSignal(int i){criterion=tagArm&&label[i]==tagArm?1.25f:.75f;}
template<class B,class F>void cut(B &b,int groups,F score){
 vector<float*> v;
 for(int g=0;g<groups;g++)for(int j=0;j<4;j++)for(int d=0;d<48;d++){
    for(auto p:{&b.m.h[g].R[j][d],&b.m.extra[g].R[j][d]})if(*p!=0)v.push_back(p);
 }
 stable_sort(v.begin(),v.end(),[](float*a,float*b){return abs(*a)<abs(*b);});
 int n=0;
 for(int loss:{0,25,50,75,90}){
    while(n<lround(v.size()*loss/100.))*v[n++]=0;
    score(loss,v.size()-n);
 }
}''').replace('x[teacher]-x[o]<.75f','x[teacher]-x[o]<criterion')
s=s.replace('mt19937 r(seed+332);','mt19937 r(seed+332),tag(seed+5432);assignLabels(train,tag,24);')
s=s.replace('for(int i:train){State z{};', 'for(int i:train){selectSignal(i);State z{};')
Path('core.hpp').write_text(s)
