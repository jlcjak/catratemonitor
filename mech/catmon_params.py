"""CatMon pod (case v2): every shared dimension, in mm.

Coordinates: board centre = pod axis = origin, +X east, +Y north (ESP32 antenna), seen from the
TOP; Z up with z = 0 at the PCB BOTTOM face.  KiCad (x, y) -> here (x - 100, 100 - y).

Tags:  BOARD  = comes from the PCB layout: update after the layout round, then rerun the scripts.
       WS     = Waveshare 1.54" e-Paper Module (G): see README "Sources".
       ASSUME = not in any drawing; measure on the real part before printing the final case.
"""
import math

# ================================================================ board (BOARD)
BOARD_R = 28.0              # Ø56 full circle, no flat
BOARD_T = 1.6
PCB_TOP_Z = BOARD_T
MOUNT_HOLES = [(-14.0, 9.0), (14.0, 9.0), (0.0, -16.0)]     # M2, Ø2.2, Ø4.5 keepout
MOUNT_HOLE_D = 2.2

# optics, bottom side
LED_POS = [(0.0, 2.2), (0.0, -0.6), (0.0, -3.6)]            # D4 IR, D5 red, D6 IR (2nd VSMY12940)
LED_BODIES = [(3.2, 1.6, 1.1), (3.5, 2.8, 0.8), (3.2, 1.6, 1.1)]   # x, y, height
LED_COURT = (-2.75, -5.0, 2.75, 3.2)                        # LED courtyards x0, y0, x1, y1
BARRIER_STRIP = (2.75, 4.80)                                # part-free strips at |x| = 2.75..4.80
PD_POS = [(-7.0, 0.0), (7.0, 0.0)]                          # D8, D7 (VBPW34S), long side along Y
PD_BODY = (3.9, 4.4)                                        # x, y
PD_PADS_Y = 4.48                                            # pads reach +-4.48 in y
PD_H_MAX = 1.3
LED_H_MAX = 1.1

# top side
ANT_Y_MIN = 12.9            # antenna keepout: y >= 12.9, |x| <= 6.6, to the north edge
ANT_X_HALF = 6.6
U5_BOX = (-6.6, 1.7, 6.6, 18.3, 2.4)                        # ESP32-C3-MINI-1: x0, y0, x1, y1, h
USB_FRONT_X = -28.45        # J1 receptacle mouth (0.45 beyond the board edge)
USB_Y = 0.0
USB_W, USB_H, USB_DEPTH = 8.94, 3.26, 7.35
USB_AXIS_Z = PCB_TOP_Z + 1.63
USB_PEGS = [(-25.9, -4.32), (-25.9, 4.32), (-21.72, -4.32), (-21.72, 4.32)]   # shield pegs, 0.7 below the PCB
USB_PLUG = (12.6, 6.6)      # plug overmold (y, z) the opening must admit
SW_Y = -4.0                 # SW1 slide switch at the east edge, slides along Y
SW_BODY_X = (25.4, 28.0)    # body back / front (front flush with the board edge)
SW_BODY = (2.6, 6.7, 1.4)
SW_TIP_X = 29.3             # knob tip, 1.3 past the edge
SW_KNOB_W = 1.3
SW_TRAVEL = 1.5
SW_KNOB_Z = (PCB_TOP_Z + 0.3, PCB_TOP_Z + 1.1)
SW_LOC = [(26.7, -2.5), (26.7, -5.5)]                       # locating bosses (relief in the floor)
BOOT_XY = (6.0, -16.3)      # SW2 plunger
BOOT_H = 2.0
BOOT_BODY = (3.9, 3.0, 1.5)
STATUS_LED_XY = (-6.0, -16.3)                               # D3
CHARGE_LED_XY = (-9.7, -14.5)                               # D1
LED0603_H = 0.6
J2_BODY = (6.7, -13.0, 11.0, -9.0, 2.97)                    # battery connector JST SH 2p: x0, y0, x1, y1, h
# J3 display connector, JST SH 8p side entry (SM08B-SRSS-TB): position NOT fixed yet.
# Wanted: here, pin row along Y, mouth facing east (+X), so the cable loops up to the module header.
J3_CXY = (18.5, 3.5)
J3_SIZE = (4.3, 10.0, 2.9)                                  # x (depth), y (pin row), height
J3_PLUG_OUT = 3.5                                           # plug + wire bend east of the mouth

# ================================================================ battery (1S LiPo, max size)
BAT = (30.0, 25.0, 5.5)     # x, y, z
BAT_CXY = (-1.5, -0.5)      # clear of the antenna (north edge y = 12.0) and of the light tubes
BAT_GAP = 3.5               # battery bottom above the PCB top (J2 / J3 are <= 3.0)
BAT_Z0 = PCB_TOP_Z + BAT_GAP
BAT_Z1 = BAT_Z0 + BAT[2]

# ================================================================ display module (WS)
# Module frame: origin = module PCB centre, +u toward the PH2.0 header end, v across, front up.
EPD_PCB = (48.0, 33.0, 1.6)                                 # WS outline drawing
EPD_PCB_R = 1.5
EPD_NOTCH = (1.5, 16.5)     # notch in the FPC-end edge: depth (u), length (v), taken centred
EPD_HOLES = (21.5, 14.0)    # holes at u = +-21.5, v = +-14.0 (2.5 from each edge)
EPD_HOLE_D = 3.0            # ASSUME (M3 hardware in WS photos; not dimensioned)
EPD_GLASS = (37.32, 31.80, 1.00)                            # WS panel drawing
EPD_GLASS_U0 = 0.0          # glass centre on the PCB: centred, measured on the WS photo (+-0.3)
EPD_GLASS_GAP = 0.25        # ASSUME tape between PCB and glass
EPD_AA = (27.0, 27.0)       # active area
EPD_AA_FPC_MARGIN = 7.92    # glass edge to active area on the FPC side (37.32 - 2.40 - 27.00); 2.40 on the others
EPD_AA_U = EPD_GLASS_U0 - EPD_GLASS[0] / 2 + EPD_AA_FPC_MARGIN + EPD_AA[0] / 2   # +2.76: AA centre on the PCB
EPD_HDR = (7.8, 19.9, 6.0)  # S8B-PH-SM4-TB on the back: depth u (photo), width v (JST), height (JST 5.5/6.0, worst)
EPD_HDR_OVERHANG = 0.4      # header mouth beyond the PCB edge (photo)
EPD_BACK_H = 2.0            # ASSUME tallest other part on the back (FPC connector, inductor)
EPD_PLUG_OUT = 4.0          # PHR-8 housing + wire bend beyond the header mouth

EPD_CX = -EPD_AA_U          # module PCB centre in pod x: puts the ACTIVE AREA on the pod axis
EPD_CY = 0.0
EPD_Z0 = BAT_Z1 + 0.3 + EPD_BACK_H                          # module PCB back face
EPD_Z1 = EPD_Z0 + EPD_PCB[2]                                # module PCB front face
EPD_GLASS_Z1 = EPD_Z1 + EPD_GLASS_GAP + EPD_GLASS[2]        # glass front

# ================================================================ pod shape
WALL = 1.6                  # lid shell and ceiling
FLOOR_T = 1.8               # base floor under the PCB
ZB = -FLOOR_T               # resting surface
R_CAV = BOARD_R + 0.4       # base cavity
R_BASE = 30.5               # base outer radius (the black plinth)
R_BOT = 4.0                 # base bottom edge radius
Z_SEAM = 7.8                # lid / base seam: above the USB opening
REVEAL = 0.4                # lid stands this far proud of the base at the seam (the design line)
R_MAX = 33.75               # lid equator radius: set by the display module's FPC-end corners
R_TOP = 5.2                 # lid shoulder radius
CROWN = 1.2                 # dome of the top face, centre above shoulder (0 = flat top for FDM face-down)
Z_CEIL = EPD_GLASS_Z1 + 0.1                                 # lid inner ceiling (glass 0.1 below)
ZT = Z_CEIL + WALL          # top face at the shoulder
Z_EQ = ZT - R_TOP           # lid equator
POD_COLOR_LID = (0.96, 0.80, 0.66)                          # warm apricot
POD_COLOR_BASE = (0.07, 0.07, 0.08)

# lid under-roll: arc from the seam (R_BASE + REVEAL, Z_SEAM) to the equator, vertical there
_a, _h = R_MAX - (R_BASE + REVEAL), Z_EQ - Z_SEAM
R_ROLL = (_a * _a + _h * _h) / (2 * _a)
# crown sphere tangent to the shoulder arc
_c2r = R_MAX - R_TOP
R_CROWN = (_c2r ** 2 + (R_TOP + CROWN) ** 2 - R_TOP ** 2) / (2 * CROWN) if CROWN > 1e-6 else 0.0
Z_APEX = ZT + CROWN


def top_z(x, y):
    """Lid top surface height at (x, y) on the crown."""
    if not R_CROWN:
        return ZT
    return Z_APEX - R_CROWN + math.sqrt(R_CROWN ** 2 - x * x - y * y)


# ================================================================ lid details
WIN_MARGIN = 0.8            # window opening larger than the active area, per side
WIN_R = 2.5                 # window corner radius, clears the square active-area corners
BEZEL_W = 3.0               # soft bezel: width of the slope around the window
BEZEL_Z = 0.4               # bezel slope depth below the top face
POST_D = 5.6                # display module screw posts
POST_PILOT_D = 2.1          # M2.5 thread-forming
POST_PILOT_DEPTH = 2.45
SPIGOT_R = (R_CAV - 1.15, R_CAV - 0.15)                     # lid spigot ring inside the base rim
SPIGOT_Z0 = 5.2
LUG_R = R_CAV + 0.65        # bayonet lugs
LUG_Z = (5.2, 6.6)
LUG_A = [83.0, 208.0, 300.0]                                # lug start angles, deg from +X (uneven = keyed)
LUG_W = 14.0                # lug width, deg
TWIST = 12.0                # put the lid on turned +TWIST (anticlockwise from above), turn clockwise to lock
GLOW_XY = (-6.0, -21.0)     # glow dot for D1 + D3 on the lid "chin"
BOOT_HOLE_XY = (6.0, -21.0)                                 # BOOT pin hole, mirror of the glow dot
DOT_R = 3.0                 # dimple sphere radius
DOT_DEPTH = 0.5
GLOW_SKIN = 0.6             # lid skin left over the light tubes (glows through a light lid colour)
TUBE_BORE = 1.8
TUBE_OD = 3.4
BOOT_BORE = 1.3
EARS = True                 # the friendly detail: two soft pointed cat ears growing out of the lid's rounded edge
EAR_AZ = 37.0               # ear root: deg either side of north
EAR_DIR = 17.0              # ear points this many deg off north (smaller = more upright)
EAR_R0 = 25.0               # ear root radius (inside the lid edge)
EAR_LEN = 14.5              # root to tip
EAR_SECTIONS = [(0.0, 24.0, 8.6, 4.0), (0.55, 14.0, 7.2, 3.4), (1.0, 5.5, 4.4, 2.1)]   # along the ear: width, thickness, corner r

# ================================================================ base details
ISL_H = 2.0                 # sensor island proud of the resting surface
ZI = ZB - ISL_H             # island face
ISL = (0.0, -0.4, 23.8, 14.4)                               # island cx, cy, x size, y size
ISL_R = 5.5                 # island plan corner radius
ISL_EDGE_R = 1.6            # island edge round
RIM_H = 0.3                 # raised rim around each window
RIM_W = 0.9
GROOVE_X = 3.6              # fur / stray-light grooves between LED and PD windows
GROOVE_W = 1.2
GROOVE_D = 0.7
LED_BAY = (-2.95, -5.2, 2.95, 3.4)                          # pocket for the LED column (courtyard + 0.2)
LED_BAY_D = LED_H_MAX + 0.3
PD_BAY = (4.8, 9.8)         # pocket per photodiode, x, y
PD_BAY_D = PD_H_MAX + 0.2
LED_WIN = (0.0, -0.9, 4.0, 7.8, 1.2)                        # LED light pipe: cx, cy, x, y, corner r
PD_WIN = (3.8, 3.8, 0.8)    # PD light pipe: x, y, corner r (chip 3 x 3)
WIN_LEDGE = 0.4             # key ledge at the pocket floor (width and depth)
GASKET_SEAT = (0.0, -0.15, 21.8, 13.1, 0.3)                 # recess for the foam gasket: cx, cy, x, y, depth
GASKET_T = 0.5              # black closed-cell foam, compressed to the seat depth
USB_RECESS = (13.4, 7.4, 2.5)                               # plug overmold recess y, z, corner r
USB_FLARE = 1.0             # the recess opens by this much per side toward the outside (soft lip)
USB_RECESS_R = 29.2         # recess floor radius: 0.75 from the receptacle mouth, 0.8 skin to the cavity
USB_HOLE = (9.3, 3.6, 1.4)  # receptacle opening y, z, corner r
SW_SLOT = (3.8, 1.6)        # slot for the switch knob: y, z
SW_SCOOP = (7.0, 0.8)       # thumb scoop: sphere radius, depth into the wall
SW_RELIEF = (28.6, 0.25)    # pocket in the cavity wall for the switch body corners: outer x, margin in y
SCREW_CLEAR_D = 2.3
SCREW_CSK_D = 4.1
SCREW_L = 6.0
NUT = (4.0, 1.6)            # M2 nut across flats, height
