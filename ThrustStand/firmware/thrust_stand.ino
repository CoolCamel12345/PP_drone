// PP Drone thrust stand firmware -- ESP32 (Arduino core 3.x) + HX711 + INA260 + optional IR rpm pickup.
// *** UNTESTED ON HARDWARE. NOT COMPILED ON A TARGET. Written for review; read every line before use. ***
// Purpose: step a bench ESC through fixed throttle steps with hard safety limits and stream data lines to
// ../software/log_thrust.py. PROPS OFF FIRST (see README procedure). The MCU never arms by itself.
//
// Serial protocol (115200): see software/log_thrust.py header.
// Host -> MCU:  ARM (enable output, ESC at 1000 us)   GO (start the step schedule)   TARE   X (abort)   H (heartbeat)
//               M<us> (LOG-ONLY mode, THROTTLE_OUTPUT_ENABLED=false: annotate the throttle the operator set by hand in
//               Betaflight, e.g. M1300; starts a HOLD record for that step; M1000 ends it). The MCU cannot cut the ESC in this mode.
//
// Libraries: "HX711" by bogde (HX711.h), "Adafruit INA260 Library" (+ Adafruit BusIO). Install via Library Manager.
// Wiring (suggested, ESP32 DevKitC): HX711 DT->GPIO16, SCK->GPIO17 (+3.3 V, GND); INA260 SDA->21, SCL->22;
//   ESC signal <- GPIO25 (common ground with ESC); rpm pickup -> GPIO27 (one pulse per revolution);
//   INA260 is wired IN SERIES with the battery positive lead to the ESC (VIN+ battery side, VIN- ESC side).
// Throttle output is servo-style PWM (1000-2000 us). DShot is NOT implemented. A BLHeli_S/32 ESC may need
// PWM enabled or calibration; the BETAFPV AIO's ESC is controlled by its flight controller, not by this pin
// (for the AIO use the Betaflight Configurator motor tab and use this board only to log; see README).

#include <Arduino.h>
#include <Wire.h>
#include <HX711.h>
#include <Adafruit_INA260.h>

// ---------------- pins and constants (edit) ----------------
const int PIN_HX_DT = 16, PIN_HX_SCK = 17, PIN_ESC = 25, PIN_RPM = 27;
const float SCALE_COUNTS_PER_GF = 412.0f;        // PLACEHOLDER: replace with the value from calibrate_loadcell.py
const float PULSES_PER_REV = 1.0f;               // 1 reflective mark on the prop hub / bell
const bool  THROTTLE_OUTPUT_ENABLED = true;      // set false to run as a pure logger (Betaflight-driven tests)

// throttle schedule: fraction of (1000..2000 us) and dwell [ms]; a COOL pause at zero follows each step
const int   N_STEPS = 10;
const float STEP_FRAC[N_STEPS]  = {0.10, 0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80, 0.90, 1.00};
const uint32_t STEP_DWELL_MS[N_STEPS] = {5000, 5000, 5000, 5000, 5000, 5000, 5000, 5000, 4000, 3000};
const uint32_t COOL_MS_LOW = 5000, COOL_MS_HIGH = 15000;   // pause after steps >= 70 %
const float SLEW_US_PER_S = 800.0f;              // throttle ramp-rate limit

// hard limits (project values; revise after first low-throttle data) -- see README abort criteria
const float LIM_CURRENT_A   = 13.0f;   // motor peak claimed 13.8 A (manufacturer); INA260 15 A continuous max
const uint32_t LIM_CURRENT_MS = 150;   // must persist this long (filters switching spikes)
const float LIM_VOLTAGE_MIN = 9.0f;    // 3.0 V per cell under load
const float LIM_THRUST_GF   = 350.0f;  // well under the 1000 gf load-cell rating; trips on a runaway reading
const float LIM_RPM_MAX     = 40000.0f;// 0 disables (no pickup)
const uint32_t HEARTBEAT_TIMEOUT_MS = 1500;   // host must send H at least this often while ARMED
const uint32_t TOTAL_RUN_TIMEOUT_MS = 150000; // whole schedule must finish within this

// ---------------- state ----------------
enum State { IDLE, ARMED, HOLD, COOL, ABORT, DONE };
const char* STATE_NAME[] = {"IDLE", "ARMED", "HOLD", "COOL", "ABORT", "DONE"};
State state = IDLE;
HX711 hx; Adafruit_INA260 ina;
long tareRaw = 0; float cmdUs = 1000, targetUs = 1000;
int stepIdx = 0; uint32_t stateStart = 0, runStart = 0, lastHeartbeat = 0, overCurrentSince = 0, lastLog = 0, lastSlew = 0;
volatile uint32_t pulseCount = 0, lastPulseUs = 0; volatile uint32_t pulsePeriodUs = 0;
String rx; int annotUs = 1000;

void IRAM_ATTR onPulse() { uint32_t n = micros(); uint32_t dt = n - lastPulseUs; if (dt > 500) { pulsePeriodUs = dt; lastPulseUs = n; pulseCount++; } }

void writeEsc(float us) {
  us = constrain(us, 1000.0f, 2000.0f);
  if (!THROTTLE_OUTPUT_ENABLED) us = 1000;
  uint32_t duty = (uint32_t)(us / 4000.0f * 65535.0f);   // 250 Hz frame (4000 us), 16-bit
  ledcWrite(PIN_ESC, duty);
}
void event(const char* t) { Serial.printf("E,%lu,%s\n", (unsigned long)millis(), t); }
void setState(State s) { state = s; stateStart = millis(); }
void doAbort(const char* why) {
  targetUs = 1000; cmdUs = 1000; writeEsc(1000);   // immediate, no slew
  setState(ABORT);
  char b[96]; snprintf(b, sizeof b, "ABORT %s%s", why, THROTTLE_OUTPUT_ENABLED ? "" : " - LOG-ONLY MODE: CUT BATTERY POWER BY HAND NOW"); event(b);
}
float rpmNow() {
  noInterrupts(); uint32_t p = pulsePeriodUs, l = lastPulseUs; interrupts();
  if (p == 0 || micros() - l > 500000) return 0;      // stale: stopped
  return 60.0e6f / (p * PULSES_PER_REV);
}

void setup() {
  Serial.begin(115200);
  ledcAttach(PIN_ESC, 250, 16);       // core 3.x API; on core 2.x use ledcSetup()/ledcAttachPin()
  writeEsc(1000);                      // output low immediately
  hx.begin(PIN_HX_DT, PIN_HX_SCK);
  Wire.begin(21, 22);
  if (!ina.begin()) Serial.println("# INA260 not found");
  ina.setAveragingCount(INA260_COUNT_1); ina.setCurrentConversionTime(INA260_TIME_558_us); ina.setVoltageConversionTime(INA260_TIME_558_us);
  pinMode(PIN_RPM, INPUT_PULLUP); attachInterrupt(digitalPinToInterrupt(PIN_RPM), onPulse, FALLING);
  delay(500); tareRaw = hx.read_average(10);
  Serial.println("# PP Drone thrust stand firmware (UNTESTED). IDLE. Send ARM then GO.");
}

void handleCommand(String c) {
  c.trim(); c.toUpperCase();
  if (c == "H") { lastHeartbeat = millis(); return; }
  if (c == "X") { doAbort("host"); return; }
  if (c == "TARE") { if (state == IDLE || state == ARMED || state == DONE || state == ABORT) { tareRaw = hx.read_average(10); event("TARE"); } return; }
  if (c == "ARM") { if (state == IDLE || state == DONE || state == ABORT) { lastHeartbeat = millis(); cmdUs = 1000; stepIdx = 0; annotUs = 1000; setState(ARMED); event("ARMED"); } return; }
  if (c.length() > 1 && c[0] == 'M' && !THROTTLE_OUTPUT_ENABLED && (state == ARMED || state == HOLD)) {
    int us = c.substring(1).toInt();
    if (us <= 1000) { annotUs = 1000; setState(ARMED); }
    else { annotUs = us; stepIdx++; if (state != HOLD) runStart = millis(); setState(HOLD); }
    return;
  }
  if (c == "GO") {
    if (!THROTTLE_OUTPUT_ENABLED) return;
    if (state == ARMED) { stepIdx = 0; runStart = millis(); targetUs = 1000 + 1000 * STEP_FRAC[0]; setState(HOLD); event("GO"); }
    return;
  }
}

void loop() {
  uint32_t now = millis();
  while (Serial.available()) { char ch = Serial.read(); if (ch == '\n') { handleCommand(rx); rx = ""; } else if (rx.length() < 32) rx += ch; }

  // sensors (HX711 at 10 SPS by default: poll only when ready so loop never blocks long)
  static long raw = 0; static float thrust = 0;
  if (hx.is_ready()) { raw = hx.read(); thrust = (raw - tareRaw) / SCALE_COUNTS_PER_GF; }
  float v = ina.readBusVoltage() / 1000.0f, i = ina.readCurrent() / 1000.0f;   // library returns mV and mA
  float rpm = rpmNow();

  // safety checks, active whenever output may be non-zero
  if (state == ARMED || state == HOLD || state == COOL) {
    if (now - lastHeartbeat > HEARTBEAT_TIMEOUT_MS) doAbort("heartbeat lost");
    else if (state == HOLD || state == COOL) {
      if (THROTTLE_OUTPUT_ENABLED && now - runStart > TOTAL_RUN_TIMEOUT_MS) doAbort("run timeout");
      else if (fabsf(thrust) > LIM_THRUST_GF) doAbort("thrust limit");
      else if (state == HOLD && v < LIM_VOLTAGE_MIN && v > 1.0f) doAbort("undervoltage");
      else if (LIM_RPM_MAX > 0 && rpm > LIM_RPM_MAX) doAbort("rpm limit");
      else if (i > LIM_CURRENT_A) { if (!overCurrentSince) overCurrentSince = now; if (now - overCurrentSince > LIM_CURRENT_MS) doAbort("overcurrent"); }
      else overCurrentSince = 0;
    }
  }

  // schedule
  if (!THROTTLE_OUTPUT_ENABLED) { /* log-only: no schedule */ }
  else if (state == HOLD && now - stateStart >= STEP_DWELL_MS[stepIdx]) {
    targetUs = 1000; setState(COOL);
  } else if (state == COOL) {
    uint32_t cool = (STEP_FRAC[stepIdx] >= 0.7f) ? COOL_MS_HIGH : COOL_MS_LOW;
    if (now - stateStart >= cool) {
      stepIdx++;
      if (stepIdx >= N_STEPS) { setState(DONE); event("DONE"); }
      else { targetUs = 1000 + 1000 * STEP_FRAC[stepIdx]; setState(HOLD); }
    }
  }

  // slew-limited output (abort bypasses the slew)
  if (now - lastSlew >= 10) {
    float dt = (now - lastSlew) / 1000.0f; lastSlew = now;
    float maxd = SLEW_US_PER_S * dt;
    if (state == ABORT || state == IDLE || state == DONE) cmdUs = 1000;
    else cmdUs += constrain(targetUs - cmdUs, -maxd * 3, maxd);   // ramp down 3x faster than up
    writeEsc(cmdUs);
  }

  // telemetry at about 50 Hz
  if (now - lastLog >= 20) {
    lastLog = now;
    Serial.printf("D,%lu,%s,%d,%d,%ld,%.2f,%.3f,%.3f,%.0f\n", (unsigned long)now, STATE_NAME[state], THROTTLE_OUTPUT_ENABLED ? stepIdx + 1 : stepIdx, THROTTLE_OUTPUT_ENABLED ? (int)cmdUs : annotUs, raw, thrust, v, i, rpm);
  }
}
