# SOP-001: CNC Spindle Vibration Troubleshooting & Inspection

**Document ID:** SOP-001  
**Effective Date:** 2026-01-15  
**Applies To:** All 5-Axis CNC Machining Centers (`CNC-01`, `CNC-02`, and equivalent HSK-A63 spindle units)  
**Owner:** Predictive Shopfloor Maintenance Team (AIMfg Smart Factory)

---

## 1. Vibration & Temperature Alert Thresholds

| Severity Level | Spindle Vibration (RMS) | Spindle Temperature | Required Immediate Action |
| :--- | :---: | :---: | :--- |
| **NORMAL** | `< 4.5 mm/s` | `< 65.0 °C` | Continue normal production; log hourly telemetry. |
| **WARNING** | `4.5 – 6.9 mm/s` | `65.0 – 74.9 °C` | Reduce feed rate to 80%, inspect tool-holder balance at next batch change, and open a preventive maintenance ticket. |
| **CRITICAL** | `>= 7.0 mm/s` | `>= 75.0 °C` | **Immediate controlled stop** at end of current cut. Do NOT restart until full bearing & runout inspection is signed off. |

---

## 2. Mandatory Inspection Checklist (WARNING or CRITICAL)

> **SAFETY WARNING:** Before opening the CNC enclosure or touching the spindle assembly, you **MUST** execute **SOP-002 (Lockout-Tagout Safety Procedure)** in full.

1. **Verify Sensor Integrity:** Confirm the triaxial accelerometer mounted on the front spindle housing is tightly torqued (12 Nm) and cable shielding is undamaged.
2. **Inspect Tool Holder & Collet:** Remove the HSK-A63 tool holder, clean taper faces with lint-free isopropyl wipes, and check for fretting corrosion or chipped cutting flutes.
3. **Measure Spindle Taper Runout:** Mount a dial test indicator on the spindle taper. Maximum allowable runout is **0.005 mm (5 microns)**.
4. **Bearing Acoustic & Play Check:** Rotate the spindle by hand (under LOTO zero-energy state) to check for roughness, clicking, or axial play exceeding **0.010 mm**.
5. **Replacement Trigger:** If vibration exceeded **7.0 mm/s** twice within 7 days *or* spindle temperature exceeded **80 °C**, replace the front ceramic spindle bearing kit before returning the machine to service.

---

## 3. Return-to-Service Sign-Off
After remediation, run a 15-minute no-load warm-up cycle at 6,000 RPM → 10,000 RPM → 12,000 RPM. Confirm vibration stays below **3.0 mm/s** and temperature below **60 °C** before closing the work order.
