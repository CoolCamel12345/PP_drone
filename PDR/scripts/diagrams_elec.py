"""Electrical block diagram (06) and connection-level schematic (07). Only published labels are used;
everything else is flagged unresolved. Run: python diagrams_elec.py"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dlib import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figures", "diagrams")
P = lambda n: os.path.join(OUT, n)


def electrical_block():
    fig, ax = canvas()
    # ---- power band
    container(ax, 3, 5, 154, 38, "POWER PATH", ec=AMBER, ls="-", lc=AMBER)
    box(ax, 6, 10, 24, 28, "3S LiPo", "9.0 - 12.6 V\n11.1 V nominal\nXT30 (power)\nbalance lead\n(type TBC)", ec=AMBER, fs=13.5, sfs=11)
    box(ax, 38, 14, 20, 20, "Filter cap", "across BAT\npads (supplied;\nvalue not pub.)", ec=AMBER, fs=13, sfs=10.5)
    box(ax, 66, 10, 24, 28, "AIO power pads", "BAT +  /  BAT -\nmax volts not\npublished\n('2-3S')", ec=AMBER, fs=13.5, sfs=10.5)
    box(ax, 98, 10, 26, 13, "4-in-1 ESC", "20 A cont. / 25 A pk", ec=AMBER, fs=13, sfs=10.5)
    box(ax, 98, 26, 26, 12, "BEC", "5 V 3 A, 9 V 2 A", ec=AMBER, fs=13, sfs=10.5)
    box(ax, 132, 10, 22, 13, "4 x motors", "3-phase", ec=AMBER, fs=13, sfs=10.5)
    box(ax, 132, 26, 22, 12, "Logic 5 V", "FC, IMU, RX", ec=CYAN, fs=13, sfs=10.5)
    arrow(ax, [(30, 24), (38, 24)], AMBER, 3)
    arrow(ax, [(58, 24), (66, 24)], AMBER, 3)
    arrow(ax, [(90, 16), (98, 16)], AMBER, 3)
    arrow(ax, [(90, 32), (98, 32)], AMBER, 3)
    arrow(ax, [(124, 16), (132, 16)], AMBER, 3, label="3-ph", loff=(0, -2.3), fs=9.5)
    arrow(ax, [(124, 32), (132, 32)], CYAN, 2.4, label="5 V", loff=(0, -2.3), fs=9.5)
    # ---- signal band
    container(ax, 3, 48, 154, 28, "SIGNAL PATH", ec=CYAN, ls="-", lc=CYAN)
    box(ax, 6, 53, 24, 18, "Transmitter", "ELRS 2.4 GHz\nEdgeTX", ec=CYAN, fs=13, sfs=10.5)
    box(ax, 38, 53, 22, 18, "ELRS RX", "on AIO\nUART3, CRSF", ec=CYAN, fs=13, sfs=10.5)
    box(ax, 68, 53, 24, 18, "STM32F405", "Betaflight\nbaseline", ec=CYAN, fs=13, sfs=10.5)
    box(ax, 100, 53, 24, 18, "ESC drive", "DShot300/600\nto M1-M4", ec=CYAN, fs=13, sfs=10.5)
    box(ax, 132, 53, 22, 18, "IMU", "ICM42605\nSPI", ec=CYAN, fs=13, sfs=10.5)
    arrow(ax, [(30, 62), (38, 62)], CYAN, 2.2, ls="--")
    arrow(ax, [(60, 62), (68, 62)], CYAN, 2.2)
    arrow(ax, [(92, 62), (100, 62)], CYAN, 2.2)
    arrow(ax, [(143, 71), (143, 74.5), (80, 74.5), (80, 71)], CYAN, 2.0, ls="-", label="SPI (gyro, accel)", lpos=0.5, loff=(0, -1.6), fs=10)
    ax.text(4, 80.5, "Protection (proposed, not yet designed): filter capacitor across battery pads; NO inline fuse specified yet (open item); battery voltage alarm in firmware;", color=MUTED, fontsize=11)
    ax.text(4, 84.5, "LiPo-safe bag for charge and storage; props removed for every bench step. ESC 20 A and battery C-rating are manufacturer / seller claims, not measurements.", color=MUTED, fontsize=11)
    legend(ax, [(AMBER, "-", "power wiring"), (CYAN, "-", "signal wiring"), (CYAN, "--", "wireless")], x=100, y=88)
    save(fig, P("06_electrical_block.png"))


def pad(ax, x, y, w, h, label, color=AMBER, fs=9.5, ha="left"):
    ax.add_patch(Rectangle((x, y), w, h, fc=PANEL2, ec=color, lw=1.6, zorder=5))
    ax.text(x + w / 2, y + h / 2, label, color=TXT, fontsize=fs, ha="center", va="center", zorder=6)


def connection_schematic():
    fig, ax = canvas()
    # LiPo
    box(ax, 2, 12, 20, 34, "3S LiPo", "RDQ 650 mAh\n80C (label)", fs=13, sfs=10.5)
    pad(ax, 18, 22, 6, 4, "+", AMBER); pad(ax, 18, 32, 6, 4, "-", AMBER)
    ax.text(3, 41, "balance lead:\ntype NOT stated\n(orientation: verify)", color=AMBER, fontsize=9.5, va="top")
    # XT30
    box(ax, 28, 18, 12, 24, "XT30", "keyed", fs=11.5, sfs=9.5, align="left")
    arrow(ax, [(24, 24), (28, 24)], AMBER, 2.8, head=False); arrow(ax, [(24, 34), (28, 34)], AMBER, 2.8, head=False)
    # wires to AIO + capacitor
    arrow(ax, [(40, 24), (60, 24)], AMBER, 2.8, head=False)
    arrow(ax, [(40, 34), (60, 34)], AMBER, 2.8, head=False)
    ax.plot([49, 49], [24, 28], color=AMBER, lw=2.2, zorder=4); ax.plot([49, 49], [34, 30.2], color=AMBER, lw=2.2, zorder=4)
    ax.plot([46.5, 51.5], [28, 28], color=AMBER, lw=2.4, zorder=4); ax.plot([46.5, 51.5], [30.2, 30.2], color=AMBER, lw=2.4, zorder=4)
    ax.text(41, 44, "C = filter cap,\npolarity per marking", color=AMBER, fontsize=9.5, va="top", ha="left", linespacing=1.3)
    ax.text(41, 21, "BAT+ 9.0-12.6 V", color=AMBER, fontsize=10, ha="left", va="center", zorder=7)
    ax.text(41, 37, "BAT- (GND)", color=AMBER, fontsize=10, ha="left", va="center", zorder=7)
    # AIO
    container(ax, 60, 10, 52, 66, "BETAFPV F4 2-3S 20A AIO  (pad groups, NOT to scale)", ec=AMBER, ls="-", lc=AMBER)
    pad(ax, 58, 22, 6, 4, "+", AMBER, 9); pad(ax, 58, 32, 6, 4, "-", AMBER, 9)
    ax.text(66, 24, "BAT +", color=TXT, fontsize=10, va="center"); ax.text(66, 34, "BAT -", color=TXT, fontsize=10, va="center")
    ax.text(66, 14.5, "ESC: 4-in-1, 20 A cont. / 25 A pk", color=MUTED, fontsize=10, va="center")
    ax.text(66, 18.5, "FC: STM32F405 + ICM42605 (SPI)", color=MUTED, fontsize=10, va="center")
    ax.text(66, 43, "Onboard ELRS RX (UART3), wire antenna:", color=MUTED, fontsize=10, va="center")
    ax.text(66, 46.6, "no external receiver wiring", color=MUTED, fontsize=10, va="center")
    ax.text(66, 53, "Other published pads, UNUSED in baseline:", color=MUTED, fontsize=10, va="center")
    ax.text(66, 57, "BUZZ+/-, LED, 9V, 5V, GND, SBUS, T1/R1,", color=MUTED, fontsize=10, va="center")
    ax.text(66, 60.6, "T6/R6, 6-pin DJI O3 connector", color=MUTED, fontsize=10, va="center")
    ax.text(66, 67, "Motor-pad labels and M1-M4 numbering:", color=AMBER, fontsize=10, va="center", fontweight="bold")
    ax.text(66, 70.6, "NOT published. Verify on the delivered board.", color=AMBER, fontsize=10, va="center", fontweight="bold")
    # motors
    ys = [14, 30, 46, 62]
    for i, y in enumerate(ys, 1):
        pad(ax, 110, y + 2, 5, 4, "", AMBER)
        ax.text(116.5, y + 4, f"pad grp {i}", color=MUTED, fontsize=9.5, va="center")
        for k, dy in enumerate((1.0, 4.0, 7.0)):
            ax.plot([123, 134], [y + dy, y + dy], color=AMBER, lw=1.6, zorder=3)
        box(ax, 134, y - 1, 22, 11, f"Motor {i}", "XING2 1404", fs=12, sfs=9.5)
    ax.text(117, 8.5, "3 phase wires each; phase order NOT assumed", color=AMBER, fontsize=9.5, ha="left", va="center")
    ax.text(100, 80, "Direction: set in ESC config, or swap any two wires. Props OFF.", color=MUTED, fontsize=10, ha="left", va="center")
    # USB
    pad(ax, 84, 74.5, 8, 3, "", CYAN)
    ax.text(94, 77, "USB SH1.0 4-pin (pin order not published)", color=CYAN, fontsize=10, va="center")
    arrow(ax, [(88, 77.5), (88, 82)], CYAN, 2.2, head=False)
    box(ax, 62, 82, 26, 6, "", None, ec=CYAN, fs=10)
    ax.text(75, 85, "Type-C to SH1.0 adapter", color=TXT, fontsize=10, ha="center", va="center", zorder=6)
    arrow(ax, [(88, 85), (100, 85)], CYAN, 2.2, head=False)
    box(ax, 100, 82, 20, 6, "", None, ec=CYAN)
    ax.text(110, 85, "PC (Configurator)", color=TXT, fontsize=10, ha="center", va="center", zorder=6)
    # charger note
    box(ax, 2, 56, 52, 24, "Charging (not aircraft wiring)", "SkyRC e3S via balance port, pack removed from\naircraft; 3S 1.6 A. Balance pin order: negative,\ncell 1, cell 2, positive per project notes; verify\nconnector keying. NOT inferred from wire colour.", fs=12, sfs=10, ec=LINE)
    legend(ax, [(AMBER, "-", "power / phase wiring"), (CYAN, "-", "signal")], x=2, y=87)
    footer(ax, "Connection-level map using published pad labels only. Not an ERC-checked netlist.", 89.8)
    save(fig, P("07_connection_schematic.png"))


if __name__ == "__main__":
    electrical_block(); connection_schematic(); print("ok")
