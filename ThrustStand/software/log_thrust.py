#!/usr/bin/env python3
"""Serial logger for the PP Drone thrust stand. UNTESTED ON HARDWARE (only the --replay path was exercised).

Firmware line format (ASCII, 115200 baud, '\n' terminated), see ../firmware/thrust_stand.ino:
  D,<t_ms>,<state>,<step>,<cmd_us>,<raw>,<thrust_gf>,<bus_v>,<current_a>,<rpm>
     t_ms       milliseconds since MCU boot (uint32)
     state      IDLE | ARMED | HOLD | COOL | ABORT | DONE
     step       index of the throttle step (0 = none)
     cmd_us     commanded pulse width, microseconds (1000 = zero throttle, 2000 = full)
     raw        HX711 raw 24-bit signed counts
     thrust_gf  load-cell reading in gram-force after tare and scale (not yet verified against masses)
     bus_v      pack voltage at the INA260 bus pin, volts
     current_a  current through the INA260 shunt, amperes
     rpm        propeller rpm from the optical pickup, 0 if none fitted
  E,<t_ms>,<text>    event or abort reason (e.g. "ABORT overcurrent")
  # <text>           comment / banner
Host commands sent to the MCU (one per line): ARM, GO, TARE, X (abort), H (heartbeat, sent automatically every 0.5 s).

CSV columns written: host_utc, t_ms, state, step, cmd_us, raw, thrust_gf, bus_v, current_a, power_w, rpm
Usage:
  python3 log_thrust.py --port /dev/cu.usbserial-XXXX --out ../data/run_YYYYMMDD_hhmm.csv
  python3 log_thrust.py --replay some_lines.txt --out out.csv      # parse a saved serial transcript (no hardware)
"""
import argparse, csv, datetime as dt, sys, threading, time

FIELDS = ["host_utc", "t_ms", "state", "step", "cmd_us", "raw", "thrust_gf", "bus_v", "current_a", "power_w", "rpm"]

def parse_line(line):
    """Return ('D', row_dict) | ('E', text) | ('C', text) | None."""
    line = line.strip()
    if not line:
        return None
    if line.startswith("#"):
        return ("C", line[1:].strip())
    p = line.split(",")
    if p[0] == "E" and len(p) >= 3:
        return ("E", ",".join(p[2:]).strip() + " (t_ms=%s)" % p[1])
    if p[0] == "D" and len(p) == 10:
        try:
            row = dict(t_ms=int(p[1]), state=p[2], step=int(p[3]), cmd_us=int(p[4]), raw=int(p[5]),
                       thrust_gf=float(p[6]), bus_v=float(p[7]), current_a=float(p[8]), rpm=float(p[9]))
        except ValueError:
            return None
        row["power_w"] = row["bus_v"] * row["current_a"]
        return ("D", row)
    return None

def now():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="milliseconds")

def run(lines, writer, fh, echo=True):
    n = 0
    for line in lines:
        r = parse_line(line)
        if r is None:
            continue
        kind, val = r
        if kind == "D":
            val["host_utc"] = now()
            writer.writerow([val[k] for k in FIELDS]); fh.flush(); n += 1
            if echo and n % 10 == 0:
                print("%8d ms %-6s step %2d cmd %4d us  %7.1f gf  %5.2f V %5.2f A %6.0f rpm" % (
                    val["t_ms"], val["state"], val["step"], val["cmd_us"], val["thrust_gf"], val["bus_v"], val["current_a"], val["rpm"]))
        else:
            print(("EVENT: " if kind == "E" else "note: ") + val)
    return n

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port"); ap.add_argument("--baud", type=int, default=115200)
    ap.add_argument("--out", required=True); ap.add_argument("--replay")
    a = ap.parse_args()
    with open(a.out, "w", newline="") as fh:
        fh.write("# log_thrust.py %s ; columns below ; units: gf, V, A, W, rpm, us\n" % now())
        w = csv.writer(fh); w.writerow(FIELDS)
        if a.replay:
            n = run(open(a.replay), w, fh)
            print("replayed %d data rows" % n); return
        if not a.port:
            sys.exit("need --port or --replay")
        import serial  # pip install pyserial
        ser = serial.Serial(a.port, a.baud, timeout=0.2)
        stop = threading.Event()
        def heartbeat():
            while not stop.is_set():
                try: ser.write(b"H\n")
                except Exception: return
                time.sleep(0.5)
        threading.Thread(target=heartbeat, daemon=True).start()
        print("Connected. Type ARM, GO, TARE or X then Enter; Ctrl-C aborts (sends X) and closes the log.")
        def reader():
            def gen():
                while not stop.is_set():
                    l = ser.readline()
                    if l: yield l.decode(errors="replace")
            run(gen(), w, fh)
        threading.Thread(target=reader, daemon=True).start()
        try:
            for cmd in sys.stdin:
                ser.write((cmd.strip().upper() + "\n").encode())
        except KeyboardInterrupt:
            pass
        finally:
            try: ser.write(b"X\nX\nX\n")      # best effort stop; the firmware also stops on heartbeat loss
            except Exception: pass
            stop.set(); time.sleep(0.3); ser.close()

if __name__ == "__main__":
    main()
