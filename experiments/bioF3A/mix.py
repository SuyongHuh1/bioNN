from pathlib import Path
s=Path('extra.cpp').read_text().replace('8000+id','9000+id').replace('seed<8512','seed<9512').replace('"extra"','"mix"')
s=s[:s.index(' State a[2],b[2];')]+'''
 for(int a=0;a<2;a++)for(int b=0;b<2;b++)for(int span:{1,4,16}){
 State z;
 for(int j=0;j<16;j+=span){
 for(int k=j;k<j+span;k++)block(z,n,3,0,a,order[k]);
 for(int k=j;k<j+span;k++)block(z,n,3,1,b,order[k+16]);
 }
 eval(z,"a"+to_string(span),0,a,64);eval(z,"b"+to_string(span),1,b,64);
 }
 }
}
'''
Path('mix.cpp').write_text(s)
