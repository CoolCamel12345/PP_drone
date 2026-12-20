"""Common placeholder bodies and parameter blocks (PRELIMINARY; hardware values are candidates from BOM.md)."""
from ppd_helpers import *

HW_PARAMS = [
    ("prop_d", 76.5, "mm", "CANDIDATE datasheet: Gemfan 3016 swept disc (BOM.md); verify"),
    ("prop_hub_t", 5.5, "mm", "CANDIDATE datasheet hub thickness"),
    ("prop_t", 1.0, "mm", "ASSUMPTION: thin envelope disc used for clearance checks"),
    ("prop_gap", 1.5, "mm", "ASSUMPTION: prop-plane offset above motor top (shaft/nut stack-up unverified)"),
    ("motor_d", 19.9, "mm", "CANDIDATE: XING2 1404 body diameter; verify"),
    ("motor_h", 18.4, "mm", "CANDIDATE: motor body height; verify"),
    ("motor_pattern", 9.0, "mm", "PLACEHOLDER: 9x9 4-hole pattern; verify"),
    ("m2_clear_d", 2.2, "mm", "ASSUMPTION: M2 clearance hole"),
    ("m3_clear_d", 3.4, "mm", "ASSUMPTION: M3 clearance hole"),
    ("fc_pattern", 26.0, "mm", "PLACEHOLDER: 26x26 hole pattern; verify"),
    ("fc_outline", 32.0, "mm", "PLACEHOLDER: FC board outline not published"),
    ("fc_stack_h", 8.0, "mm", "PLACEHOLDER: stack height not published"),
    ("battery_L", 64.0, "mm", "CANDIDATE seller data; verify delivered pack"),
    ("battery_W", 28.0, "mm", "CANDIDATE seller data"),
    ("battery_H", 20.0, "mm", "CANDIDATE seller data"),
    ("batt_clear", 3.0, "mm", "PLACEHOLDER clearance per side"),
    ("min_wall", 1.2, "mm", "ASSUMPTION: FDM minimum wall"),
]


def prop_disc(ctx):
    b = make_body(ctx, "PropDisc", "PROPDISC_template")
    simple_extrude(ctx, b, "disc", "cyl", "prop_d", None, "prop_t")
    return b


def motor_placeholder(ctx):
    b = make_body(ctx, "Motor", "PLACEHOLDER_Motor")
    simple_extrude(ctx, b, "mot", "cyl", "motor_d", None, "motor_h")
    return b


def battery_placeholder(ctx):
    b = make_body(ctx, "Battery", "PLACEHOLDER_Battery")
    simple_extrude(ctx, b, "bat", "rect", "battery_L", "battery_W", "battery_H")
    return b


def fc_placeholder(ctx):
    b = make_body(ctx, "FCStack", "PLACEHOLDER_FC_Stack")
    sk = mk_sketch(ctx, b, "Sk_fc")
    add_rect(ctx, sk, "fc", 0, 0, "fc_outline", "fc_outline")
    s = "fc_pattern/2"
    add_circles(ctx, sk, "fch", [(s, s), ("-" + s, s), ("-" + s, "-" + s), (s, "-" + s)], "m2_clear_d")
    pad(ctx, b, sk, "fc_stack_h", "Pad_fc")
    return b
