from pathlib import Path
s=Path('test.cpp').read_text().replace('void paths(', 'bool omit0;\nvoid paths(').replace('for(int lap=0;', '''if(omit0)tasks.erase(remove_if(tasks.begin(),tasks.end(),[](auto&p){return !p.g;}),tasks.end());
 for(int lap=0;''').replace('i<21','i<int(tasks.size())').replace('completed(b,tasks,21)','completed(b,tasks,tasks.size())').replace('Task t(i,0);',"omit0=*argv[5]=='X';Task t(i,0);").replace('flips=prior;','testN(b);flips=prior;')
Path('switch.cpp').write_text(s)
