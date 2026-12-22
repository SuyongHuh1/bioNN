from pathlib import Path
s=Path('original.cpp').read_text()
assert 'int main(' in s
Path('model.h').write_text(s[:s.index('int main(')]+'void init(G& a,int seed){\n'+s[s.index(' mt19937 g(77000'):s.index(' vector<vector<vector<int>>>M=')].replace('static G a,z;','')+'}\n')
