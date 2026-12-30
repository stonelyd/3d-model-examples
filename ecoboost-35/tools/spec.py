"""Every number the engine is built from, with where it came from. mm, degrees.

S(name, value, status, source): status VERIFIED (published, cited), DERIVED (worked out from verified
numbers) or ASSUMED (nothing published was found; a plausible value chosen here).
"""
SPEC = {}
def S(name, value, status, source=""):
    SPEC[name] = (value, status, source); return value

W = "https://en.wikipedia.org/wiki/Ford_EcoBoost_engine"
MR = "https://www.motorreviewer.com/engine.php?engine_id=144"
MAN = "Manley 3.5 EcoBoost rod, stock length 6.011 in, 23 mm pin: https://www.manleyperformance.com/?p=233907"
DIA = "Diamond 35000-6 Gen 1 piston, CD 1.240 in, pin .905 x 2.500: https://diamondracing.net/is-35000-6"
FER = "Ferrea stock-size valves: https://fiperformance.com/products/ferrea-ford-ecoboost-3-5l-37mm-5-48mm-97-65mm-3-8mm-19-deg-comp-plus-int-valve-single-d-s-only"
FEX = "https://fiperformance.com/products/ferrea-ford-ecoboost-3-5l-31mm-5-47mm-95-40mm-22-deg-taper-comp-plus-exh-valve-single-d-s-only"
TQ = "2012 F-150 3.5 torque table: https://fordmasterx.com/ford-3-5-ecoboost-torque-specs/"
A = "nothing published found"

# ---- layout
bank_half   = S("bank_half", 30.0, "VERIFIED", "60 deg V6: " + W)
bore        = S("bore", 92.5, "VERIFIED", W)
stroke      = S("stroke", 86.7, "VERIFIED", W + " (86.6 in some sources)")
firing      = S("firing_order", (1, 4, 2, 5, 3, 6), "VERIFIED", MR)
cr          = S("compression_ratio", 10.0, "VERIFIED", MR)
rod_len     = S("rod_length", 152.68, "VERIFIED", MAN)
comp_h      = S("compression_height", 31.5, "VERIFIED", DIA)
pin_d       = S("pin_diameter", 23.0, "VERIFIED", MAN)
pin_len     = S("pin_length", 63.5, "VERIFIED", DIA)
deck        = S("deck_height", stroke/2 + rod_len + comp_h, "DERIVED", "crown flush with the deck at TDC")
spacing     = S("bore_spacing", 106.0, "ASSUMED", A)
bank_offset = S("bank_offset", 31.0, "ASSUMED", "rod width plus flying web; right bank forward, " + A)
numbering   = S("numbering", "1-2-3 right bank front to rear, 4-5-6 left", "ASSUMED", "usual for longitudinal Ford V6; no diagram found")
# ---- bottom end
main_d      = S("main_journal_d", 67.5, "ASSUMED", A)
rodj_d      = S("rod_journal_d", 56.0, "ASSUMED", A)
main_shell  = S("main_shell_t", 2.5, "ASSUMED", A)
rod_shell   = S("rod_shell_t", 1.8, "ASSUMED", A)
oil_gap     = S("bearing_radial_clearance", 0.03, "ASSUMED", "typical 0.025-0.05")
main_w      = S("main_journal_w", 24.0, "ASSUMED", A)
rod_w       = S("rod_big_end_w", 21.6, "ASSUMED", A)
pin_w       = S("crankpin_w", 22.0, "ASSUMED", A)
fly_web     = S("flying_web_w", 9.0, "ASSUMED", A)
cw_r        = S("counterweight_r", 79.0, "ASSUMED", A)
main_bolts  = S("main_cap_bolting", "4 vertical + 2 side per cap", "VERIFIED", "six-bolt mains: https://performanceparts.ford.com/download/pdfs/EngineHistory.pdf; 8 side bolts: " + TQ)
liner_t     = S("liner_t", 2.5, "ASSUMED", "cast-in iron liner is verified, thickness is not")
piston_gap  = S("piston_radial_clearance", 0.03, "ASSUMED", "skirt")
# ---- head and valves
valve_i_d   = S("intake_valve_d", 37.0, "VERIFIED", FER)
valve_e_d   = S("exhaust_valve_d", 31.0, "VERIFIED", FEX)
valve_i_l   = S("intake_valve_l", 97.65, "VERIFIED", FER)
valve_e_l   = S("exhaust_valve_l", 95.40, "VERIFIED", FEX)
stem_d      = S("valve_stem_d", 5.48, "VERIFIED", FER)
valve_ang   = S("valve_angle", 15.0, "ASSUMED", "each side of the bore axis; " + A)
gasket_t    = S("head_gasket_t", 0.7, "ASSUMED", "MLS, compressed; " + A)
lift_i      = S("intake_lift", 9.2, "ASSUMED", A)
lift_e      = S("exhaust_lift", 8.8, "ASSUMED", A)
dur         = S("cam_duration_crank", 260.0, "ASSUMED", "zero lift to zero lift, ramps included; " + A)
cl_i        = S("intake_centreline", 470.0, "ASSUMED", "crank deg after firing TDC (110 ATDC overlap)")
cl_e        = S("exhaust_centreline", 248.0, "ASSUMED", "crank deg after firing TDC (112 BTDC overlap)")
cam_a       = S("cam_poly_a", 0.6, "DERIVED", "lift = L(1-w^2)^2(1+a w^2): smallest nose radius 5.4 mm, no undercut on a flat follower")
lash        = S("valve_lash", 0.20, "ASSUMED", A)
film        = S("contact_gap", 0.01, "ASSUMED", "gap kept at cam contact so touching faces don't read as interference")
base_r      = S("cam_base_r", 18.0, "ASSUMED", A)
cam_j_r     = S("cam_journal_r", 13.0, "ASSUMED", A)
bucket_d    = S("bucket_d", 32.0, "ASSUMED", A)
bucket_t    = S("bucket_crown_t", 3.0, "ASSUMED", A)
q_i         = S("intake_seat_q", 17.5, "ASSUMED", "valve face centre from the bore axis, toward the valley")
vx_i        = S("intake_valve_x", 20.4, "ASSUMED", "half the pitch of a cylinder's intake valves")
vx_e        = S("exhaust_valve_x", 18.0, "ASSUMED", "half the pitch of a cylinder's exhaust valves")
head_bolts  = S("head_bolts", "8 per bank M12 + M6 auxiliary", "VERIFIED", TQ + " (count; size ASSUMED)")
# ---- timing drive
p_prim      = S("primary_pitch", 8.0, "ASSUMED", A)
z_crank     = S("crank_teeth", 20, "ASSUMED", A)
z_cam       = S("cam_teeth", 40, "DERIVED", "2:1")
p_sec       = S("secondary_pitch", 6.35, "ASSUMED", A)
z_sec       = S("secondary_teeth", 40, "ASSUMED", "9 deg a tooth, as the primary cam sprocket")
cam_c       = S("cam_spacing", 101.6, "DERIVED", "32 pitches of secondary chain strand")
timing      = S("timing_layout", "one primary chain to both intake phasers, a secondary per bank", "VERIFIED", "single primary, Gen 1: " + MR + "; secondaries: kits and Ford tensioner procedure")
# ---- boost
turbo       = S("turbo", "2 x BorgWarner K03", "VERIFIED", W)
comp_wheel  = S("compressor_wheel", (38.0, 51.0), "ASSUMED", "inducer, exducer; " + A)
turb_wheel  = S("turbine_wheel", (42.0, 45.0), "ASSUMED", "exducer, inducer; " + A)
exhaust     = S("exhaust", "tubular headers", "DECISION", "own choice; production uses cast manifolds")

if __name__ == "__main__":
    for i, (k, (v, st, src)) in enumerate(SPEC.items(), 1): print(f"| {i} | {k} | {v} | {st} | {src} |")
