import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from q3core import Core,Calibration
from demo import present
from bench import fit


class TestCore(unittest.TestCase):
    def test_calibration(self):
        self.assertEqual(fit(514000),[[7,21]]*16)
        with self.assertRaises(ValueError):
            Calibration().finish()

    def test_branch(self):
        m=Core([7,21],seed=42)
        present(m,[('rain',0,[(7,2,'umbrella'),(21,2,'home')])],[64])
        self.assertEqual(m.recall('rain',0),[(7,1,'2'),(16,2,'umbrella'),(21,1,'2'),(30,2,'home')])
        self.assertFalse(m.recall('rain',1))
        self.assertFalse(m.recall('rain',[]))

    def test_resume_live(self):
        for mode in ['raw','controlled']:
            m=Core([7,21],mode,42)
            copy=Core([7,21],mode,42)
            with TemporaryDirectory() as tmp:
                p=Path(tmp)/'checkpoint'
                # Interrupt at every tick, including grants, traces and races.
                for t in range(124):
                    data={0:dict(a='a',g=0),7:dict(b=0),14:dict(a='c',g=1),
                          16:dict(y='Y'),21:dict(b=[0,1]),22:dict(b=1),
                          30:dict(y=['Y','Z']),31:dict(y='Z')}.get(t,{})
                    self.assertEqual(m.step(**data),copy.step(**data))
                    copy.save(p)
                    copy=Core.load(p)
                    self.assertEqual(m.summary(),copy.summary())
                    self.assertEqual(m.recall('a',0),copy.recall('a',0))
                self.assertEqual(m.cells,copy.cells)
                self.assertTrue(m.cells)
                self.assertEqual(m.write_rng.getstate(),copy.write_rng.getstate())

    def test_read_during_writes(self):
        m=Core([7,21],seed=3)
        present(m,[('a',0,[(7,0,'Y')])],[64])
        first=m.recall('a',0)
        self.assertTrue(first)
        for t in range(17):
            m.step(**{0:dict(a='c',g=1),7:dict(b=1),16:dict(y='Z')}.get(t,{}))
        self.assertTrue(m.heap)
        self.assertEqual(first,m.recall('a',0))
        self.assertFalse(m.recall('c',1))
        m.flush()
        self.assertTrue(m.recall('c',1))

    def test_controller(self):
        m=Core([7,21],'controlled')
        grants=[]
        for i in range(44):
            if m.step('a',0) if i%14==0 else m.step():
                grants.append(i)
        self.assertEqual(grants,[0,15,28,43])
        with self.assertRaises(ValueError):m.step('a',1)
        with self.assertRaises(ValueError):m.step(b=16)

    def test_cli(self):
        with TemporaryDirectory() as tmp:
            args=[sys.executable,str(Path(__file__).with_name('q3core.py')),str(Path(tmp)/'m')]
            frames=[{'a':'x','g':0}]+[{}]*6+[{'b':1}]+[{}]*8+[{'y':2},{'op':'save'}]
            subprocess.run(args+['--delays','7','21'],input='\n'.join(map(json.dumps,frames)),
                           capture_output=True,text=True,check=True)
            out=subprocess.check_output(args,input='{"op":"flush"}\n{"op":"read","a":"x","g":0}\n',text=True)
            self.assertEqual(json.loads(out.splitlines()[-1]),[[7,1,'1'],[16,2,'2']])


if __name__=='__main__':
    unittest.main()
