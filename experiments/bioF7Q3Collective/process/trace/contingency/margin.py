"""Offline, bounded-norm margin with a direct check of the solution."""
import numpy as np
from scipy.optimize import linprog

# Optimize gamma subject to y (Z w + b) >= gamma and sum |w| <= 1.
# We verify the achieved margin directly in the original coordinates.
def certify(z,y):
    n,p=z.shape
    yz=y[:,None]*z
    A=np.block([[-yz,yz,-y[:,None],np.ones((n,1))],
                [np.ones((1,p)),np.ones((1,p)),np.zeros((1,1)),np.zeros((1,1))]])
    sol=linprog(np.r_[np.zeros(2*p+1),-1.],A_ub=A,b_ub=np.r_[np.zeros(n),1.],
                bounds=[(0,None)]*(2*p)+[(None,None),(None,None)],method='highs',
                options={'primal_feasibility_tolerance':1e-8,'dual_feasibility_tolerance':1e-8})
    assert sol.success,sol.message
    w=sol.x[:p]-sol.x[p:2*p]
    scale=max(1.,abs(w).sum())
    val=(y*(z@w+sol.x[-2])).min()/scale
    assert abs(val+sol.fun)<1e-6
    return max(val,0.)
