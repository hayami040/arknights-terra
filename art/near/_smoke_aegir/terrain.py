import numpy as np
def after(g):
    """海床往下拉：水越深拉得越多，再给一点礁石的起伏"""
    dep = np.clip(-g.d, 0, 60) / g.S; g.H = np.where(g.d < 0, -(2.0 + 9.0 * g.ramp(dep, 0, 40)) * g.S + g.noise(.12, 31, 5) * .9 * g.S * g.ramp(dep, 0, 6), g.H)
