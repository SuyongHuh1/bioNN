from pathlib import Path
s=Path('late.cpp').read_text().replace('4100','5100').replace('4228','9196').replace('"lateP"','"eq"').replace('"lateR"','"eqr"')
s=s.replace('for(type=0;type<4;type++)','for(type=2;type<3;type++)').replace('for(int scatter=0;scatter<=(type>=2);scatter++)for(delay=type<2;delay<=1;delay++)for(int gap:{16,64})','for(int scatter=0;scatter<1;scatter++)for(delay=1;delay<=1;delay++)for(int gap:{64})')
s=s.replace(' auto baseline=test(s,{});','''
 bool use[4][4]={};bool any=false;
 for(int a=0;a<4;a++)for(int b=a+1;b<4;b++){
 int n=0,m=0,d=0;
 for(int i=0;i<128;i++){
 n+=s.x[3][i]>>(a*4)&1;m+=s.x[3][i]>>(b*4)&1;
 for(int k=0;k<3;k++)d+=((s.x[3-k][i]>>(a*4))^(s.x[3-k][i]>>(b*4)))&1;}
 if(n==m&&n>0&&d>0)any=use[a][b]=true;}
 if(!any)continue;
 auto baseline=test(s,{});''')
s=s.replace('if((a/2!=b/2)&&(a%2!=b%2))continue;', 'if(a%2!=b%2||!use[a/2][b/2])continue;')
Path('equal.cpp').write_text(s)
