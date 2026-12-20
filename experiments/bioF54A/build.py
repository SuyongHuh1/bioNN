s=open('frozen.cpp').read().split('int main(')[0]
s=s.replace('struct Learner{','double rate;\nstruct Learner{\n int zero=0,multi=0;')
s=s.replace('if(u>score[q]){if(!score[q])list[cnt++]=q;score[q]=u;}','if(u>score[q]){if(mode==D&&!score[q])list[cnt++]=q;score[q]=u;}')
s=s.replace(' for(int j=0;j<=int(pair);j++){\n bool local=', ''' if(mode!=D){
 int num=0;
 for(int q=0;q<M;q++)if(score[q]>0&&double(g())/4294967296.<-expm1(-rate*score[q])){
 assert(!age[q]&&okcell[q/8]);flip(q);num++;
 if(mode==E1){age[q]=8;pending.push_back(q);}
 }
 proposals+=num;zero+=num==0;multi+=num>1;return;
 }
 for(int j=0;j<=int(pair);j++){
 bool local=''')
assert 'expm1' in s
open('learner.h','w').write(s)
