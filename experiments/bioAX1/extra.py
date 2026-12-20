s=open('ax.cpp').read().replace('3100','3200').replace('3180','3280')
s=s.replace('"AW","cell","cellStrict","AWStrict","syn8","syn64","synMean","reverse"','"AW","rate","b4","b8","b16","b32","b64"')
s=s.replace(' bool strict=', ''' int block=m[0]=='b'?stoi(m.substr(1)):0;
 vector<B> masks;
 vector<array<int,8>> store;
 if(block)for(int j=0;j<64;j+=block){
   B w;for(int q=j;q<j+block;q++)w.set(keys[q]);masks.push_back(w);
   for(int i=0;i<N;i++){
    array<int,8> rec{};
    for(int k=0;k<8;k++){
     B x=ref[i/12][n.src[i][k]];if(n.inv[i]>>k&1)x.flip();
     rec[k]=(x&w&activity(ref,i)).count();
    }
    store.push_back(rec);
   }
 }
 bool strict=''').replace('strict=m!="AW"&&m!="cell"','strict=false')
s=s.replace('if(cell)mean','if(m=="rate"||cell)mean')
s=s.replace('     bool ok=', '''     double dr=m=="rate"?mean[i]-trace(y):0;
     bool ok=''')
s=s.replace('if(cell)cache','''if(block){
           int total=0;
           for(int b=0;b<(int)masks.size();b++)if((valid&masks[b])==masks[b])
             total+=store[b*N+i][k]-int((x&y&masks[b]).count());
           cache[i][k]=total/64.;
         }else if(m=="rate")cache[i][k]=dr*x.count()/64.;
         else if(cell)cache''')
open('extra.cpp','w').write(s)
