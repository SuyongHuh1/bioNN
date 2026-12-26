from trace import Trace
from pathlib import Path
from tempfile import TemporaryDirectory

def write(net,g,t,y):
    net.start("A",g)
    for tick in range(1,t+9):
        net.step(b="B" if tick==t else None)
    if not net.step(y=y):raise RuntimeError("write refused")

if __name__=="__main__":
    with TemporaryDirectory() as folder:
        path=Path(folder)/'contacts.json'
        m=Trace()
        write(m,'0',7,'Y')
        m.save(path)
        m=Trace.load(path)
        write(m,'1',21,'Z')
        m.save(path)
        m=Trace.load(path)
        for g,t,y in [('0',7,'Y'),('1',21,'Z')]:
            result=m.recall('A',g)
            print(g,result)
            assert result==[(t,1,'B'),(t+9,2,y)]
