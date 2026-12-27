# VRXFILE Sun Sensor Simulator — User & Engineering Manual

**Complete Technical Guide to Simulation, 3D Visualization, E3 Circuit Schematic Design, and Analysis of Spacecraft Sun Sensors**

| Document Metadata | Value |
|---|---|
| **Application Name** | VRXFILE Sun Sensor Simulator |
| **Software Version** | `1.0.0` |
| **Target Spacecraft Environment** | Low Earth Orbit (LEO ≤ 800 km), 5-Year Mission Lifetime |
| **Supported Sensor Architectures** | 9 Architectures (Fine Sun Sensors / FSS, Medium/Coarse Sun Sensors / MSS, 2D Digital CMOS / DSS) |
| **Localization & UI Themes** | 11 Languages (including RTL), 6 UI Themes (synchronized with PDF export) |
| **Editions** | Web Application (React/TypeScript) & Standalone Desktop App (`VRXFILE-SunSensor-Sim.py`) |
| **Author** | Rostislav Varzar (`vrxfile@mail.ru`, `vrxfile1987@gmail.com`) |

---

## Table of Contents

1. [Purpose and Scope of the Application](#1-purpose-and-scope-of-the-application)
2. [System Architecture and Requirements](#2-system-architecture-and-requirements)
3. [User Interface and Workspace Layout](#3-user-interface-and-workspace-layout)
4. [Interactive 3D Viewport and Camera Controls](#4-interactive-3d-viewport-and-camera-controls)
5. [Sun Position, Orbital Environment, and Live Telemetry](#5-sun-position-orbital-environment-and-live-telemetry)
6. [Detailed Guide to All 9 Sun Sensor Architectures](#6-detailed-guide-to-all-9-sun-sensor-architectures)
   - [6.1 Master Comparison Table of All 9 Models](#61-master-comparison-table-of-all-9-models)
   - [6.2 Detailed Engineering Breakdown (Models #1–#9)](#62-detailed-engineering-breakdown-models-19)
7. [Electrical Circuit Schematic Generator (E3)](#7-electrical-circuit-schematic-generator-e3)
8. [Wiring Harnesses, Angle Calculation Code (ANSI C), and Desktop Script](#8-wiring-harnesses-angle-calculation-code-ansi-c-and-desktop-script)
9. [Technical Specifications Table (Sensor Specs)](#9-technical-specifications-table-sensor-specs)
10. [Themed Engineering Report Export to PDF](#10-themed-engineering-report-export-to-pdf)
11. [UI Themes and Multilingual Interface (Including RTL)](#11-ui-themes-and-multilingual-interface-including-rtl)
12. [Typical Engineering Workflows and Troubleshooting](#12-typical-engineering-workflows-and-troubleshooting)

---

## 1. Purpose and Scope of the Application

**VRXFILE Sun Sensor Simulator** is a specialized engineering environment for interactive modeling, 3D visualization, electrical schematic design, and comparative analysis of **9 spacecraft sun sensor architectures** used in Attitude Determination and Control Systems (ADCS) of small satellites operating in **Low Earth Orbit (LEO ≤ 800 km)** with a **5-year operational lifetime**.

The application covers the complete preliminary and detailed design workflow for a sun sensor:

- **Real-Time Opto-Physical Simulation:** computes irradiance, photocurrents, centroid positions, 10-/16-bit ADC counts, `Pt1000` RTD resistance (IEC 60751), inverse Sun-angle reconstruction `(θX, θY)`, and methodological angular error `(ΔX, ΔY)`.
- **Interactive 3D Mechanical Visualization:** layered cutaway rendering of the housing, baffle/bezel, optical stack (cerium-doped and fused-silica windows, chrome aperture masks), PCBs, photodetector packages, harness connectors, live AM0 Sun vector, and illuminated light spots/slits on the silicon dice.
- **Electrical Circuit Design (E3 & Harnesses):** automatic generation of vector electrical circuit schematics (E3) adapting to the chosen ADC interface (`SPI TI ADS124S08` or `I²C 2× TI ADS122C04`), latch-up current limiters (`LCL` / SEL protection), galvanic `I²C` isolation, high-speed `LVDS 720 Mbps` differential links, and ratiometric `Pt1000` measurement chains.
- **Flight Software Reference Generation:** inspection and one-click copying of verified **ANSI C** Sun-angle computation algorithms for all 9 sensor architectures.
- **Comparative Specifications Analysis:** interactive engineering specifications modal displaying 12 standardized parameters for the selected sensor alongside a side-by-side matrix comparing all 9 models.
- **Automated Documentation Export:** generation of a complete multi-page vector engineering dossier in **PDF 1.4** format inheriting the active UI color theme and selected interface language.

### Space Environment Factors Modeled in the Simulator

| LEO Factor (≤ 800 km, 5 Years) | Representation in Simulator & Sensor Designs |
|---|---|
| **AM0 Solar Constant** | Nominal `1361 W/m²`, adjustable across `200–1450 W/m²` (covers ±3.3% seasonal variation, partial eclipse/penumbra, and ground sun-simulator testing). |
| **Earth Albedo (Visible / NIR)** | `500–700 nm` bandpass filters, integrated `V(λ)` human-eye response in `VEMD5510FX01` (`420–620 nm`), and completely albedo-immune `UVC 240–280 nm` sensing in `AS7331-AQF` (absorbed by Earth's stratospheric ozone layer). |
| **Total Ionizing Dose (TID)** | Radiation-hardened cerium-doped shield glass (`K508`/`CMG`, `2.0–3.0 mm`), pure synthetic UV fused silica `KU-1`/`JGS1` (zero Cerium for UVC transmission), and relocation of active electronics (TIA, ADC) into the shielded spacecraft bay for passive sensor heads. |
| **Single-Event Effects / Latch-Up (SEL)** | Independent auto-retry Latch-Up Current Limiters (`4× LCL` `10 mA / 200 ms` for `VEML4031`/`AS7331` pyramids; 3-rail sequenced `LCL` power controller for `NOIP1SN2000A`). |
| **Thermal Cycling (−60…+115 °C)** | Embedded `Pt1000` RTDs (IEC 60751), copper thermal-sink collet and strict `≤ +60 °C` monitoring for `FD-19KK`, PWM micro-heater (`22 Ω`) for `TCD1254GFG`, and on-chip `Tsensor` (`0.75 °C/LSB`) inside `NOIP1SN2000A`. |

---

## 2. System Architecture and Requirements

The software is delivered in two functionally equivalent editions sharing an identical mathematical and geometric engine:

1. **Web Application (React + TypeScript + Vite):** runs directly in any modern browser with zero installation, persists the active language and UI theme in `localStorage`, exports high-resolution PNG E3 schematics and themed multi-page PDF reports, and provides direct downloads of the standalone Python distribution and user manuals.
2. **Standalone Desktop Edition (`VRXFILE-SunSensor-Sim.py`):** a single self-contained **Python 3.12+ / 3.13** script with a **Tkinter** GUI requiring **zero third-party PyPI packages** and no native `.dll` dependencies.

### Distribution Package Contents

| File | Description |
|---|---|
| `VRXFILE-SunSensor-Sim.py` | Standalone Python/Tkinter desktop application (all 9 sensors, 3D, E3, Specs, 6 themes, 11 languages, built-in vector PDF 1.4 writer). |
| `requirements.txt` | Python dependency manifest confirming standard-library-only execution on Python 3.12+. |
| `README.md` | Quick project reference, architecture summary, and launch instructions. |
| `manuals/USER_MANUAL_EN.md` | Complete User & Engineering Manual in English (Markdown). |
| `manuals/USER_MANUAL_EN.pdf` | Complete User & Engineering Manual in English (print-ready A4 PDF with vector diagrams). |
| `manuals/USER_MANUAL_RU.md` | Complete User & Engineering Manual in Russian (Markdown). |
| `manuals/USER_MANUAL_RU.pdf` | Complete User & Engineering Manual in Russian (print-ready A4 PDF with vector diagrams). |

### Standard Python Modules Used by the Desktop Edition

- `os`, `sys` — system TrueType font discovery and runtime platform detection;
- `math` — Sun-vector trigonometry, optical slit/pinhole projection, and 3D rotation matrices;
- `zlib`, `struct` — `FlateDecode` PDF stream compression and binary `.ttf` table parsing for embedded Unicode font subsets;
- `datetime` — report timestamps and automatic PDF output filenames;
- `tkinter`, `tkinter.ttk`, `tkinter.filedialog`, `tkinter.messagebox` — desktop GUI, 3D/E3 drawing canvases, tables, and native file dialogs.

### Installing and Running the Desktop Edition

```bash
# 1. Verify dependencies (no external PyPI packages required)
pip install -r requirements.txt

# 2. Debian / Ubuntu Linux only (if Tk bindings are not preinstalled)
sudo apt-get install python3-tk

# 3. Launch the standalone desktop simulator
python VRXFILE-SunSensor-Sim.py
```

---

## 3. User Interface and Workspace Layout

The main window follows a disciplined engineering layout composed of a **top tool bar**, a **sensor & circuit configuration bar**, and a **three-column workspace**:

```text
+======================================================================================+
| [App Title]  | [About] [Language (11)] [Theme (6)] [Export PDF] | [.py][req][README] |
+--------------------------------------------------------------------------------------+
| Sensor Model: [ 1..9 Architecture Dropdown ] | ADC: [SPI | I²C] | [E3] | [Specs]     |
+---------------------------------+-----------------------+----------------------------+
|  COLUMN 1 (LEFT)                |  COLUMN 2 (CENTER)    |  COLUMN 3 (RIGHT)          |
|  ┌───────────────────────────┐  |  ┌─────────────────┐  |  ┌──────────────────────┐  |
|  │ 3D Sensor Model           │  |  │ Computed Angles │  |  │ Inspector Tabs:      │  |
|  │ & Live Sun Vector         │  |  │ (θX, θY), Error │  |  │ • Wiring Schematic   │  |
|  │ [ISO][TOP][SIDE]          │  |  │ (ΔX, ΔY), Resp. │  |  │ • Angle Code (C)     │  |
|  │ [Cover: ON] [Reset]       │  |  │ (SX, SY), FOV   │  |  │ • Fixed .py Script   │  |
|  └───────────────────────────┘  |  ├─────────────────┤  |  │                      │  |
|  ┌───────────────────────────┐  |  │ Live Sensor &   │  |  │ Vector Harness /     │  |
|  │ Sun & Environment Control │  |  │ ADC Telemetry   │  |  │ ANSI C Listing /     │  |
|  │ (θX, θY, Flux E, Temp T)  │  |  │ (Channel Bars)  │  |  │ Package & Manuals    │  |
|  │ [Presets] [Orbit (auto)]  │  |  │                 │  |  │                      │  |
|  └───────────────────────────┘  |  └─────────────────┘  |  └──────────────────────┘  |
+======================================================================================+
```

### Top Bars & Primary Controls

1. **Top Header Bar:**
   - **About** — opens the information dialog displaying version, mission scope, author contact details (`vrxfile@mail.ru`, `vrxfile1987@gmail.com`), one-click email copy, and direct downloads for both English and Russian user manuals.
   - **Language Selector (11 Languages)** — switches the entire UI, schematics, specs table, and PDF output instantaneously; activates right-to-left (`RTL`) document layout for Hebrew, Arabic, and Persian.
   - **Theme Selector (6 Themes)** — switches the visual palette across the UI, 3D viewport, wiring diagrams, E3 schematics, and PDF report export.
   - **Export PDF** — generates and downloads the complete multi-page engineering dossier.
   - **Desktop Package Downloads** — direct downloads for `VRXFILE-SunSensor-Sim.py`, `requirements.txt`, and `README.md`.
2. **Sensor & Circuit Configuration Bar:**
   - **Sensor Model Dropdown** — selects any of the 9 sun sensor architectures (immediately rebuilding the 3D CAD scene, telemetry channels, wiring harness, C code listing, and E3 schematic).
   - **ADC Interface Toggle** — for analog sensors (#1, #2, #4, #5, #6, #8), switches between **`SPI (ADS124S08)`** and **`I²C (2× ADS122C04)`**; for digital sensors (#3, #7, #9), displays the native bus (`I²C + ADS122C04` or `LVDS 720Mbps + SPI`).
   - **Circuit Schematic (E3)** — opens the full-screen vector E3 schematic modal with live ADC switching, PNG download, and PDF export.
   - **Sensor Specs** — opens the Technical Specifications modal with *Selected Sensor* and *Compare All 9* views.
   - **Status Readout (Right)** — shows the mission baseline summary or transient action confirmations (code copied, email copied, PDF generated).

---

## 4. Interactive 3D Viewport and Camera Controls

The 3D viewport renders true-to-scale parametric CAD geometry for all 9 sensors derived from real millimeter dimensions in the FreeCAD source scripts:

- **Orbit Rotation:** click and drag with the **left mouse button** inside the 3D canvas for unrestricted 360° azimuth (`YAW`) and elevation (`PITCH`) rotation.
- **Zooming:** scroll the **mouse wheel** to zoom in or out (`ZOOM`).
- **Camera Presets:**
  - **`ISO`** — standard isometric projection (`YAW = 35°`, `PITCH = 26°`, `ZOOM = 5.2×`);
  - **`TOP`** — orthogonal top-down view along the `+Z` boresight axis to inspect illuminated spot positions on the active silicon area;
  - **`SIDE`** — lateral profile view to inspect aperture height `H_ap`, 45° pyramid tilt faces, and multi-glass optical stack thickness;
  - **`Reset`** — restores the default isometric viewpoint.
- **Cover Toggle (`Cover: ON / OFF`):** hides or displays the upper protective bezel/baffle and aperture mask to inspect internal photodetector dice, PCBs, connectors, `Pt1000` RTD, and illuminated spots.
- **Layered Cutaway Depth Sorting:** ensures internal assemblies (PCBs, packages, slits, illuminated regions, and AM0 rays) remain unobstructed from every viewing angle.
- **Viewport HUD:** displays live camera angles (`YAW`, `PITCH`, `ZOOM`), current Sun incidence angles (`θX`, `θY`), and the `X / Y / Z` coordinate triad legend.

---

## 5. Sun Position, Orbital Environment, and Live Telemetry

### "Sun Position & Environment Control" Panel

| Parameter | Range | Step | Default | Description |
|---|---|---|---|---|
| **Sun Angle `θX`** | `−60.0° … +60.0°` | `0.5°` | `+12.0°` | Sun ray incidence angle in the `XZ` plane |
| **Sun Angle `θY`** | `−60.0° … +60.0°` | `0.5°` | `−8.0°` | Sun ray incidence angle in the `YZ` plane |
| **Solar Flux `E`** | `200 … 1450 W/m²` | `10 W/m²` | `1361 W/m²` (AM0) | Incident solar irradiance density |
| **Temperature `T`** | `−60 … +115 °C` | `1 °C` | `+20 °C` | Sensor housing / PCB base temperature |

- **Quick Angle Presets:** **`0°, 0°`** (normal boresight incidence), **`+15°, -10°`** (nominal operating point), **`-25°, +20°`** (linear FOV boundary test for narrow-field FSS), and **`+40°, -35°`** (wide-field pyramid and saturation check).
- **Orbit Sweep (`Orbit (auto)` / `Stop`):** runs a continuous Lissajous orbital scan (`θX = 38°·sin(φ)`, `θY = 28°·sin(0.65·φ)` at ~55 ms update intervals) to observe real-time 3D spot tracking and telemetry response.

### "Computed Angles & Accuracy" Panel

- **Computed `θX` and `θY`** — angles reconstructed by the flight inverse algorithm from simulated sensor outputs (displayed to `0.001°`).
- **Angular Error `(ΔX, ΔY)`** — difference between reconstructed and true angles (`θ_calc − θ_true`). Within the linear FOV it remains `~0.000°`; beyond the linear boundary it illustrates optical vignetting and field-of-view roll-off.
- **Normalized Response `(SX, SY)`** — dimensionless ratiometric or centroid coordinates invariant to solar flux `E`.
- **FOV Operating Status:**
  - `● Inside linear FOV` — Sun incidence lies within the rated linear field of view;
  - `▲ FOV edge / non-linearity` — approaching mask boundary, partial vignetting, or reduced spot count;
  - `✖ Outside FOV` — Sun vector is occluded by the housing/baffle or has exited the active detector area.

### "Sensor Readouts (Telemetry)" Panel

Displays normalized bar gauges, engineering-unit values (mA, µA, counts, pixels, DN, Ω), and equivalent 16-bit codes (`ADC: 0..65535`) for every active channel, plus the **`Pt1000`** platinum RTD computed with the exact IEC 60751 Callendar–Van Dusen polynomial:

$$R(T) = R_0 \cdot \left(1 + A \cdot T + B \cdot T^2 + C \cdot (T - 100) \cdot T^3\right)$$

where $R_0 = 1000.0\ \Omega$, $A = 3.9083 \times 10^{-3}\ \text{°C}^{-1}$, $B = -5.775 \times 10^{-7}\ \text{°C}^{-2}$, and $C = -4.183 \times 10^{-12}\ \text{°C}^{-4}$ for $T < 0\ \text{°C}$ ($C = 0$ for $T \ge 0\ \text{°C}$).

---

## 6. Detailed Guide to All 9 Sun Sensor Architectures

### 6.1 Master Comparison Table of All 9 Models

| # | Model / 3D CAD Code | Class | Photodetector | Linear FOV | Accuracy | Interface / ADC | Dimensions (mm) & Mass | Temp Range |
|---|---|---|---|---|---|---|---|---|
| **1** | **4× OPR2101** (`FSS-4xOPR2101-3D-A`) | FSS | 4× TT OPR2101 (6-elem. `1-2-2-1` cluster) | `±40.5° × ±40.5°` | `≤ 0.05°` (3σ) | 4× OPA388 + ADS124S08 / 2× ADS122C04 | `44×44×16.17`, ~48 g | `−60…+115 °C` |
| **2** | **4× OPR2101** (`FSS-4xOPR2101-3D-B`) | FSS (2× Red.) | 4× TT OPR2101 (24 indep. dice) | `±41.2° × ±41.2°` | `≤ 0.03°` (3σ) | 2× MUX8 + OPA388 + ADS124S08 / 2× ADS122C04 | `44×44×16.17`, ~52 g | `−60…+115 °C` |
| **3** | **4× VEML4031** (`MSS-4xVEML4031-Pyramid`) | MSS | 2× VEML4031X00 + 2× VEML40311X00 | `±45.0° × ±45.0°` | `≤ 0.25°` | 2× I²C (`0x29`/`0x10`) + ISO1540 + 4× LCL + ADS122C04 | `66×52×19.70`, ~78 g | `−40…+105 °C` |
| **4** | **1× Hamamatsu S5980** (`FSS-2Axis-QuadPIN`) | FSS | 1× S5980 (4 quadrants `2.5×2.5 mm`) | `±32.0° × ±32.0°` | `≤ 0.04°` (3σ) | 4× OPA388 + ADS124S08 / 2× ADS122C04 | `34×34×16.40`, ~28 g | `−40…+100 °C` |
| **5** | **1× FD-19KK** (`FSS-FD19KK-3D`) | FSS (Narrow) | 1× FD-19KK Gr. A/B (TO Ø7.2 mm, 4× 1 mm) | `±13.4° × ±13.4°` | `≤ 0.015°` (~0.79″/LSB) | 4× OPA388 (PGA 4×/8×) + ADS124S08 / 2× ADS122C04 | `34×34×22.75`, ~44 g | **`−60…+60 °C`** |
| **6** | **1× TCD1254GFG** (`FSS-TCD1254GFG-3D`) | FSS (CCD) | 1× Toshiba TCD1254GFG (2500 px, 5.25 µm) | `±32.9° × ±31.4°` | `≤ 0.0033°` (~12″) | OPA350/388 + 74HC04 + Fast ADC + ADS124S08/122C04 | `44×36×20.20`, ~56 g | `−25…+60 °C` (+heater) |
| **7** | **4× AS7331-AQF** (`MSS-4xAS7331-3D`) | MSS (UV) | 4× ams AS7331-AQF (UVC 240–280 nm) | `±45.0° × ±45.0°` | `≤ 0.15°` (0% albedo) | Single I²C (`0x74..0x77`) + ISO1540 + 4× LCL + ADS122C04 | `72×58×21.20`, ~92 g | `−40…+125 °C` |
| **8** | **4× VEMD5510FX01** (`FSS-4xVEMD5510-3D`) | FSS (`V(λ)`) | 4× Vishay VEMD5510FX01 (QFN `5×4 mm`, 540 nm) | `±25.1° × ±25.1°` | `≤ 0.03°` (~1.49″/LSB) | 4× OPA388 (`Rf=3.30 kΩ`) + ADS124S08 / 2× ADS122C04 | `44×44×14.80`, ~45 g | `−40…+110 °C` |
| **9** | **1× NOIP1SN2000A-QTI** (`DSS-NOIP1SN2000A-3D`) | 2D DSS (CMOS) | 1× onsemi PYTHON 2000 (`1920×1200`, 4.8 µm) | `±36.0° × ±19.7°` (25 spots) | `~2.48″` (`0.00069°`, 1σ) | 8/4/2/1× LVDS 720 Mbps + SPI + 3× LCL + ADS122C04 | `64×50×19.60`, ~98 g | `−40…+85 °C` (`T_J`) |

### 6.2 Detailed Engineering Breakdown (Models #1–#9)

#### Model 1. `4× OPR2101` — 4-Slit Differential Knife-Edge (Cross Layout, `FSS-4xOPR2101-3D-A`)
- **Operating Principle:** four TT Electronics `OPR2101` ceramic packages (`7.24 × 6.35 × 1.47 mm`), each housing a staggered 6-element `1-2-2-1` photodiode cluster (`A`, `F`, `B`, `E`, `C`, `D` dice of `1.23 × 0.72 mm`), are paralleled per package and mounted in a cross (`X+`, `X−`, `Y+`, `Y−`) beneath a quartz-chrome mask with four `3.20 × 6.60 mm` slits at height `H_ap = 1.60 mm`.
- **Angle Reconstruction:** computes the normalized difference $S_X = (I_{X+} - I_{X-}) / (I_{X+} + I_{X-})$ followed by an exact three-segment piecewise-linear inverse along the gapless `u` axis (`2.73 mm`), eliminating both the stepped `1-2-2-1` cluster geometry and AM0 flux drift: $\theta_X = \arctan(\Delta x(S_X) / H_{ap})$.
- **Signal Chain:** passive optical head, 6-wire shielded `2×3` harness (`4× PD`, `COM`, `Pt1000`), and 4 `TI OPA388` TIA stages (`Rf = 1.0 kΩ`, zero-bias photovoltaic mode `VR = 0 V`).

#### Model 2. `4× OPR2101` — 6-Pixel Centroid with 2× Redundancy (`FSS-4xOPR2101-3D-B`)
- **Operating Principle:** uses the same unified `44 × 44 × 16.17 mm` housing but reads out all **24 independent photodiode dice** across four `OPR2101` packages (4 rows at `1.00 mm` pitch: `A`, `F+B`, `E+C`, `D`) under narrow centered `1.44 × 5.60 mm` slits (`H_ap = 1.60 mm`).
- **Redundancy:** each package independently determines the angle along its axis, delivering 100% hot/cold hardware redundancy (`X_PRI` / `X_RED` and `Y_PRI` / `Y_RED`) plus dual independent `Pt1000` RTDs over a 28-pin harness.
- **Algorithm:** 4-row weighted centroid with bisection compensation of the `0.28 mm` inter-row dead-gap S-curve achieves `≤ 0.03°` (3σ) accuracy over `±41.2°`.

#### Model 3. `4× VEML4031X00 / 40311X00` — 4-Sided 45° Pyramid (`MSS-4xVEML4031-Pyramid`)
- **Operating Principle:** digital coarse/medium sun sensor (MSS) built on 4 faces tilted at `45°` inside a machined `66 × 52 × 19.70 mm` housing. Pairs two Vishay ambient light sensor variants with distinct factory I²C addresses (`0x29` and `0x10`), protected by `Ø11×2 mm` cerium-doped glass windows with `ND 0.25` attenuation to prevent AM0 saturation.
- **Algorithm:** cosine irradiance law on `45°` tilted planes yields $\tan\theta_X = (C_{X+} - C_{X-}) / (C_{X+} + C_{X-})$ across `±45°` linear FOV (full acquisition up to `±60°`).
- **Protection & Interface:** dual galvanically isolated `I²C` buses (`ISO1540`), `4×` independent `LCL` switches (`10 mA`, `200 ms` auto-retry) against SEL, and an external `TI ADS122C04` ADC for `Pt1000` telemetry.

#### Model 4. `1× Hamamatsu S5980` — 4-Quadrant PIN Photodiode (`FSS-2Axis-QuadPIN`)
- **Operating Principle:** ultra-compact (`34 × 34 × 16.40 mm`, ~28 g) two-axis FSS based on a single ceramic 4-quadrant PIN photodiode `S5980` (`4×` elements of `2.5 × 2.5 mm`, `5 × 5 mm` active area) beneath a `2.50 × 2.50 mm` square pinhole at `H_ap = 2.00 mm` with a `500–700 nm` bandpass filter.
- **Algorithm:** classic ratiometric quad-cell displacement using $(Q_A + Q_D)$ vs. $(Q_B + Q_C)$ along X and $(Q_A + Q_B)$ vs. $(Q_C + Q_D)$ along Y, yielding `±32.0°` linear FOV and `≤ 0.04°` (3σ) precision.

#### Model 5. `1× FD-19KK (ФД-19КК Gr. A/B)` — 4-Quadrant Hermetic TO-Can (`FSS-FD19KK-3D`)
- **Operating Principle:** high-precision narrow-FOV FSS built around a hermetic metal-glass 4-quadrant PIN photodiode `FD-19KK` (`TO` package `Ø7.2 mm` with `135°` index tab, four `1.00 × 1.00 mm` quadrants separated by a `0.05 mm` dead gap). Uses a `1.00 × 1.00 mm` square aperture in a `Ø24 mm` quartz-chrome mask at `H_ap = 2.00 mm`.
- **Precision & Math:** exact dead-gap compensation (`A_eff = 0.95 mm`) delivers `±13.4°` linear FOV and `~0.79″/LSB` resolution (`≤ 0.015°` accuracy).
- **Thermal Design:** strict `≤ +60 °C` upper operating limit enforced via a white low-`α_s/ε` thermal-control bezel, copper thermal-sink collet, and `Pt1000` RTD on a circular `Ø20 mm` polyimide PCB.

#### Model 6. `1× Toshiba TCD1254GFG` — N-Slit Linear CCD (`FSS-TCD1254GFG-3D`)
- **Operating Principle:** two-axis digital FSS based on a single linear CCD array `Toshiba TCD1254GFG` (`GLCC-16`, `2500` effective pixels, `5.25 µm` pitch, `13.125 mm` active length). An N-shaped quartz-chrome slit mask sits at `H_ap = 4.50 mm` (two parallel slits spaced by `D0 = 3.20 mm` plus a `45°` diagonal slit).
- **Algorithm:** three illuminated peaks (`P1`, `P2`, `P3`) appear simultaneously in every scan line. The midpoint $(P_1 + P_3)/2$ measures `θX` (`±32.9°`), while the offset of diagonal peak $P_2$ relative to the midpoint unambiguously determines orthogonal angle `θY` (`±31.4°`) with `~12″` (`≤ 0.0033°`) sub-pixel precision.
- **Electronics & Thermal Control:** `OPA350`/`OPA388` video front-end, `74HC04` clock driver (`φM = 2 MHz`, `ICG`, `SH`), electronic shutter against TID dark current, and an onboard `1206` `22 Ω` PWM micro-heater (active below `−15 °C`) maintaining `−25…+60 °C`.

#### Model 7. `4× ams OSRAM AS7331-AQF` — Anti-Albedo UV 45° Pyramid (`MSS-4xAS7331-3D`)
- **Operating Principle:** 4-sided 45° CNC aluminum pyramid (`72 × 58 × 21.20 mm`, ~92 g) built around `ams OSRAM AS7331-AQF` spectral UV sensors (`OLGA-16`, `UVA`/`UVB`/`UVC` channels, 16-bit ADC, `1–2048×` gain).
- **Earth Albedo Immunity:** operates in the **`UVC 240–280 nm`** solar-blind band completely absorbed by stratospheric ozone, eliminating the `10–15°` Earth-albedo bias typical of visible/NIR coarse sun sensors in LEO.
- **Optics & Bus:** uses pure synthetic UV fused silica `KU-1 / JGS1` `Ø13×2 mm` windows (**strictly zero Cerium**, as Cerium blocks UVC; `T_UVC ≥ 92%`). All four sensors share a **single hardware-addressed I²C bus** (`0x74`, `0x75`, `0x76`, `0x77`, zero I²C MUX required) through `ISO1540` and `4× LCL`.

#### Model 8. `4× Vishay VEMD5510FX01` — 4-Slit Differential V(λ) Cross (`FSS-4xVEMD5510-3D`)
- **Operating Principle:** low-profile (`44 × 44 × 14.80 mm`, ~45 g, `4.85 mm` walls) 4-slit differential knife-edge cross using four `Vishay VEMD5510FX01` photodiodes (`QFN 5.0 × 4.0 × 0.9 mm`, `7.5 mm²` active area, `AEC-Q101` qualified, `φ = ±65°`).
- **Spectral Advantage:** integrated human-eye `V(λ)` spectral filter (`λ_p = 540 nm`, `λ_0.5 = 420–620 nm`) makes the silicon completely blind to near-IR Earth albedo, removing the need for a separate IR-cut filter and simplifying the optics to a 2-glass `Ø34 mm` stack (`1.5 mm` KU-1 quartz Cr-mask + `2.5 mm` cerium shield glass).
- **Geometry & Precision:** because the detector optical window has a 5-vertex chamfer, the four `2.00 × 4.80 mm` slits at `H_ap = 1.90 mm` are positioned strictly within the clean `1.80 × 3.00 mm` rectangular zone. Linear FOV is `±25.1° × ±25.1°` (`±36°` baffle cone), accuracy `≤ 0.03°` (`~1.49″/LSB`), `OPA388` TIA with `Rf = 3.30 kΩ` (`Cf = 10 nF`, `4.82 kHz` cutoff).

#### Model 9. `1× onsemi PYTHON 2000 NOIP1SN2000A-QTI` — Digital 2D CMOS Sun Sensor (`DSS-NOIP1SN2000A-3D`)
- **Operating Principle:** ultra-high-precision 2D digital sun sensor (`64 × 50 × 19.60 mm`, ~98 g, monolithic AlMg6 housing with `5.8 mm` walls and white thermal-control bezel) using a 2.3 MP monochrome global-shutter CMOS imager `onsemi NOIP1SN2000A-QTI` (`1920 × 1200` active / `1984 × 1264` readable pixels, `4.8 µm` pitch, `9.216 × 5.760 mm` active area, ceramic `LCC-84` `19 × 19 × 2.38 mm` offset `(+0.155, −1.697) mm` to align optical center on the housing axis, on-chip 10-bit ADC, `180–230 fps`).
- **5×5 Coded Mask:** 3-glass `Ø30 mm` optical stack (`3.0 mm` cerium shield + `500–700 nm` bandpass + `ND 3.0` non-uniform Golomb/Vernier mask at `H_ap = 4.00 mm`) containing `24` `Ø80 µm` pinholes plus `1` central `Ø110 µm` fiducial pinhole.
- **Accuracy & FOV:** all 25 spots fall on the active sensor across `±36.0° (X) × ±19.7° (Y)` (extended 9-spot tracking to `±42.1° × ±26.3°`). Averaging 25 sub-pixel centroids reduces noise by $\sqrt{25} = 5\times$, achieving **`~2.48″` (`0.00069°`, 1σ)** precision.
- **Power & Interfaces:** 40-pin differential mezzanine connector carrying `8/4/2/1× LVDS @ 720 Mbps` DDR (`100 Ω`) + `CLK 360 MHz` + `SYNC`, 4-wire `SPI ≤ 10 MHz`, `72 MHz` oscillator, `R_IBIAS = 47 kΩ`, **strict 3-rail LCL power sequencer** (`vdd_18 1.8 V → >10 µs → vdd_33 3.3 V → >10 µs → vdd_pix 3.3 V`, reverse order on power-down), on-chip `Tsensor` (`0.75 °C/LSB`) + `Pt1000` via `ADS122C04` (`0x40`).

---

## 7. Electrical Circuit Schematic Generator (E3)

Clicking **Circuit Schematic (E3)** opens the full-screen interactive vector circuit schematic generator for the active sun sensor model.

### Core Schematic Engineering Principles

- **Three-Zone Architecture (`Sensor Head ↔ Harness Shield ↔ Spacecraft Bay`):** every E3 diagram clearly separates the externally mounted optical head from the radiation-shielded spacecraft avionics bay via a dashed harness shield boundary.
- **Switchable ADC Interface for Analog Sensors (#1, #2, #4, #5, #6, #8):**
  - **`SPI (ADS124S08)` Mode:** 24-bit 12-channel delta-sigma ADC `TI ADS124S08` (internal PGA `1–128×`, internal `2.5 V` VREF, dual `IDAC` excitation for ratiometric `Pt1000`, `SPI` link to OBC/FPGA).
  - **`I²C (2× ADS122C04)` Mode:** two 24-bit 4-channel `TI ADS122C04` ADCs (`0x40` and `0x41` on an isolated I²C bus with dedicated ratiometric `Pt1000` channel).
- **`TI OPA388` Analog Front-End:** zero-drift precision op-amp (`≤ 5 µV` offset) serving both **TIA** stages (zero-bias photovoltaic mode `VR = 0 V`, `Rf = 1.0 kΩ` for OPR2101/S5980/FD-19KK and `Rf = 3.30 kΩ` with `Cf = 10 nF`, `4.82 kHz` for `VEMD5510FX01`) and active Butterworth **LPF** stages ahead of the ADC inputs.
- **Dedicated Digital E3 Schematics:**
  - `VEML4031` (#3): dual isolated `I²C` buses (`ISO1540`), `4× LCL`, `TI ADS122C04` for `Pt1000`.
  - `TCD1254GFG` (#6): `OPA350`/`OPA388` video amplifier, `74HC04` clock shaper (`φM`, `ICG`, `SH`), `22 Ω` PWM heater switch, high-speed CCD line ADC + `Pt1000` housekeeping channel.
  - `AS7331-AQF` (#7): single shared `I²C` bus (`0x74..0x77`, zero MUX), `REXT = 3.3 MΩ`, `ISO1540`, `4× LCL`, `ADS122C04` (`0x40`).
  - `NOIP1SN2000A-QTI` (#9): `10×` `100 Ω LVDS` differential pairs (`8× DOUT + CLK + SYNC`) to FPGA (RTG4 / PolarFire / Zynq), `SPI ≤ 10 MHz`, `72 MHz` oscillator, `R_IBIAS = 47 kΩ`, `3× LCL` sequenced power rails (`1.8 V → 3.3 V → PIX`), `ADS122C04` (`0x40`) with high-side `R_REF = 2.49 kΩ 0.05%` and `BAV199` ESD clamping.
- **E3 Modal Controls:** real-time ADC switching, **Download PNG** (high-resolution raster export), and **Export PDF** (full engineering dossier including the E3 sheet).

---

## 8. Wiring Harnesses, Angle Calculation Code (ANSI C), and Desktop Script

The right-hand workspace column contains three dedicated inspector tabs:

1. **Wiring Schematic Tab:**
   - Vector interconnect diagram between the sensor head connector and spacecraft avionics bay, specifying pin numbering (`P1..P6`, `28-pin`, `12-pin`, `40-pin`), signal classes (photocurrents, virtual `0 V AGND`, `100 Ω LVDS` differential pairs, `I²C`/`SPI` buses, `LCL` power rails, `Pt1000`, heater), and braided harness shielding (`SHIELD`).
   - Automatically adapts to the active UI theme and interface language.
2. **Angle Code Tab (ANSI C):**
   - Clean, flight-ready **ANSI C** source listings (`math.h`, single-precision `float`) for all 9 architectures: `OPR2101` piecewise-linear inverse, bisection-corrected centroid, `VEML4031`/`AS7331` cosine pyramids, `S5980` and `FD-19KK` dead-gap compensated quad-cell equations, `TCD1254GFG` 3-peak N-slit solver, `VEMD5510FX01` differential solver, and `NOIP1SN2000A-QTI` 25-spot averaged centroid solver.
   - **Copy Code** copies the complete listing to the clipboard in one click.
3. **Fixed .py Script Tab:**
   - Technical changelog documenting **Python 3.12 / 3.13 & Tk/ttk** compatibility fixes (`Black.TCombobox` styling under the `clam` theme and integer font sizes in the About dialog).
   - Quick buttons to copy the complete `.py` source and download `VRXFILE-SunSensor-Sim.py`, `requirements.txt`, `README.md`, and both English & Russian manuals (`USER_MANUAL_EN.*` / `USER_MANUAL_RU.*`).

---

## 9. Technical Specifications Table (Sensor Specs)

Clicking **Sensor Specs** opens a structured engineering reference dialog:

- **Selected Sensor View:** detailed two-column specification sheet for the active sensor displaying its full name and CAD code (e.g., `DSS-NOIP1SN2000A-3D`).
- **Compare All 9 View:** side-by-side comparison matrix across all 9 architectures with visual highlighting of the active sensor column and horizontal scrolling.
- **12 Standardized Parameters per Model:**
  1. Class & Purpose;
  2. Photodetector & Manufacturer;
  3. Aperture / Optical Mask;
  4. Window, Filtering & Albedo Immunity;
  5. Linear Field of View (FOV);
  6. Accuracy & Resolution;
  7. Spectral & Dynamic Range;
  8. Front-End, ADC & SEL Protection;
  9. Harness, Connector & Redundancy;
  10. Housing Dimensions & Mass;
  11. Thermal Range & Control;
  12. 5-Year LEO Resilience.

---

## 10. Themed Engineering Report Export to PDF

Clicking **Export PDF** (available in the top header, E3 modal, and Sensor Specs modal) produces a **complete multi-page A4 engineering dossier (PDF 1.4)** styled strictly in the **currently active UI theme** and localized in the **currently selected language**.

### Generated PDF Report Structure

| Report Section | Contents |
|---|---|
| **1. Cover, Simulation Parameters & Telemetry** | Program metadata, active orbital conditions (`θX`, `θY`, `E`, `T`), reconstructed angles, angular error `(ΔX, ΔY)`, FOV status, and active sensor telemetry table. |
| **2. Technical Specifications (All 9 Sensors)** | Complete 12-row specification tables for all 9 sun sensor architectures with active sensor highlight. |
| **3. 3D Models of All 9 Sensors** | Isometric 3D CAD renders of all 9 assemblies showing the active Sun vector and illuminated spots in the chosen theme palette. |
| **4. Wiring Schematics of All 9 Sensors** | Complete set of vector harness interconnect diagrams for all 9 models. |
| **5. Electrical Circuit Schematic (E3)** | Full-page E3 schematic of the active sensor with selected ADC mode (`SPI` / `I²C` / `LVDS`), key BOM components, and design notes. |
| **6. Angle Calculation Source Code (ANSI C)** | Complete, unclipped ANSI C flight algorithms for all 9 models paginated cleanly across pages. |

> **Standalone Python PDF Engine:** the PDF writer inside `VRXFILE-SunSensor-Sim.py` uses zero third-party packages — it emits PDF 1.4 objects directly, compresses drawing streams with `zlib`, and automatically embeds script-appropriate system TrueType Unicode fonts (covering Latin, Cyrillic, Hebrew, Arabic/Persian, and Simplified Chinese).

---

## 11. UI Themes and Multilingual Interface (Including RTL)

### 11.1 Six Visual Themes

Selecting a theme updates the entire UI, 3D viewport, wiring schematics, E3 circuit diagrams, specifications table, and exported PDF dossier simultaneously:

| Theme | Internal ID | Visual Style & Palette |
|---|---|---|
| **Dark** | `dark` | High-contrast engineering console (pure black `#000000`, gold `#FFD700`, signal red `#FF2E2E`, crisp white) |
| **Light** | `light` | Daylight technical drawing theme (cool slate `#F1F5F9`, white cards, deep amber `#9A5B00`, crimson `#B91C1C`) |
| **GTA (Miami)** | `gta` | Neon Vice City retro palette (deep violet `#0D061A`, hot magenta `#FF4DB8`, electric cyan `#00F0FF`) |
| **Fallout (Pip-Boy)** | `fallout` | Monochrome phosphor CRT terminal (deep green `#020A04`, phosphor green `#33FF66`, amber `#FFB000`) |
| **Metro 2033** | `metro` | Industrial post-apocalyptic palette (soot charcoal `#0E0D0B`, Nixie orange `#FF9124`, rust red `#E0532F`) |
| **Umbrella Corporation** | `umbrella` | Bio-lab corporate aesthetic (anthracite `#090B0E`, crimson `#E6192E`, ice white `#F8FAFC`, cold cyan `#38BDF8`) |

### 11.2 Eleven Interface Languages

| Code | Language | Native Name | Text Direction |
|---|---|---|---|
| `RU` | Russian (Default) | Русский | `LTR` (Left-to-Right) |
| `EN` | English | English | `LTR` |
| `DE` | German | Deutsch | `LTR` |
| `FR` | French | Français | `LTR` |
| `IT` | Italian | Italiano | `LTR` |
| `ES` | Spanish | Español | `LTR` |
| `PL` | Polish | Polski | `LTR` |
| `ZH` | Chinese (Simplified) | 简体中文 | `LTR` |
| `HE` | Hebrew | עברית | **`RTL`** (Right-to-Left) |
| `AR` | Arabic | العربية | **`RTL`** (Right-to-Left) |
| `FA` | Persian | فارسی | **`RTL`** (Right-to-Left) |

**Engineering `RTL` Discipline:** when `HE`, `AR`, or `FA` is active, navigation bars, labels, controls, and specification tables automatically mirror to `dir="rtl"`, whereas **3D viewports, wiring diagrams, E3 circuit schematics, signed numeric readouts (`+12.000°`, `−8.000°`), and ANSI C code listings** strictly preserve `LTR` orientation so coordinate signs and technical graphics are never distorted. The web app persists both language and theme in `localStorage`.

---

## 12. Typical Engineering Workflows and Troubleshooting

### Workflow 1. Selecting a Sun Sensor Architecture for a Mission
1. Open **Sensor Specs** and switch to **Compare All 9**.
2. Match the architecture to mission requirements:
   - **Wide-FOV coarse Sun acquisition (`±45°`, zero LEO albedo error):** select **#7 (`4× AS7331-AQF`, UVC)**; for low-cost ground/educational prototypes, use **#3 (`4× VEML4031`)**.
   - **Compact medium-FOV analog FSS (`±25°…±41°`):** select **#1 (`4× OPR2101`)**, **#4 (`Hamamatsu S5980`)**, or **#8 (`4× VEMD5510FX01`, no external IR-cut filter)**.
   - **Mission-critical 100% hardware redundancy:** select **#2 (`4× OPR2101` 6-pixel centroid, 24 dice)**.
   - **Arcsecond ultra-fine pointing:** select **#6 (`TCD1254GFG`, ~12″)**, **#5 (`FD-19KK`, narrow `±13.4°` FOV)**, or **#9 (`NOIP1SN2000A-QTI`, `~2.48″` via 25-spot CoG)**.

### Workflow 2. Validating FOV Boundaries and Thermal Behavior
1. Choose the target sensor and activate **Orbit (auto)** or step through the angle presets (`0°, 0°` … `+40°, -35°`).
2. Inspect the illuminated spot displacement in 3D (toggle **`TOP`** view and **`Cover: OFF`** for direct inspection of silicon surfaces).
3. Observe where the FOV indicator transitions from `● Inside linear FOV` to `▲ FOV edge / non-linearity` and monitor the angular error `(ΔX, ΔY)`.
4. Sweep **Temperature T (°C)** across `−60…+115 °C`, verify the `Pt1000` resistance readout, and check sensor thermal envelopes: **`FD-19KK`** must remain `≤ +60 °C`, **`TCD1254GFG`** engages its `22 Ω` heater below `−15 °C`, and **`NOIP1SN2000A-QTI`** junction temperature `T_J` is rated for `−40…+85 °C`.

### Workflow 3. Electronics Design Review & Report Generation
1. For analog sensors, toggle between **`SPI (ADS124S08)`** and **`I²C (2× ADS122C04)`** and open **Circuit Schematic (E3)**.
2. Verify TIA feedback values (`Rf = 1.0 kΩ` or `3.30 kΩ` for `VEMD5510`), `BAV199` clamp diodes, `R_REF = 2.49 kΩ 0.05%` reference resistor, and power sequencing constraints (`NOIP1SN2000A`: strictly `vdd_18 → vdd_33 → vdd_pix` with `> 10 µs` steps).
3. Save the schematic via **Download PNG**, copy the flight algorithm from **Angle Code**, pick the desired theme (e.g., **Light** for paper printing or **Dark** for screen review), and click **Export PDF** to generate the complete themed engineering dossier.

### Troubleshooting
- **`ModuleNotFoundError: No module named 'tkinter'` on Linux:** install the system Tk package via `sudo apt-get install python3-tk`.
- **Printing PDF reports on paper:** switch the UI to the **Light** theme before clicking **Export PDF** — the PDF automatically inherits the light background and high-contrast dark vector lines.
- **Non-zero angular error `(ΔX, ΔY)` at steep angles:** whenever `|θ| > FOV_lin`, non-zero error accurately models physical aperture vignetting and light spots moving off the active photodetector area.

---

*© Rostislav Varzar (`vrxfile@mail.ru`, `vrxfile1987@gmail.com`) — VRXFILE Sun Sensor Simulator v1.0.0*
