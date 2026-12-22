from pathlib import Path
src=Path('../bioF7P1')
s=(src/'original.cpp').read_text()
Path('model.h').write_text(s[:s.index('int main(')]+'void init(G& a,int seed){\n'+s[s.index(' mt19937 g(77000'):s.index(' vector<vector<vector<int>>>M=')].replace('static G a,z;','')+'}\n')
s=(src/'run.cpp').read_text().replace('context:{0,1}','context:{1}').replace('"W","WR","H","D","C","CR"','"W","H","C","CR"')
s=s.replace('tmp=z;memcpy', '''if(ep!=64){
       ofstream out("states/"+to_string(seed)+"_"+mode+"_"+to_string(ep),ios::binary);
       out.write((char*)z.w,sizeof z.w);
       out.write((char*)z.del,sizeof z.del);
       out.flush();assert(out);
     }
     tmp=z;memcpy''')
Path('replay.cpp').write_text(s)
