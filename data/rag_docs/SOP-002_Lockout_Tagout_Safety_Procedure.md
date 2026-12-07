# SOP-002: Lockout-Tagout (LOTO) Zero-Energy Safety Procedure

**Document ID:** SOP-002  
**Effective Date:** 2026-01-15  
**Applies To:** All CNC Machines, Hydraulic Presses, and Robotic Assembly Cells  
**Compliance Standard:** Singapore Workplace Safety and Health (WSH) Machinery Regulations

---

## 1. Purpose
To prevent unexpected energization, startup, or release of stored hydraulic, pneumatic, or electrical energy while maintenance technicians inspect, clean, or repair shopfloor equipment. **Bypassing LOTO is strictly prohibited under all operational circumstances—including urgent production deadlines.**

---

## 2. Mandatory 6-Step LOTO Sequence

1. **Step 1 — Notify & Prepare:** Inform the Shift Supervisor and affected line operators. Review the machine's energy isolation placard (Electrical 415V, Pneumatic 6 bar, Hydraulic 180 bar).
2. **Step 2 — Controlled Shutdown:** Execute a normal cycle stop via the HMI panel. Wait until the spindle reaches **0 RPM** and hydraulic rams rest at bottom dead center.
3. **Step 3 — Isolate All Energy Sources:** Turn the main electrical disconnect switch to `OFF`, close the main pneumatic ball valve, and engage the hydraulic bleed valve.
4. **Step 4 — Apply Personal Lock & Danger Tag:** Each technician entering the guard zone must attach their **own individually keyed red padlock** and signed **DANGER — DO NOT OPERATE** tag onto the lockout hasp.
5. **Step 5 — Dissipate Stored Energy:** Verify pressure gauges read **0 bar** (pneumatic/hydraulic) and wait 5 minutes for servo-drive DC bus capacitors to discharge.
6. **Step 6 — Try-Start Verification (Zero-Energy Test):** Attempt to start the machine from the HMI control panel to confirm complete isolation. Return controls to `OFF` before entering the enclosure.

---

## 3. Removal of Locks
Only the technician who placed a personal padlock may remove it. Before re-energizing, verify all tools are removed, safety interlocks are closed, and all personnel are clear of the machine perimeter.
