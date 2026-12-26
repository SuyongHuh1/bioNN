"""Raw stream example. Replace the two adapters for a different sensor layout."""
from q3core import Core

# Wiring for this example, with two independent input switches, two intermediate
# sensors, and two terminal sensors. No event pairing or start timestamps.
CUES = ('left_button','right_button')
MIDDLE = ('motion','contact')
ENDS = ('open','closed')


class EdgeEncoder:
    def __init__(self):
        self.previous=set()

    def encode(self,active):
        levels=set(active)
        if levels-set(CUES+MIDDLE+ENDS+('mode_switch',)):
            raise ValueError('unmapped sensor')
        rising=levels-self.previous
        self.previous=levels
        cues=sorted(rising.intersection(CUES))
        return dict(a=cues,g=[int('mode_switch' in levels)] if cues else [],
                    b=[i for i,k in enumerate(MIDDLE) if k in rising],
                    y=sorted(rising.intersection(ENDS)))


def decode(events):
    return [(tick,MIDDLE[int(symbol)] if stage==1 else symbol)
            for tick,stage,symbol in events]


def stream():
    for t in range(48):
        yield [channel for channel,lo,hi in [
            ('left_button',0,2),('motion',7,10),('open',16,18),
            ('mode_switch',8,12),('right_button',10,12),
            ('contact',31,34),('closed',40,42)] if lo<=t<hi]


if __name__=='__main__':
    encoder=EdgeEncoder()
    core=Core([7,21],mode='raw',seed=42)
    for levels in stream():
        core.step(**encoder.encode(levels))
    core.flush()
    for button,mode in [('left_button',0),('right_button',1)]:
        print(button,mode,decode(core.recall(button,mode)))
