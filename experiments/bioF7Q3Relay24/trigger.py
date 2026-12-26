"""Streaming E controller, one call per tick. No event identity or future inputs."""
class Trigger:
    def __init__(self,delta=14):
        if type(delta)!=int or delta<2:raise ValueError('delta >= 2')
        self.delta=delta
        self.history=0
        self.previous=False
        self.cooldown=0

    def step(self,pulse):
        if pulse and self.cooldown:
            raise ValueError('minimum inter-onset interval is 4 ticks')
        self.cooldown=3 if pulse else max(0,self.cooldown-1)
        veto=(self.history>>(self.delta-1))&1
        direct=pulse and not veto
        backup=self.previous and not (self.history&1) and not veto
        release=bool(direct or backup)
        self.previous=bool(pulse)
        self.history=((self.history<<1)|int(release))&((1<<self.delta)-1)
        return release

if __name__=='__main__':
    ctrl=Trigger()
    for t in range(44):
        if ctrl.step(t in (0,14,28,42)):print('start',t)
