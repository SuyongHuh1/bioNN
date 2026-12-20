s=open('deep.cpp').read().split(' for(int m:')[0]+'''
 for(int m:{0,1}){
 S s=n.init;mt19937 rng(3991*seed+t);int edits=0;
 geometric_distribution<int> skip(1./Q);
 for(int j=0;j<512;j++){
 int r=cues[j]; Row out=n.run(s,h);
 if(err(out,target)[r]){
 if(m==0){toggle(s,trial[j]);edits++;}
 else for(int q=skip(rng);q<Q;q+=1+skip(rng)){toggle(s,q);edits++;}
 }
 if(j==127||j==511){
 B wrong=err(n.run(s,h),target);int count=0;
 for(int i=0;i<12*D;i++)count+=__builtin_popcount(s[i]^n.init[i]);
 cout<<D<<','<<seed<<','<<t<<','<<m<<','<<j+1<<','<<(bad&test).count()<<','<<(bad&~wrong&test).count()<<','<<(~bad&wrong&test).count()<<','<<edits<<','<<count<<','<<(s==teacher)<<'\\n';
 }
 }
 }
 }
 }
}
'''
open('minimal.cpp','w').write(s.replace('mode,rest','mode,step'))
