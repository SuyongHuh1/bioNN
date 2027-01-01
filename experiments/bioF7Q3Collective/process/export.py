from pathlib import Path
s=Path('test.cpp').read_text().split('    auto ref=')[0]
s='\n'.join(l for l in s.splitlines() if 'cout<<"seed,' not in l)
Path('export.cpp').write_text(s+'''
    cout<<setprecision(10);
    for(int i=0;i<4;i++){
        auto &q=m.m[i*7+6];int b=q.best();
        assert(b<0||q.c[b]<=k.theta);
        cout<<w.T[i*7+6];
        for(int d=0;d<48;d++)cout<<" "<<m.u[i*48+d];
        cout<<endl;
    }
    for(int v=0;v<4;v++){
        for(int d=0;d<48;d++)cout<<m.W[(24+v)*48+d]<<" ";
        cout<<endl;
    }
    break;
  }
}
''')
