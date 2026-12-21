"""Architecture diagrams 1-5 for the PDR. Run: python diagrams_arch.py"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dlib import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figures", "diagrams")
os.makedirs(OUT, exist_ok=True)
P = lambda n: os.path.join(OUT, n)


# ---------------------------------------------------------------- 1 system architecture
def system_architecture():
    fig, ax = canvas()
    container(ax, 4, 38, 152, 46, "AIRCRAFT (unbuilt)")
    container(ax, 4, 6, 152, 25, "GROUND SEGMENT", ls=":")
    box(ax, 7, 10, 42, 17, "Charger", "SkyRC e3S (candidate)\n3S balance charge, 1.6 A", tag="PROPOSED", tagc=AMBER)
    box(ax, 57, 10, 46, 17, "Config + analysis PC", "Betaflight Configurator (USB)\nMATLAB / Simulink model", tag="SELECTED", tagc=GREEN)
    box(ax, 111, 10, 42, 17, "Transmitter", "RadioMaster Pocket ELRS\nEdgeTX, 2.4 GHz", tag="SELECTED", tagc=GREEN)
    box(ax, 8, 43, 40, 22, "Energy", "3S 650 mAh LiPo, XT30\nfilter capacitor across\nbattery pads", tag="SELECTED", tagc=GREEN)
    box(ax, 56, 43, 46, 22, "Avionics (AIO board)", "STM32F405 FC + IMU (SPI)\n4-in-1 ESC, 20 A cont.\nELRS 2.4 GHz receiver", tag="SELECTED", tagc=GREEN)
    box(ax, 110, 43, 42, 22, "Propulsion", "4 x iFlight XING2 1404\n4 x Gemfan 3016 tri-blade\nCW / CCW pairs", tag="UNVERIFIED", tagc=AMBER)
    box(ax, 8, 70, 144, 11, "Structure: Concept B printed PLA airframe",
        "2 plates, 4 replaceable arms, motor cassettes, service hatch, battery tray, skids", ec=GREY, fc=PANEL2, tag="CONCEPT", tagc=AMBER, fs=14)
    arrow(ax, [(48, 54), (56, 54)], AMBER, 2.8, label="11.1 V", loff=(0, -2.4))
    arrow(ax, [(102, 54), (110, 54)], AMBER, 2.8, label="3-phase", loff=(0, -2.4))
    arrow(ax, [(28, 27), (28, 43)], AMBER, 2.0, ls="--", label="balance lead\n(pack removed)", lpos=0.62, loff=(42, 4))
    arrow(ax, [(80, 27), (80, 43)], CYAN, 2.0, label="USB", loff=(4, 0))
    arrow(ax, [(132, 27), (132, 33), (92, 33), (92, 43)], CYAN, 2.0, ls="--", label="2.4 GHz ELRS link", lpos=0.4, loff=(0, -2.0))
    for x in (28, 79, 131):
        arrow(ax, [(x, 65), (x, 70)], GREY, 1.6, ls=(0, (3, 2)), head=False)
    legend(ax, [(AMBER, "-", "power"), (CYAN, "-", "signal / data"), (GREY, "--", "mechanical load path")], y=86.5)
    footer(ax, "SELECTED = baseline per BOM.md   |   PROPOSED = candidate pending verification   |   UNVERIFIED = performance data missing", 89.8)
    save(fig, P("01_system_architecture.png"))


# ---------------------------------------------------------------- 2 functional block diagram
def functional_block():
    fig, ax = canvas()
    ax.text(4, 6, "COMMAND PATH", color=CYAN, fontsize=12, fontweight="bold")
    box(ax, 4, 10, 22, 14, "Pilot", "sticks, switches")
    box(ax, 31, 10, 25, 14, "Transmitter", "ELRS 2.4 GHz")
    box(ax, 61, 10, 25, 14, "Receiver", "on AIO, CRSF")
    container(ax, 91, 8, 65, 21, "FLIGHT CONTROLLER (F405)", ec=CYAN, ls="-", lc=CYAN)
    box(ax, 93, 12, 19, 14, "Setpoint", "stick shaping\nmode, arm", fs=12.5, sfs=10.5)
    box(ax, 115, 12, 21, 14, "Control law", "angle P +\nrate PID", fs=12.5, sfs=10.5)
    box(ax, 139, 12, 15, 14, "Mixer", "4 motor\ncmds", fs=12.5, sfs=10.5)
    for a, b in [(26, 31), (56, 61), (86, 93), (112, 115), (136, 139)]:
        arrow(ax, [(a, 18), (b, 18)], CYAN, 2)
    ax.text(4, 41, "ACTUATION AND AIRCRAFT DYNAMICS", color=AMBER, fontsize=12, fontweight="bold")
    box(ax, 4, 46, 24, 15, "IMU", "gyro + accel")
    box(ax, 34, 46, 32, 15, "Airframe", "6-DOF rigid body\nmass, inertia, CG")
    box(ax, 72, 46, 24, 15, "Propellers", "thrust, torque")
    box(ax, 102, 46, 24, 15, "Motors", "4 x brushless")
    box(ax, 132, 46, 24, 15, "4-in-1 ESC", "DShot in")
    arrow(ax, [(147, 29), (147, 46)], CYAN, 2, label="digital motor\ncommands", loff=(-1.5, 0), ha="right")
    for a, b in [(132, 126), (102, 96), (72, 66)]:
        arrow(ax, [(a, 54), (b, 54)], AMBER, 2.6)
    arrow(ax, [(34, 54), (28, 54)], CYAN, 2, label="motion", loff=(0, -2.4))
    arrow(ax, [(16, 61), (16, 72), (129, 72), (129, 26)], GREEN, 2.4, label="attitude / rate feedback (estimator runs in firmware)", lpos=0.38, loff=(0, 2.0))
    box(ax, 104, 77, 28, 9, "Battery 3S", None, ec=AMBER, fs=14)
    arrow(ax, [(132, 81.5), (144, 81.5), (144, 61)], AMBER, 2.6, label="power", lpos=0.55, loff=(2.5, 0))
    legend(ax, [(CYAN, "-", "command / data"), (AMBER, "-", "power / thrust"), (GREEN, "-", "feedback")], y=86.5)
    footer(ax, "Logical diagram. Board-internal routing is not shown as discrete wires.", 89.8)
    save(fig, P("02_functional_block.png"))


# ---------------------------------------------------------------- 3 flight-control architecture
def flight_control():
    fig, ax = canvas()
    box(ax, 3, 10, 23, 22, "PilotCmd bus", "sticks[4]\narm, kill\nflight_mode\nthr_mode", fs=13.5, sfs=11)
    box(ax, 3, 52, 23, 24, "SensorBus", "gyro[3]\naccel[3]\nbaro alt\nq (sim-only)", fs=13.5, sfs=11)
    box(ax, 33, 10, 26, 15, "Command\nProcessing", None, ec=GREEN, fs=13.5)
    box(ax, 33, 29, 26, 11, "Flight Mode Mgmt", None, ec=AMBER, fs=12.5)
    box(ax, 33, 54, 26, 18, "State Estimation", "attitude, rates\n(ideal state in sim)", ec=AMBER, fs=13, sfs=10.5)
    box(ax, 67, 10, 26, 15, "Attitude\nController", None, ec=GREEN, fs=13.5)
    box(ax, 67, 29, 26, 11, "Altitude Controller", None, ec=AMBER, fs=12)
    box(ax, 101, 10, 26, 15, "Angular Rate\nController", None, ec=GREEN, fs=13.5)
    box(ax, 101, 29, 26, 11, "Collective select", None, ec=GREEN, fs=12.5)
    box(ax, 133, 10, 24, 15, "Motor Mixer", "X-quad, clamp", ec=GREEN, fs=13, sfs=10.5)
    box(ax, 133, 29, 24, 11, "Safety / Failsafe", None, ec=AMBER, fs=12)
    box(ax, 133, 54, 24, 18, "MotorCmd bus", "u[4] in [0,1]\narmed", fs=13, sfs=11)
    arrow(ax, [(26, 17.5), (33, 17.5)], CYAN, 2)
    arrow(ax, [(59, 17.5), (67, 17.5)], CYAN, 2, label="att cmd", loff=(0, -2.3), fs=10)
    arrow(ax, [(93, 17.5), (101, 17.5)], CYAN, 2, label="rate ref", loff=(0, -2.3), fs=10)
    arrow(ax, [(127, 17.5), (133, 17.5)], CYAN, 2, label="effort", loff=(0, -2.3), fs=10)
    arrow(ax, [(145, 25), (145, 29)], CYAN, 1.8)
    arrow(ax, [(145, 40), (145, 54)], CYAN, 2, label="u", loff=(3, 0))
    arrow(ax, [(127, 34.5), (130, 34.5), (130, 22), (133, 22)], CYAN, 1.8)
    arrow(ax, [(93, 34.5), (101, 34.5)], CYAN, 1.8, ls="--")
    arrow(ax, [(26, 24), (29, 24), (29, 34.5), (33, 34.5)], CYAN, 1.6, ls="--")
    arrow(ax, [(26, 64), (33, 64)], GREEN, 2)
    arrow(ax, [(59, 58), (63, 58), (63, 22), (67, 22)], GREEN, 2, label="euler", lpos=0.12, loff=(5, 0), fs=10)
    arrow(ax, [(59, 68), (97, 68), (97, 22), (101, 22)], GREEN, 2, label="omega (body rates)", lpos=0.4, loff=(0, 2.2), fs=10)
    arrow(ax, [(150, 10), (150, 5.5), (114, 5.5), (114, 10)], MUTED, 1.4, ls=":", label="sat flag via z^-1 (anti-windup)", lpos=0.5, loff=(0, -1.8), lc=MUTED, fs=10)
    box(ax, 3, 79, 154, 9.5, "", None, fc=PANEL2, ec=LINE)
    chip(ax, 6, 80.4, "GREEN", GREEN)
    ax.text(16, 80.2, "implemented in MATLAB (controller_step) and tested in simulation. The Simulink inner-loop logic is NOT yet built (Phase 2).", color=MUTED, fontsize=11, va="top")
    chip(ax, 6, 84.6, "AMBER", AMBER)
    ax.text(16, 84.4, "stub or later stage in Simulink. MATLAB reference includes altitude and position modes; no estimator or failsafe logic yet.", color=MUTED, fontsize=11, va="top")
    save(fig, P("03_flight_control_architecture.png"))


# ---------------------------------------------------------------- 4 power distribution
def power():
    fig, ax = canvas()
    box(ax, 2, 14, 25, 36, "Battery", "RDQ 3S\n650 mAh LiPo\n9.0-12.6 V\nXT30 + balance\n62 g\n80C = seller label", tag="", fs=14, sfs=11.5)
    box(ax, 31, 21, 18, 22, "XT30 cord\n+ cap", "supplied\nwith AIO", fs=12.5, sfs=10.5)
    container(ax, 54, 10, 68, 68, "AIO BOARD  (BETAFPV F4 2-3S 20A)", ec=AMBER, ls="-", lc=AMBER)
    box(ax, 57, 15, 29, 28, "Power pads\n+ / -", "battery input\n'2-3S'; no numeric\nmax volts published", ec=AMBER, fs=13, sfs=10.5)
    box(ax, 91, 15, 28, 28, "4-in-1 ESC", "20 A cont.\n25 A peak\n(basis per channel\nnot stated)", ec=AMBER, fs=13, sfs=10.5)
    box(ax, 57, 50, 29, 24, "BEC", "5 V 3 A\n9 V 2 A\n(rated @ 8 V in)", ec=AMBER, fs=13, sfs=10.5)
    box(ax, 91, 50, 28, 24, "Logic loads", "F405, IMU, baro\nELRS RX, flash\nbuzzer, LED", ec=CYAN, fs=13, sfs=10.5)
    box(ax, 130, 15, 28, 28, "4 x motors", "off-board\n3-phase drive\n120 mm leads", ec=AMBER, fs=13, sfs=10.5)
    arrow(ax, [(27, 32), (31, 32)], AMBER, 3)
    arrow(ax, [(49, 32), (57, 32)], AMBER, 3, label="11.1 V", lpos=0.5, loff=(0, -2.4), fs=10)
    arrow(ax, [(86, 29), (91, 29)], AMBER, 3)
    arrow(ax, [(71.5, 43), (71.5, 50)], AMBER, 2.4)
    arrow(ax, [(86, 62), (91, 62)], CYAN, 2.4, label="5 V", loff=(0, -2.4))
    arrow(ax, [(119, 29), (130, 29)], AMBER, 3)
    box(ax, 2, 58, 40, 15, "Charger (bench)", "SkyRC e3S, 3S: 1.6 A, 20 W", ec=LINE, fs=12.5, sfs=10.5)
    arrow(ax, [(14, 58), (14, 50)], AMBER, 2, ls="--", label="pack removed from aircraft", lpos=0.5, loff=(2, 0), ha="left", fs=10)
    ax.text(4, 80, "Screening (derived, NOT measured): hover about 1.6-4.6 A total at 11.1 V (18-51 W).", color=MUTED, fontsize=11.5)
    ax.text(4, 84, "Peak current for the exact motor + prop + 3S is unverified. ESC rating and battery 'C' rating are manufacturer / seller claims.", color=MUTED, fontsize=11.5)
    legend(ax, [(AMBER, "-", "power"), (CYAN, "-", "regulated logic supply")], x=110, y=84)
    save(fig, P("04_power_distribution.png"))


# ---------------------------------------------------------------- 5 sensors + communication
def sensors_comms():
    fig, ax = canvas()
    container(ax, 44, 8, 88, 78, "AIO BOARD: signals (internal board routing)", ec=CYAN, ls="-", lc=CYAN)
    box(ax, 48, 12, 33, 13, "IMU", "ICM42605, 6-axis, SPI", fs=13.5, sfs=10.5, tag="MFR CLAIM", tagc=AMBER)
    box(ax, 48, 28, 33, 12, "Barometer", "BMP280 / DSP310", fs=13.5, sfs=10.5, tag="MFR CLAIM", tagc=AMBER)
    box(ax, 48, 43, 33, 13, "V / I sensor", "battery V and current", fs=13.5, sfs=10.5, tag="MFR CLAIM", tagc=AMBER)
    box(ax, 48, 59, 33, 13, "ELRS receiver", "V3.3.0 as shipped", fs=13.5, sfs=10.5, tag="MFR CLAIM", tagc=AMBER)
    box(ax, 91, 12, 37, 54, "STM32F405 FC", "Betaflight baseline\nfirmware (SW-002)\n\nUART3 <- RX (CRSF)\nSPI <- IMU\n16 MB blackbox\nDShot300/600 -> ESC\nUSB SH1.0 -> PC", fs=14, sfs=11)
    box(ax, 91, 70, 37, 14, "4-in-1 ESC", "Bluejay, 48 kHz PWM\nM1-M4 labels TBC", fs=13, sfs=10.5)
    arrow(ax, [(81, 18.5), (91, 18.5)], CYAN, 2, label="SPI", loff=(0, -2.3), fs=10)
    arrow(ax, [(81, 34), (91, 34)], CYAN, 2, ls="--")
    arrow(ax, [(81, 49.5), (91, 49.5)], CYAN, 2, ls="--")
    arrow(ax, [(81, 65.5), (91, 65.5)], CYAN, 2, label="CRSF", loff=(0, -2.3), fs=10)
    arrow(ax, [(109.5, 66), (109.5, 70)], CYAN, 2, label="DShot", loff=(6, 0), fs=10)
    box(ax, 2, 56, 36, 18, "Transmitter", "RadioMaster Pocket\nELRS, EdgeTX", fs=13.5, sfs=10.5, tag="SELECTED", tagc=GREEN)
    arrow(ax, [(38, 65.5), (48, 65.5)], CYAN, 2.2, ls="--", label="2.4 GHz", loff=(0, -2.4), fs=10)
    box(ax, 136, 14, 22, 30, "Config PC", "USB-C to\nSH1.0 adapter\nBetaflight\nConfigurator", fs=13, sfs=10.5, tag="", tagc=GREEN)
    arrow(ax, [(136, 29), (128, 29)], CYAN, 2, label="USB", loff=(0, -2.4), fs=10)
    ax.text(2, 79, "Unresolved:", color=AMBER, fontsize=12, fontweight="bold")
    ax.text(2, 82.2, "motor-pad labels, mounting-hole\ndiameter, board outline, firmware\nversions on the delivered unit.", color=AMBER, fontsize=10.5, va="top", linespacing=1.35)
    legend(ax, [(CYAN, "-", "serial / data")], x=136, y=60)
    legend(ax, [(CYAN, "--", "analog / internal")], x=136, y=64)
    save(fig, P("05_sensors_comms.png"))


if __name__ == "__main__":
    system_architecture(); functional_block(); flight_control(); power(); sensors_comms()
    print("ok")
