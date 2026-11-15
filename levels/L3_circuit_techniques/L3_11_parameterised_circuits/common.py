"""L3-11 exact formulas for the circuit RX(phi) then RY(theta) on |0>.
Bloch vector after both gates: (sin(theta) cos(phi), -sin(phi), cos(theta) cos(phi))."""
import numpy as np


def exp_z(theta, phi):
    return np.cos(theta) * np.cos(phi)        # symmetric in theta and phi!


def exp_x(theta, phi):
    return np.sin(theta) * np.cos(phi)        # NOT symmetric


def grad_z(theta, phi):
    return -np.sin(theta) * np.cos(phi), -np.cos(theta) * np.sin(phi)


def parameter_shift(f, theta, phi):
    """d<Z>/dtheta, d<Z>/dphi from 4 extra circuit runs (exact for RX/RY/RZ gates)."""
    s = np.pi / 2
    return ((f(theta + s, phi) - f(theta - s, phi)) / 2,
            (f(theta, phi + s) - f(theta, phi - s)) / 2)
