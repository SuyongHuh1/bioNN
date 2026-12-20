from pathlib import Path
s=Path('af.cpp').read_text().replace('8,32,128','8,16,32,128').replace('1,2,4,8','1,2,4').replace('ag:{0,1}','ag:{0,1,2,3,4}').replace('if((k==1&&ag)||(b==128&&k!=1))continue;', '''if(k==1&&ag!=0&&ag!=3)continue;
 if(k>1&&(ag==3||b==128))continue;
 if(ag==4&&k!=2)continue;
 if(b==128&&ag)continue;
 if(k==4&&b!=8)continue;''')
s=s.replace('if(ag){','if(ag&&ag!=3){').replace('elig[(l-1)*36+j]=y[j/3]^n.layer(x,l,test)[j/3];','''auto wire=[&](int i){return n.inv[l][i]?~x[n.p[l][i]]:x[n.p[l][i]];};
 int u=j/3*3;B other;
 for(int q=u;q<u+3;q++)if(q!=j&&!a[l][q])other^=wire(q);
 B local=wire(j)&other;
 assert(local==(y[j/3]^n.layer(x,l,test)[j/3]));
 elig[(l-1)*36+j]=ag==2?wire(j):local;''')
s=s.replace('S a{};int hit','long long toggles=0;S a{};int hit')
s=s.replace('S test=a;for(int j=h;j<h+k;j++)flip(test,order[j]);','''S test=a;vector<int> group;
 if(ag==4){
 geometric_distribution<int> skip(2./K);
 for(int id=skip(gen);id<K;id+=1+skip(gen))group.push_back(id);
 }else for(int j=h;j<h+k;j++)group.push_back(order[j]);
 if(ag==3)m=masks[r][(t+idx[order[h]])%16];
 for(int id:group)flip(test,id);
 toggles+=8*group.size();''').replace('for(int j=h;j<h+k;j++){\n int id=order[j];B used=ag?', 'for(int id:group){B used=ag&&ag!=3?').replace('<<3*K*b*k','<<toggles')
Path('confirm.cpp').write_text(s)
