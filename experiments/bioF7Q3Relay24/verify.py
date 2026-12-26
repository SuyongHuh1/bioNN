from trigger import Trigger
from collections import deque
from test24 import timing,Front

def exhaustive(delta):
    # State exploration starts at rest. 'pending' belongs to the checker.
    todo=deque([(0,False,0,False)])
    seen=set(todo)
    while todo:
        hist,previous,cooldown,pending=todo.popleft()
        for pulse in ([False] if cooldown else [False,True]):
            unit=Trigger(delta)
            unit.history,unit.previous,unit.cooldown=hist,previous,cooldown
            out=unit.step(pulse)
            assert not (pending and pulse)
            assert not (out and (hist>>(delta-1))&1)
            assert not pending or out
            assert not out or pulse or pending
            state=(unit.history,unit.previous,unit.cooldown,pulse and not out)
            if state not in seen:
                seen.add(state)
                todo.append(state)
    print('delta reachable_states',delta,len(seen))

for d in (13,14):exhaustive(d)
for seed in range(512000,512064):
    for gap in ['jitter',14,10]:
        times=timing(84,seed+123,gap)
        ref=Front('E',(7,21),0)
        unit=Trigger()
        active=set(times)
        assert [t for t in range(times[-1]+2) if unit.step(t in active)]==[ref.pulse(t) for t in times]
print('192 test streams matched')
