#include <bits/stdc++.h>
using namespace std;
string mode,fileName;
mt19937 shuffler;
vector<vector<float>> tape(480);
vector<int> pos(480);
vector<float> avg(480),val(480);
double used=0,original=0,num=0,multi=0,extra=0,diff=0;
bool freezeFront=false,freezeBack=false,retainPay=true;
bool allow(int i,int j){
    if(freezeFront&&i<192&&j>=192&&j<384)return false;
    if(freezeBack&&i>=192&&i<384&&j>=384&&j<480)return false;
    return true;
}
void setup(string arm,int seed){
    mode=arm;fileName=to_string(seed)+".bin";shuffler.seed(seed+4954);
    if(arm.size()==4){
        freezeFront=arm[2]=='0';freezeBack=arm[3]=='0';retainPay=arm[1]=='P';
    }
    if(arm=="RO"||arm=="RM"||arm=="RT"){
        ifstream in(fileName,ios::binary);assert(in);
        double total=0,n=0;
        for(auto &v:tape){
            int k;in.read((char*)&k,sizeof(k));assert(in&&k>=0);
            v.resize(k);if(k)in.read((char*)v.data(),k*sizeof(float));assert(in);
            total+=accumulate(v.begin(),v.end(),0.);n+=k;
        }
        for(int i=0;i<480;i++){
            auto &v=tape[i];avg[i]=v.empty()?total/n:accumulate(v.begin(),v.end(),0.)/v.size();
            if(mode=="RT")shuffle(v.begin(),v.end(),shuffler);
        }
    }
}
void modify(const vector<int>& f){
    double before=0,after=0;
    for(int i:f)before+=val[i];
    if(mode=="RI"&&f.size()>1){
        auto ids=f;shuffle(ids.begin(),ids.end(),shuffler);
        float x=val[ids.front()];
        for(size_t k=1;k<ids.size();k++)val[ids[k-1]]=val[ids[k]];
        val[ids.back()]=x;
    }
    for(int i:f){
        if(mode=="R19")tape[i].push_back(val[i]);
        if(mode=="RT"||mode=="RM"||mode=="RO"){
            auto &v=tape[i];size_t j=pos[i]++;
            if(j>=v.size())extra++;
            if(mode=="RO")assert(j<v.size()&&v[j]==val[i]);
            val[i]=v.empty()||mode=="RM"?avg[i]:v[j%v.size()];
        }
        after+=val[i];
    }
    diff=max(diff,abs(after-before));
    original+=before;used+=after;num+=f.size();if(f.size()>1)multi+=f.size();
}
template<typename C,typename S>void finish(C&c,S&s){
    if(mode=="R19"){
        ofstream out(fileName,ios::binary);
        for(auto &v:tape){
            int k=v.size();out.write((char*)&k,sizeof(k));
            if(k)out.write((char*)v.data(),sizeof(float)*k);
        }
        assert(out);
    }
    if(mode=="RO")for(int i=0;i<480;i++)assert(pos[i]==int(tape[i].size()));
    if(mode=="RI")assert(diff<1e-9);
    for(int i=0;i<480;i++)for(int j=0;j<480;j++)
        if(!allow(i,j)&&!retainPay)assert(s.w[i*480+j]==c.s0.w[i*480+j]);
    cout<<"stats "<<setprecision(12)<<num<<" "<<original/num<<" "<<used/num<<" "<<extra/num<<" "<<multi/num<<" "<<diff<<"\n";
}
