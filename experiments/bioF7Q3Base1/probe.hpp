#pragma once
#include "tasks.hpp"
struct Point {
    int cell=-1;
    float prev=0,exc=0,fast=0,v=0,th=0,slow=0;
    float margin()const{return cell<0?-1e9f:v-th;}
};
struct Probe {
    int action=0;
    Point peak[2];
    void input(int i,float& e,float& h){
        if(i/width==8||i/width==9){
            if(action==1)h*=.5f;
            if(action==2)e*=1.1f;
        }
    }
    void before(int i,float prev,float exc,float fast,float v,float th,float slow){
        int j=i/width-8;
        if(j>=0&&j<2&&v-th>peak[j].margin())peak[j]={i,prev,exc,fast,v,th,slow};
    }
};
