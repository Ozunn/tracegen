"""Optional independent exact core minimization (requires SciPy and NumPy)."""
import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint
from verify_windows import V, successors

words = sorted(V)
sets = sorted({tuple(sorted(s)) for s in successors.values()})
A = np.array([[w in s for w in words] for s in sets], dtype=float)
r = milp(np.ones(len(words)), integrality=np.ones(len(words)), bounds=Bounds(0, 1), constraints=LinearConstraint(A, 1, np.inf))
assert r.status == 0
print('Optimal minimum page cover ignoring all-start:', r.fun)
assert round(r.fun) == 233
