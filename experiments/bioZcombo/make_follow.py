from pathlib import Path
s=Path('z.cpp').read_text().replace('int gain[48]', 'int address[48];int gain[48]').replace('h=a[12+i];','h=a[address[i]];').replace('if(store==1)','if(address[i]==12+i && gain[i]==0)').replace('if(address[i]==12+i && gain[i]==0)','if(!expanded[i])').replace('int address[48];','int address[48],expanded[48];')
s=s.replace('for(int store=0;store<=2;store++)for(int v=0;v<=12;v++){\n config(v);','''for(int store=1;store<=2;store++)for(int v=(store==1?0:15);v<=20;v++){
 config(0);for(int i=0;i<48;i++){
  int l=i/12;
  expanded[i]=(v==20)||(v>=16? l==v-16:((v>>l&1)&&rankC[i]<3));
  address[i]=12+i+(store==2&&expanded[i]? (i%12==11?-11:1):0);
 }''').replace('16200','16500').replace('16440','16740').replace('"train"','"follow"')
Path('follow.cpp').write_text(s)
