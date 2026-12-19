"""Input values from the PackTwin spec, each with its source.

Keep every number the models use here, with where it came from. When you
change one (e.g. after choosing your datasheets in step 1.6), change the
source too. Units are SI unless the name says otherwise.

Reference numbers [n] are the spec's reference list.
"""

# --- Cell geometry: 18650 designation [30] ---------------------------------
CELL_DIAMETER_M = 0.018
CELL_HEIGHT_M = 0.065

# --- Cell thermal properties [5][6] ------------------------------------------
K_RADIAL_W_MK = 0.20          # Drake et al. 2014 [5], +/- 0.01
K_RADIAL_RANGE_W_MK = (0.20, 0.50)   # span of [5] and UMD TFAWS 2018 [6]; calibration bounds
K_AXIAL_W_MK = 30.4           # [5], +/- 1.5
CP_CELL_J_KGK = 1720.0        # [5], +/- 86
CELL_MASS_KG = None           # TODO step 1.6: from your reference datasheet
                              # (density = mass / cell volume)

# --- Aluminium 6061-T6 spreader plate [33] -----------------------------------
K_AL_W_MK = 167.0
RHO_AL_KG_M3 = 2700.0
CP_AL_J_KGK = 896.0

# --- Convection [9] ----------------------------------------------------------
H_FREE_RANGE_W_M2K = (2.0, 25.0)
H_FORCED_RANGE_W_M2K = (25.0, 250.0)
H_DESIGN_RANGE_W_M2K = (5.0, 50.0)    # spec design variable range

# --- NASA test conditions [1][2] ---------------------------------------------
DISCHARGE_CURRENT_A = 2.0
RATED_CAPACITY_AH = 2.0
END_OF_LIFE_CAPACITY_AH = 1.4         # 30 % fade
CUTOFF_V = {"B0005": 2.7, "B0006": 2.5, "B0007": 2.2, "B0018": 2.5}

# --- Requirements (assumptions until confirmed in step 1.6) -------------------
R1_MAX_CORE_C = 45.0
R2_MAX_SPREAD_C = 5.0
R5_AMBIENT_RANGE_C = (15.0, 35.0)

# --- Design variable ranges (spec, section 8) ---------------------------------
CELL_GAP_RANGE_M = (0.5e-3, 4e-3)
PLATE_THICKNESS_RANGE_M = (1e-3, 5e-3)
PAD_THICKNESS_RANGE_M = (0.5e-3, 2e-3)
PAD_K_RANGE_W_MK = None               # TODO step 1.6: from your pad datasheet
