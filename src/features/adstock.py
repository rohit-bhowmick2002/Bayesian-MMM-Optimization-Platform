import numpy as np

def geometric_adstock(x, alpha):
    """
    Geometric adstock transformation.
    x: input series
    alpha: decay rate (0 < alpha < 1)
    """
    x_adstocked = np.zeros(len(x))
    for i in range(len(x)):
        if i == 0:
            x_adstocked[i] = x[i]
        else:
            x_adstocked[i] = x[i] + alpha * x_adstocked[i-1]
    return x_adstocked
