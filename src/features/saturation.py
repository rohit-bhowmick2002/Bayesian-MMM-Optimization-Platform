import numpy as np

def hill_saturation(x, alpha, gamma):
    """
    Hill function for saturation.
    alpha: shape parameter
    gamma: inflection point (half-saturation)
    """
    return x**alpha / (x**alpha + gamma**alpha)

def log_saturation(x, mu=1.0):
    """
    Simple log saturation.
    """
    return mu * np.log1p(x)
