"""Reduced thermal models of one 18650 cell (steps 2.1 and 2.2). YOU write these.

The signatures and docstrings below set out what each function should do, so
that later steps (calibration 2.6, virtual sensor 4.4) can call them. The
physics, the discretisation and the code are yours: this is the graded core of
the project. Ask me for hints, a review of your equations, or help finding a bug.

Before you code, write down on paper:
  1. the two ODEs of the core/surface model (spec section 4, Lin et al. 2013),
  2. what each of R_c, R_u, C_c, C_s means physically and a first estimate of
     each from params.py (hint: C = m * c_p; how could you split it between
     core and surface? R_u ~ 1/(h A); R_c from radial conduction),
  3. the energy balance you will use as a check.
"""

from __future__ import annotations

import numpy as np


def two_state_rhs(t, T, I_of_t, R_int, R_c, R_u, C_c, C_s, T_f):
    """Right-hand side dT/dt for the core/surface model.

    Parameters
    ----------
    t : float               time [s]
    T : array (2,)          [T_core, T_surface] [deg C]
    I_of_t : callable       current [A] as a function of time
    R_int : float           internal electrical resistance [Ohm]
    R_c, R_u : float        core-surface and surface-coolant thermal resistance [K/W]
    C_c, C_s : float        core and surface heat capacity [J/K]
    T_f : float             coolant / ambient temperature [deg C]

    Returns
    -------
    array (2,)              [dT_core/dt, dT_surface/dt] [K/s]
    """
    raise NotImplementedError("Step 2.1: write the two ODEs here")


def simulate_two_state(t_s, I_of_t, params, T0_C):
    """Solve the core/surface model over the time points t_s.

    Use scipy.integrate.solve_ivp. Think about: which method (is it stiff?),
    what rtol/atol make sense for temperatures, and evaluating at t_s.

    Returns a dict with 't_s', 'T_core_C', 'T_surf_C'.
    """
    raise NotImplementedError("Step 2.1")


def energy_balance_error(result, I_of_t, params):
    """Relative error of: heat generated - heat stored - heat convected.

    This is your verification check for both models (target: under 1 %).
    """
    raise NotImplementedError("Step 2.1")


def radial_fd_model(t_s, I_of_t, R_int, h, T_amb_C, n_nodes=20, k_r=None):
    """1D radial finite-difference conduction model of the cell (step 2.2).

    Decide and justify in your report:
      - node placement (cell-centred? what happens at r = 0?),
      - the boundary condition at the outer radius,
      - why a radial-only model is a fair reference given k_z / k_r ~ 150,
      - how you will show the result is grid-independent (20 vs 40 nodes).

    Returns a dict with 't_s', 'r_m' (node radii) and 'T_C' (n_times x n_nodes).
    """
    raise NotImplementedError("Step 2.2")
