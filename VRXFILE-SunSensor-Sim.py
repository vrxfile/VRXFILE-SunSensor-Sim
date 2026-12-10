# -*- coding: utf-8 -*-
"""
================================================================================
VRXFILE Sun Sensor Simulator (Симулятор солнечных датчиков КА)
Author (Автор):  Rostislav Varzar
Email (Почта):   vrxfile@mail.ru, vrxfile1987@gmail.com
Version (Версия): 1.0.0
Target OS:       Windows (Python 3.12+, pure user-mode Tkinter, zero .dll deps)
================================================================================
Interactive 3D simulator, telemetry analyzer, wiring schematic viewer, angle
calculation code explorer, and vector PDF report exporter for 7 spacecraft sun
sensor architectures (LEO <= 800 km, 5-year active lifetime):
  1. 4x OPR2101 — 4-Slit Differential Knife-Edge (Cross Layout, FSS-4xOPR2101-3D-A)
  2. 4x OPR2101 — 6-Pixel Centroid Redundant (Cross Layout, FSS-4xOPR2101-3D-B)
  3. 4x VEML4031X00/40311X00 — 4-Sided 45-deg Pyramid (MSS_4xVEML4031_Pyramid)
  4. 1x Hamamatsu S5980 — 4-Quadrant PIN Photodiode (FSS_2Axis_QuadPIN)
  5. 1x FD-19KK (gr. A/B) — 4-Quadrant Hermetic TO-Can PIN (FSS_FD19KK_Showcase)
  6. 1x Toshiba TCD1254GFG — N-Slit 2-Axis Linear CCD (FSS-TCD1254GFG-3D)
  7. 4x ams OSRAM AS7331-AQF — Anti-Albedo UV 4-Sided Pyramid (MSS-4xAS7331-3D)
"""

# Standard library imports only (zero external third-party packages required)
import os         # Filesystem path verification for locating system TrueType fonts
import sys        # Python runtime interpreter metadata
import math       # Solar incidence trigonometry, optics, and 3D camera rotations
import zlib       # FlateDecode stream compression for generated PDF objects
import struct     # Big-endian binary unpacking of TrueType (.ttf) font tables
import datetime   # Report timestamps and automatic PDF report filenames
import tkinter as tk
from tkinter import ttk, filedialog, messagebox  # Themed widgets & native OS dialogs

# =============================================================================
# METADATA & STRICT COLOR PALETTE (BLACK, YELLOW, RED, WHITE)
# =============================================================================
APP_AUTHOR = "Rostislav Varzar"
APP_EMAIL_1 = "vrxfile@mail.ru"
APP_EMAIL_2 = "vrxfile1987@gmail.com"
APP_VERSION = "1.0.0"

WIN_W = 1360
WIN_H = 790
WIN_X = 10
WIN_Y = 10

BG_BLACK = "#000000"
BG_PANEL = "#0B0B0B"
BG_CARD = "#141414"
BG_INPUT = "#1A1A1A"

FG_WHITE = "#FFFFFF"
FG_DIM = "#B8B8B8"
FG_YELLOW = "#FFD700"
FG_YELLOW_DARK = "#B8860B"
FG_RED = "#FF2E2E"
FG_RED_DARK = "#8B0000"

BORDER_YELLOW = "#FFD700"
BORDER_RED = "#CC1111"
BORDER_WHITE = "#4A4A4A"

THEMES = {
    "dark": {
        "bg_main": "#000000",
        "bg_panel": "#0B0B0B",
        "bg_card": "#141414",
        "bg_input": "#1A1A1A",
        "bg_canvas": "#000000",
        "bg_accent": "#261D00",
        "bg_red_btn": "#8B0000",
        "fg_primary": "#FFFFFF",
        "fg_dim": "#B8B8B8",
        "fg_yellow": "#FFD700",
        "fg_red": "#FF2E2E",
        "fg_red_btn": "#FFD700",
        "fg_red_close": "#FFFFFF",
        "fg_cyan": "#66D9EF",
        "fg_violet": "#D699FF",
        "border_yellow": "#FFD700",
        "border_red": "#CC1111",
        "border_white": "#4A4A4A",
        "tab_hover": "#222222",
        "fov_ok_bg": "#241D00",
        "fov_ok_fg": "#FFD700",
        "fov_edge_bg": "#8B0000",
        "fov_edge_fg": "#FFFFFF",
        "fov_out_bg": "#2B0000",
        "fov_out_fg": "#FF2E2E",
        "telem_card": "#0F0F0F",
        "telem_border": "#333333",
        "telem_track": "#1E1E1E",
        "telem_track_bdr": "#555555",
        "crosshair": "#1F1F1F",
        "sun_fill": "#FFD700",
        "sun_outline": "#FFFFFF",
        "adc_spi_bg": "#FFD700",
        "adc_spi_fg": "#000000",
        "adc_i2c_bg": "#66D9EF",
        "adc_i2c_fg": "#000000",
        "adc_dig_bg": "#1E1800",
        "adc_dig_fg": "#FFD700",
        "btn_active_bg": "#FFD700",
        "btn_active_fg": "#000000",
        "tbl_bg": "#050505",
        "tbl_hdr": "#141414",
        "tbl_row0": "#090909",
        "tbl_row1": "#101010",
        "tbl_cur_hdr": "#261C00",
        "tbl_cur_row0": "#171200",
        "tbl_cur_row1": "#1D1700",
        "tbl_key_bg": "#111111",
        "tbl_cell_fg": "#E5E5E5",
    },
    "light": {
        "bg_main": "#F1F5F9",
        "bg_panel": "#FFFFFF",
        "bg_card": "#F8FAFC",
        "bg_input": "#FFFFFF",
        "bg_canvas": "#F1F5F9",
        "bg_accent": "#FEF3C7",
        "bg_red_btn": "#B91C1C",
        "fg_primary": "#0F172A",
        "fg_dim": "#475569",
        "fg_yellow": "#9A5B00",
        "fg_red": "#B91C1C",
        "fg_red_btn": "#FFFFFF",
        "fg_red_close": "#FFFFFF",
        "fg_cyan": "#0369A1",
        "fg_violet": "#7E22CE",
        "border_yellow": "#B45309",
        "border_red": "#DC2626",
        "border_white": "#CBD5E1",
        "tab_hover": "#E2E8F0",
        "fov_ok_bg": "#FEF3C7",
        "fov_ok_fg": "#9A5B00",
        "fov_edge_bg": "#B91C1C",
        "fov_edge_fg": "#FFFFFF",
        "fov_out_bg": "#FEE2E2",
        "fov_out_fg": "#991B1B",
        "telem_card": "#F8FAFC",
        "telem_border": "#CBD5E1",
        "telem_track": "#E2E8F0",
        "telem_track_bdr": "#94A3B8",
        "crosshair": "#CBD5E1",
        "sun_fill": "#F59E0B",
        "sun_outline": "#78350F",
        "adc_spi_bg": "#B45309",
        "adc_spi_fg": "#FFFFFF",
        "adc_i2c_bg": "#0369A1",
        "adc_i2c_fg": "#FFFFFF",
        "adc_dig_bg": "#FEF3C7",
        "adc_dig_fg": "#9A5B00",
        "btn_active_bg": "#B45309",
        "btn_active_fg": "#FFFFFF",
        "tbl_bg": "#F8FAFC",
        "tbl_hdr": "#E2E8F0",
        "tbl_row0": "#FFFFFF",
        "tbl_row1": "#F8FAFC",
        "tbl_cur_hdr": "#FEF3C7",
        "tbl_cur_row0": "#FFFBEB",
        "tbl_cur_row1": "#FEF9C3",
        "tbl_key_bg": "#F1F5F9",
        "tbl_cell_fg": "#1E293B",
    },
}


def _adapt_light_stroke(color):
    """Map bright dark-theme stroke/line colors to high-contrast equivalents for light canvas."""
    if not color:
        return color
    up = color.upper()
    if up in ("#FFFFFF", "#FFF"):
        return "#1E293B"
    if up == "#FFD700":
        return "#B45309"
    if up in ("#FFF2A6", "#FFEE88"):
        return "#D97706"
    if up == "#FF2E2E":
        return "#DC2626"
    if up == "#66D9EF":
        return "#0369A1"
    if up in ("#D699FF", "#C880FF"):
        return "#7E22CE"
    return color


# =============================================================================
# BILINGUAL DICTIONARY (RU / EN)
# =============================================================================
TEXTS = {
    "RU": {
        "win_title": f"Симулятор солнечных датчиков КА — {APP_AUTHOR} (v{APP_VERSION})",
        "header_title": "СИМУЛЯТОР СОЛНЕЧНЫХ ДАТЧИКОВ КА (НОО ≤ 800 км, САС 5 ЛЕТ)",
        "sensor_lbl": "Модель датчика:",
        "btn_about": "Об авторе",
        "btn_lang": "Язык: RU",
        "btn_theme_dark": "Тема: Тёмная",
        "btn_theme_light": "Тема: Светлая",
        "btn_pdf": "Экспорт в PDF",
        "btn_schematic": "Принципиальная схема (Э3)",
        "btn_specs": "ТТХ датчика",
        "adc_lbl": "АЦП:",
        "adc_spi": "SPI (ADS124S08)",
        "adc_i2c": "I²C (2× ADS122C04)",
        "adc_digital": "I²C (VEML4031 + ADS122C04)",
        "adc_digital_as7331": "I²C (AS7331-AQF 0x74..0x77 + ADS122C04)",
        "sch_win_title": "Генератор электрической принципиальной схемы (Э3)",
        "specs_win_title": "Таблица технических характеристик солнечных датчиков (НОО ≤ 800 км)",
        "specs_tab_active": "Выбранный датчик",
        "specs_tab_all": "Сравнение всех 7",
        "specs_col_param": "Технический параметр",
        "specs_col_value": "Значение / характеристика",
        "btn_exit": "Выход",
        "sensors": [
            "1. 4× OPR2101 — 4-щелевая дифференциальная (Крест)",
            "2. 4× OPR2101 — 6-пиксельная центроидная (Крест, 2× резерв)",
            "3. 4× VEML4031 — 4-гранная пирамида (45°, MSS)",
            "4. 1× Hamamatsu S5980 — 4-квадрантный фотодиод (ТСД)",
            "5. 1× ФД-19КК — 4-квадрантный металлостеклянный (ТСД)",
            "6. 1× TCD1254GFG — N-щелевой линейный ПЗС (ТСД)",
            "7. 4× AS7331-AQF — антиальбедная УФ-пирамида (45°, ГСД)",
        ],
        "grp_3d": " 3D МОДЕЛЬ ДАТЧИКА И ПОЛОЖЕНИЕ СОЛНЦА ",
        "cam_iso": "ИЗО",
        "cam_top": "СВЕРХУ",
        "cam_side": "СБОКУ",
        "cam_lid": "КРЫШКА: ВКЛ",
        "cam_lid_off": "КРЫШКА: СКРЫТА",
        "cam_reset": "СБРОС КАМЕРЫ",
        "hud_hint": "ЛКМ: вращение 3D | Колесо: масштаб",
        "grp_sun": " УПРАВЛЕНИЕ ПОЛОЖЕНИЕМ СОЛНЦА И СРЕДОЙ ",
        "lbl_tx": "Угол Солнца θX (°):",
        "lbl_ty": "Угол Солнца θY (°):",
        "lbl_flux": "Поток Солнца E (Вт/м²):",
        "lbl_temp": "Температура T (°C):",
        "btn_sweep": "ОРБИТА (АВТО)",
        "btn_sweep_stop": "СТОП ОРБИТА",
        "grp_calc": " ВЫЧИСЛЕННЫЕ УГЛЫ И ТОЧНОСТЬ ",
        "lbl_calc_x": "Вычисленный θX:",
        "lbl_calc_y": "Вычисленный θY:",
        "lbl_err": "Погрешность (ΔX, ΔY):",
        "lbl_norm": "Норм. отклик (SX, SY):",
        "lbl_fov_status": "Режим поля зрения:",
        "fov_ok": "В ЛИНЕЙНОЙ ЗОНЕ",
        "fov_edge": "КРАЙ / НЕЛИНЕЙНОСТЬ",
        "fov_out": "ВНЕ ПОЛЯ ЗРЕНИЯ",
        "grp_telem": " ЗНАЧЕНИЯ С ДАТЧИКОВ (ТЕЛЕМЕТРИЯ) ",
        "tab_wire": "Схема подключения датчиков",
        "tab_code": "Код вычисления углов",
        "btn_copy_code": "Копировать код",
        "copied_msg": "Код скопирован в буфер обмена.",
        "about_title": "Об авторе программы",
        "about_prog": "Симулятор солнечных датчиков космических аппаратов",
        "about_author_lbl": "Автор:",
        "about_email_lbl": "Электронная почта:",
        "about_ver_lbl": "Версия программы:",
        "about_desc": (
            "Интерактивный инженерный симулятор 3D-геометрии, оптического тракта,\n"
            "электрических схем подключения и алгоритмов расчёта углов Солнца\n"
            "для 7 архитектур солнечных датчиков на НОО (до 800 км, САС 5 лет)."
        ),
        "btn_copy_mail": "Копировать E-mail",
        "btn_close": "Закрыть",
        "pdf_title": "Сохранить отчёт в PDF",
        "pdf_ok": "PDF-отчёт со схемами, расчётами и 3D-моделями успешно сохранён:\n",
        "pdf_err": "Ошибка при экспорте PDF:\n",
        "status_ready": f"Готово | Автор: {APP_AUTHOR} | {APP_EMAIL_1} | Версия {APP_VERSION}",
    },
    "EN": {
        "win_title": f"Spacecraft Sun Sensor Simulator — {APP_AUTHOR} (v{APP_VERSION})",
        "header_title": "SPACECRAFT SUN SENSOR SIMULATOR (LEO ≤ 800 km, 5-YEAR LIFETIME)",
        "sensor_lbl": "Sensor Architecture:",
        "btn_about": "About",
        "btn_lang": "Language: EN",
        "btn_theme_dark": "Theme: Dark",
        "btn_theme_light": "Theme: Light",
        "btn_pdf": "Export to PDF",
        "btn_schematic": "Circuit Schematic (E3)",
        "btn_specs": "Sensor Specs",
        "adc_lbl": "ADC:",
        "adc_spi": "SPI (ADS124S08)",
        "adc_i2c": "I²C (2× ADS122C04)",
        "adc_digital": "I²C (VEML4031 + ADS122C04)",
        "adc_digital_as7331": "I²C (AS7331-AQF 0x74..0x77 + ADS122C04)",
        "sch_win_title": "Electrical Circuit Schematic Generator (E3)",
        "specs_win_title": "Spacecraft Sun Sensor Technical Specifications (LEO <= 800 km)",
        "specs_tab_active": "Selected Sensor",
        "specs_tab_all": "Compare All 7",
        "specs_col_param": "Technical Parameter",
        "specs_col_value": "Specification / Value",
        "btn_exit": "Exit",
        "sensors": [
            "1. 4× OPR2101 — 4-Slit Differential Knife-Edge (Cross)",
            "2. 4× OPR2101 — 6-Pixel Centroid Redundant (Cross)",
            "3. 4× VEML4031 — 4-Sided Pyramid (45° Tilt, MSS)",
            "4. 1× Hamamatsu S5980 — 4-Quadrant PIN Photodiode (FSS)",
            "5. 1× FD-19KK — 4-Quadrant Hermetic TO-Can PIN (FSS)",
            "6. 1× TCD1254GFG — N-Slit Linear CCD Sensor (FSS)",
            "7. 4× AS7331-AQF — Anti-Albedo UV Pyramid (45°, MSS)",
        ],
        "grp_3d": " 3D SENSOR MODEL & SUN VECTOR VIEWPORT ",
        "cam_iso": "ISO",
        "cam_top": "TOP",
        "cam_side": "SIDE",
        "cam_lid": "BEZEL: ON",
        "cam_lid_off": "BEZEL: HIDDEN",
        "cam_reset": "RESET VIEW",
        "hud_hint": "LMB Drag: Orbit 3D | Wheel: Zoom",
        "grp_sun": " SUN POSITION & ORBITAL ENVIRONMENT CONTROLS ",
        "lbl_tx": "Sun Angle θX (°):",
        "lbl_ty": "Sun Angle θY (°):",
        "lbl_flux": "Solar Flux E (W/m²):",
        "lbl_temp": "Base Temp T (°C):",
        "btn_sweep": "ORBIT SWEEP",
        "btn_sweep_stop": "STOP SWEEP",
        "grp_calc": " COMPUTED ANGLES & ACCURACY ",
        "lbl_calc_x": "Computed θX:",
        "lbl_calc_y": "Computed θY:",
        "lbl_err": "Angular Error (ΔX, ΔY):",
        "lbl_norm": "Norm. Response (SX, SY):",
        "lbl_fov_status": "FOV Operating Zone:",
        "fov_ok": "IN LINEAR FOV",
        "fov_edge": "EDGE / NON-LINEAR",
        "fov_out": "OUT OF FOV",
        "grp_telem": " LIVE SENSOR READOUTS (TELEMETRY) ",
        "tab_wire": "Wiring & Interface Schematic",
        "tab_code": "Angle Calculation Code",
        "btn_copy_code": "Copy Code",
        "copied_msg": "Angle calculation code copied to clipboard.",
        "about_title": "About the Author",
        "about_prog": "Spacecraft Sun Sensor 3D & Telemetry Simulator",
        "about_author_lbl": "Author:",
        "about_email_lbl": "E-mail:",
        "about_ver_lbl": "Software Version:",
        "about_desc": (
            "Interactive engineering simulator of 3D mechanical geometry, optical\n"
            "apertures, electrical wiring schematics, and Sun angle algorithms for\n"
            "7 spacecraft sun sensor architectures (LEO <= 800 km, 5-year mission)."
        ),
        "btn_copy_mail": "Copy E-mail",
        "btn_close": "Close",
        "pdf_title": "Export Engineering Report to PDF",
        "pdf_ok": "PDF report with schematics, calculations and 3D models saved:\n",
        "pdf_err": "PDF export error:\n",
        "status_ready": f"Ready | Author: {APP_AUTHOR} | {APP_EMAIL_1} | Version {APP_VERSION}",
    },
}


# =============================================================================
# SENSOR PHYSICS & SIMULATION ENGINE (ALL 4 ARCHITECTURES)
# =============================================================================
def pt1000_resistance(temp_c):
    """
    Compute platinum RTD resistance (Ohms) at temperature `temp_c` (°C) using the
    IEC 60751 Callendar-Van Dusen polynomial (R0 = 1000 Ohm at 0 °C).
    The cubic term C is only active below 0 °C per the IEC standard.
    """
    R0 = 1000.0
    A = 3.9083e-3
    B = -5.775e-7
    C = -4.183e-12 if temp_c < 0.0 else 0.0
    return R0 * (1.0 + A * temp_c + B * temp_c**2 + C * (temp_c - 100.0) * temp_c**3)


def simulate_sensor(sensor_idx, tx_deg, ty_deg, flux_wm2, temp_c):
    """
    Evaluate the optical and electrical forward model for the selected sun sensor.

    Args:
        sensor_idx: Architecture index (0=4-Slit OPR2101, 1=6-Pixel OPR2101,
                    2=4-Sided VEML4031 Pyramid, 3=Hamamatsu S5980 Quad-PIN).
        tx_deg:     True Sun incidence angle along X axis in degrees.
        ty_deg:     True Sun incidence angle along Y axis in degrees.
        flux_wm2:   Incident solar irradiance in W/m^2 (AM0 nominal = 1361 W/m^2).
        temp_c:     Sensor mechanical baseplate temperature in degrees Celsius.

    Returns:
        Dictionary containing recovered angles (`tx_calc`, `ty_calc`), normalized
        axis responses (`sx`, `sy`), FOV operating zone (`OK`, `EDGE`, `OUT`),
        per-channel telemetry tuples, and projected optical spot offsets.
    """
    # Simulate primary and redundant (slightly offset) Pt1000 baseplate RTDs
    r_pt1 = pt1000_resistance(temp_c)
    r_pt2 = pt1000_resistance(temp_c + 0.15)

    # TT Electronics OPR2101 exact 6-element 2D photodiode cluster (Rev E 08/2021):
    # Package 7.24 (u) x 6.35 (v) x 1.47 mm; each die active area = 1.23 (u) x 0.72 (v) mm.
    # Staggered 1-2-2-1 layout: A top, F/B upper pair, E/C lower pair, D bottom.
    OPR_DIE_U = 1.23
    OPR_DIE_V = 0.72
    OPR_ELEMENTS = (
        ("A", "Elem A (+1.50)",  0.00,  1.50),
        ("F", "Elem F (+0.50L)", -0.75,  0.50),
        ("B", "Elem B (+0.50R)",  0.75,  0.50),
        ("E", "Elem E (-0.50L)", -0.75, -0.50),
        ("C", "Elem C (-0.50R)",  0.75, -0.50),
        ("D", "Elem D (-1.50)",  0.00, -1.50),
    )
    OPR_ROW_V = (1.50, 0.50, -0.50, -1.50)

    def overlap_1d(a0, a1, b0, b1):
        """Return 1D interval overlap length (mm) clamped to >= 0."""
        return max(0.0, min(a1, b1) - max(a0, b0))

    def opr_diff_offset_from_s(s_val):
        """Exact 3-segment piecewise-linear inverse of differential signal S across 1-2-2-1 cluster."""
        f = min(3.69, abs(s_val) * 3.69)
        if f <= 0.27:
            mag = f / 2.0
        elif f <= 2.19:
            mag = 0.135 + (f - 0.27) / 4.0
        else:
            mag = 0.615 + (f - 2.19) / 2.0
        return math.copysign(mag, s_val) if s_val != 0.0 else 0.0

    def opr_forward_centroid(d_val, slit_w):
        """Forward 4-row normalized centroid response v_raw(d) along the OPR2101 v-axis."""
        half_s = slit_w / 2.0
        half_v = OPR_DIE_V / 2.0
        num = 0.0
        den = 0.0
        for rv in OPR_ROW_V:
            ov = overlap_1d(rv - half_v, rv + half_v, d_val - half_s, d_val + half_s)
            num += rv * ov
            den += ov
        return num / den if den > 1e-9 else 0.0

    def opr_invert_centroid(v_raw, slit_w):
        """Monotonic bisection inverse recovering slit offset d (mm) from 4-row centroid v_raw."""
        max_d = 1.50 + OPR_DIE_V / 2.0 - slit_w / 2.0 + 0.36
        lo, hi = -max_d, max_d
        for _ in range(24):
            mid = 0.5 * (lo + hi)
            if opr_forward_centroid(mid, slit_w) < v_raw:
                lo = mid
            else:
                hi = mid
        return 0.5 * (lo + hi)

    # -------------------------------------------------------------------------
    # 0: 4x OPR2101 — 4-Slit Differential Knife-Edge (FSS-4xOPR2101-3D-A)
    #    All 6 staggered 1-2-2-1 dice (A..F) wired in parallel per chip.
    #    Knife-edge sweeps along the seamless 2.73 mm u-axis (zero dead gaps).
    # -------------------------------------------------------------------------
    if sensor_idx == 0:
        H_ap = 1.60      # mm
        U_half = 1.365   # half of 2.73 mm 1-2-2-1 cluster u-span (mm)
        W_s = 3.20       # knife-edge slit width (> 2.73 mm cluster width)
        L_s = 6.60       # slit length (> 3.72 mm 4-row height + cross-axis travel)
        fov_lin = math.degrees(math.atan(U_half / H_ap))  # 40.47 deg

        # Scale full-illumination photocurrent by AM0 irradiance ratio and Si thermal coeff (+0.08%/°C)
        I_full = 0.770 * (flux_wm2 / 1361.0) * (1.0 + 0.0008 * (temp_c - 20.0))
        I_die_full = I_full / 6.0
        die_area = OPR_DIE_U * OPR_DIE_V
        # Optical slit-image shift on the silicon plane: d = H_ap * tan(theta)
        dx = H_ap * math.tan(math.radians(tx_deg))
        dy = H_ap * math.tan(math.radians(ty_deg))

        def sum_cluster_current(u0, u1, v0, v1):
            """Integrate 2D sunlit overlap across all 6 staggered OPR2101 photodiode dice."""
            total = 0.0
            for _, _, eu, ev in OPR_ELEMENTS:
                ou = overlap_1d(eu - OPR_DIE_U / 2.0, eu + OPR_DIE_U / 2.0, u0, u1)
                ov = overlap_1d(ev - OPR_DIE_V / 2.0, ev + OPR_DIE_V / 2.0, v0, v1)
                total += I_die_full * ((ou * ov) / die_area)
            return total

        # X-axis pair at (+R, 0) & (-R, 0): u along X, v along Y
        I_xp = sum_cluster_current(dx - W_s, dx, dy - L_s / 2.0, dy + L_s / 2.0)
        I_xm = sum_cluster_current(dx, dx + W_s, dy - L_s / 2.0, dy + L_s / 2.0)
        # Y-axis pair at (0, +R) & (0, -R): u along Y, v along X
        I_yp = sum_cluster_current(dy - W_s, dy, dx - L_s / 2.0, dx + L_s / 2.0)
        I_ym = sum_cluster_current(dy, dy + W_s, dx - L_s / 2.0, dx + L_s / 2.0)

        # Ratiometric normalized signals cancel AM0 seasonal variation and radiation darkening
        sx = (I_xp - I_xm) / (I_xp + I_xm) if (I_xp + I_xm) > 1e-6 else 0.0
        sy = (I_yp - I_ym) / (I_yp + I_ym) if (I_yp + I_ym) > 1e-6 else 0.0

        # Exact 3-segment piecewise-linear inverse for the 1-2-2-1 cluster density profile
        dx_calc = opr_diff_offset_from_s(sx)
        dy_calc = opr_diff_offset_from_s(sy)
        tx_calc = math.degrees(math.atan(dx_calc / H_ap))
        ty_calc = math.degrees(math.atan(dy_calc / H_ap))

        max_ang = max(abs(tx_deg), abs(ty_deg))
        if (I_xp + I_xm) < 1e-4 or (I_yp + I_ym) < 1e-4:
            status = "OUT"
        elif max_ang <= fov_lin:
            status = "OK"
        else:
            status = "EDGE"

        # 16-bit ADC counts (TIA gain R_f = 3.3 kOhm -> 1.0 mA = 3.3 V = 65535)
        adc_scale = 65535.0
        channels = [
            ("I_X+ (OPR1)", f"{I_xp:.4f} mA", int(min(65535, I_xp * adc_scale)), I_xp / 0.85),
            ("I_X- (OPR2)", f"{I_xm:.4f} mA", int(min(65535, I_xm * adc_scale)), I_xm / 0.85),
            ("I_Y+ (OPR3)", f"{I_yp:.4f} mA", int(min(65535, I_yp * adc_scale)), I_yp / 0.85),
            ("I_Y- (OPR4)", f"{I_ym:.4f} mA", int(min(65535, I_ym * adc_scale)), I_ym / 0.85),
            ("Pt1000 (RTD)", f"{r_pt1:.2f} Ω", int(min(65535, (r_pt1 / 1600.0) * 65535)), (temp_c + 60.0) / 175.0),
        ]
        return {
            "tx_calc": tx_calc,
            "ty_calc": ty_calc,
            "sx": sx,
            "sy": sy,
            "status": status,
            "fov_limit": fov_lin,
            "channels": channels,
            "spot_dx": dx,
            "spot_dy": dy,
            "extra": {"I_xp": I_xp, "I_xm": I_xm, "I_yp": I_yp, "I_ym": I_ym, "r_pt1": r_pt1},
        }

    # -------------------------------------------------------------------------
    # 1: 4x OPR2101 — 6-Element 2D Cluster Centroid Redundant (FSS-4xOPR2101-3D-B)
    #    Slit 1.44 x 5.60 mm sweeps across the 4 staggered rows (A; F+B; E+C; D)
    #    at v = +1.50, +0.50, -0.50, -1.50 mm (1.00 mm pitch, 3.72 mm span).
    # -------------------------------------------------------------------------
    if sensor_idx == 1:
        H_ap = 1.60
        W_s = 1.44       # 2 * 0.72 mm eliminates inter-row dead zone
        L_s = 5.60       # covers 2.73 mm u-cluster across full cross-axis FOV
        span_v = 3.72
        fov_lin = math.degrees(math.atan(1.40 / H_ap))  # 41.19 deg

        # Per-die full-illumination current scaled by irradiance and temperature
        I_die_full = (0.770 / 6.0) * (flux_wm2 / 1361.0) * (1.0 + 0.0008 * (temp_c - 20.0))
        die_area = OPR_DIE_U * OPR_DIE_V

        # Slit projection center on silicon die plane (mm)
        dx = H_ap * math.tan(math.radians(tx_deg))
        dy = H_ap * math.tan(math.radians(ty_deg))

        # Compute microamp photocurrent for all 6 datasheet dice (A, F, B, E, C, D)
        px_uA, py_uA = [], []
        for _, _, eu, ev in OPR_ELEMENTS:
            # X chips at (0, +-R): v along +X, u along -Y (rigid 90 deg rotation)
            ov_x = overlap_1d(ev - OPR_DIE_V / 2.0, ev + OPR_DIE_V / 2.0, dx - W_s / 2.0, dx + W_s / 2.0)
            ou_x = overlap_1d(eu - OPR_DIE_U / 2.0, eu + OPR_DIE_U / 2.0, -dy - L_s / 2.0, -dy + L_s / 2.0)
            px_uA.append(I_die_full * ((ou_x * ov_x) / die_area) * 1000.0)

            # Y chips at (+-R, 0): u along +X, v along +Y
            ov_y = overlap_1d(ev - OPR_DIE_V / 2.0, ev + OPR_DIE_V / 2.0, dy - W_s / 2.0, dy + W_s / 2.0)
            ou_y = overlap_1d(eu - OPR_DIE_U / 2.0, eu + OPR_DIE_U / 2.0, dx - L_s / 2.0, dx + L_s / 2.0)
            py_uA.append(I_die_full * ((ou_y * ov_y) / die_area) * 1000.0)

        def row_centroid_and_invert(ch_uA):
            """Normalize 1-2-2-1 rows (R1=A, R2=(F+B)/2, R3=(E+C)/2, R4=D) and invert centroid."""
            r1 = ch_uA[0]
            r2 = 0.5 * (ch_uA[1] + ch_uA[2])
            r3 = 0.5 * (ch_uA[3] + ch_uA[4])
            r4 = ch_uA[5]
            s_tot = r1 + r2 + r3 + r4
            if s_tot <= 1e-4:
                return 0.0, 0.0
            v_raw = (1.50 * r1 + 0.50 * r2 - 0.50 * r3 - 1.50 * r4) / s_tot
            return s_tot, opr_invert_centroid(v_raw, W_s)

        sum_x, dx_c = row_centroid_and_invert(px_uA)
        sum_y, dy_c = row_centroid_and_invert(py_uA)

        tx_calc = math.degrees(math.atan(dx_c / H_ap))
        ty_calc = math.degrees(math.atan(dy_c / H_ap))

        max_ang = max(abs(tx_deg), abs(ty_deg))
        if sum_x < 1.0 or sum_y < 1.0:
            status = "OUT"
        elif max_ang <= fov_lin:
            status = "OK"
        else:
            status = "EDGE"

        channels = []
        for idx_p, (_, row_lbl, _, _) in enumerate(OPR_ELEMENTS):
            channels.append((
                f"{row_lbl} X/Y",
                f"{px_uA[idx_p]:5.1f}/{py_uA[idx_p]:5.1f} µA",
                int(min(65535, (px_uA[idx_p] / 150.0) * 65535)),
                max(px_uA[idx_p], py_uA[idx_p]) / 140.0,
            ))
        channels.append(("Pt1000_1 / 2", f"{r_pt1:.1f}/{r_pt2:.1f} Ω", int(min(65535, (r_pt1 / 1600.0) * 65535)), (temp_c + 60.0) / 175.0))

        return {
            "tx_calc": tx_calc,
            "ty_calc": ty_calc,
            "sx": dx_c / (span_v / 2.0),
            "sy": dy_c / (span_v / 2.0),
            "status": status,
            "fov_limit": fov_lin,
            "channels": channels,
            "spot_dx": dx,
            "spot_dy": dy,
            "extra": {"px_uA": px_uA, "py_uA": py_uA, "dx_c": dx_c, "dy_c": dy_c, "r_pt1": r_pt1},
        }

    # -------------------------------------------------------------------------
    # 2: 4x VEML4031X00/40311X00 — 4-Sided Pyramid (alpha = 45 deg)
    # -------------------------------------------------------------------------
    if sensor_idx == 2:
        # Pyramid face tilt alpha = 45 deg; ND 0.25 cerium glass transmission = 0.562
        alpha = math.radians(45.0)
        ca, sa = math.cos(alpha), math.sin(alpha)
        E_klx_0 = 134.0 * (flux_wm2 / 1361.0) * 0.562 * (1.0 + 0.0003 * (temp_c - 20.0))

        # Construct unit Sun direction vector in sensor body frame
        tx = math.radians(tx_deg)
        ty = math.radians(ty_deg)
        vx, vy, vz = math.tan(tx), math.tan(ty), 1.0
        norm = math.sqrt(vx * vx + vy * vy + vz * vz)
        sx_u, sy_u, sz_u = vx / norm, vy / norm, vz / norm

        # Cosine Lambertian incidence projection onto each of the 4 tilted pyramid faces
        c_xp = max(0.0,  sa * sx_u + ca * sz_u)
        c_xm = max(0.0, -sa * sx_u + ca * sz_u)
        c_yp = max(0.0,  sa * sy_u + ca * sz_u)
        c_ym = max(0.0, -sa * sy_u + ca * sz_u)

        E_xp = E_klx_0 * c_xp
        E_xm = E_klx_0 * c_xm
        E_yp = E_klx_0 * c_yp
        E_ym = E_klx_0 * c_ym

        # Opposite-face difference/sum ratio yields tan(alpha) * tan(theta)
        sx = (E_xp - E_xm) / (E_xp + E_xm) if (E_xp + E_xm) > 1e-4 else 0.0
        sy = (E_yp - E_ym) / (E_yp + E_ym) if (E_yp + E_ym) > 1e-4 else 0.0

        tx_calc = math.degrees(math.atan(sx / math.tan(alpha)))
        ty_calc = math.degrees(math.atan(sy / math.tan(alpha)))

        max_ang = max(abs(tx_deg), abs(ty_deg))
        if max_ang <= 45.0:
            status = "OK"
        elif max_ang <= 65.0:
            status = "EDGE"
        else:
            status = "OUT"

        channels = [
            ("E_X+ (0x29)", f"{E_xp:6.2f} klx", int(min(65535, (E_xp / 172.0) * 65535)), E_xp / 85.0),
            ("E_X- (0x10)", f"{E_xm:6.2f} klx", int(min(65535, (E_xm / 172.0) * 65535)), E_xm / 85.0),
            ("E_Y+ (0x29)", f"{E_yp:6.2f} klx", int(min(65535, (E_yp / 172.0) * 65535)), E_yp / 85.0),
            ("E_Y- (0x10)", f"{E_ym:6.2f} klx", int(min(65535, (E_ym / 172.0) * 65535)), E_ym / 85.0),
            ("Pt1000 (RTD)", f"{r_pt1:.2f} Ω", int(min(65535, (r_pt1 / 1600.0) * 65535)), (temp_c + 60.0) / 175.0),
        ]
        return {
            "tx_calc": tx_calc,
            "ty_calc": ty_calc,
            "sx": sx,
            "sy": sy,
            "status": status,
            "fov_limit": 45.0,
            "channels": channels,
            "spot_dx": 0.0,
            "spot_dy": 0.0,
            "extra": {"E_xp": E_xp, "E_xm": E_xm, "E_yp": E_yp, "E_ym": E_ym, "r_pt1": r_pt1},
        }

    # -------------------------------------------------------------------------
    # 3: 1x Hamamatsu S5980 — 4-Quadrant PIN Photodiode (FSS_2Axis_QuadPIN)
    # -------------------------------------------------------------------------
    if sensor_idx == 3:
        # Square pinhole aperture A_ap = 2.50 mm suspended H_ap = 2.00 mm above 5x5 mm die
        H_ap = 2.00
        A_ap = 2.50
        W_act = 5.00
        gap = 0.03
        fov_lin = math.degrees(math.atan((A_ap / 2.0) / H_ap))  # 32.01 deg

        # Uniform photocurrent density J (mA/mm^2) across the projected square light spot
        I_tot_0 = 0.900 * (flux_wm2 / 1361.0) * (1.0 + 0.0008 * (temp_c - 20.0))
        J = I_tot_0 / (A_ap * A_ap)

        dx = H_ap * math.tan(math.radians(tx_deg))
        dy = H_ap * math.tan(math.radians(ty_deg))

        sx0, sx1 = dx - A_ap / 2.0, dx + A_ap / 2.0
        sy0, sy1 = dy - A_ap / 2.0, dy + A_ap / 2.0

        def q_area(qx0, qx1, qy0, qy1):
            """Return rectangular overlap area (mm^2) between projected spot and a quadrant."""
            ox = max(0.0, min(qx1, sx1) - max(qx0, sx0))
            oy = max(0.0, min(qy1, sy1) - max(qy0, sy0))
            return ox * oy

        # Quadrant photocurrents: A=(-X,+Y), B=(+X,+Y), C=(+X,-Y), D=(-X,-Y)
        IA = J * q_area(-W_act / 2.0, -gap / 2.0,  gap / 2.0, W_act / 2.0)
        IB = J * q_area( gap / 2.0,  W_act / 2.0,  gap / 2.0, W_act / 2.0)
        IC = J * q_area( gap / 2.0,  W_act / 2.0, -W_act / 2.0, -gap / 2.0)
        ID = J * q_area(-W_act / 2.0, -gap / 2.0, -W_act / 2.0, -gap / 2.0)

        # Ratiometric quad-cell spot centroid (invariant to seasonal AM0 drift and TID)
        Isum = IA + IB + IC + ID
        X_norm = ((IB + IC) - (IA + ID)) / Isum if Isum > 1e-6 else 0.0
        Y_norm = ((IA + IB) - (IC + ID)) / Isum if Isum > 1e-6 else 0.0

        tx_calc = math.degrees(math.atan((X_norm * A_ap) / (2.0 * H_ap)))
        ty_calc = math.degrees(math.atan((Y_norm * A_ap) / (2.0 * H_ap)))

        max_ang = max(abs(tx_deg), abs(ty_deg))
        if Isum < 1e-4:
            status = "OUT"
        elif max_ang <= fov_lin:
            status = "OK"
        else:
            status = "EDGE"

        adc_scale = 65535.0
        channels = [
            ("Quad A (-X,+Y)", f"{IA:.4f} mA", int(min(65535, IA * adc_scale)), IA / 0.90),
            ("Quad B (+X,+Y)", f"{IB:.4f} mA", int(min(65535, IB * adc_scale)), IB / 0.90),
            ("Quad C (+X,-Y)", f"{IC:.4f} mA", int(min(65535, IC * adc_scale)), IC / 0.90),
            ("Quad D (-X,-Y)", f"{ID:.4f} mA", int(min(65535, ID * adc_scale)), ID / 0.90),
            ("Pt1000 (RTD)",   f"{r_pt1:.2f} Ω", int(min(65535, (r_pt1 / 1600.0) * 65535)), (temp_c + 60.0) / 175.0),
        ]
        return {
            "tx_calc": tx_calc,
            "ty_calc": ty_calc,
            "sx": X_norm,
            "sy": Y_norm,
            "status": status,
            "fov_limit": fov_lin,
            "channels": channels,
            "spot_dx": dx,
            "spot_dy": dy,
            "extra": {"IA": IA, "IB": IB, "IC": IC, "ID": ID, "r_pt1": r_pt1},
        }

    # -------------------------------------------------------------------------
    # 4: 1x ФД-19КК (гр. А/Б) — 4-Quadrant Hermetic TO-Can PIN (FSS_FD19KK)
    # -------------------------------------------------------------------------
    if sensor_idx == 4:
        # 4 quadrants 1.00 x 1.00 mm, dead gap 0.05 mm -> 2.05 x 2.05 mm active die.
        # Square pinhole A_ap = 1.00 x 1.00 mm at H_ap = 2.00 mm (1.50 recess + 0.50 gap).
        H_ap = 2.00
        A_ap = 1.00
        W_act = 2.05
        gap = 0.05
        A_eff = A_ap - gap  # 0.95 mm exact gap-compensated active span
        fov_lin = math.degrees(math.atan((A_eff / 2.0) / H_ap))  # 13.36 deg

        # AM0 photocurrent through 500-700 nm IR-cut bandpass + cerium glass onto 1x1 mm spot
        I_tot_0 = 0.360 * (flux_wm2 / 1361.0) * (1.0 + 0.0008 * (temp_c - 20.0))
        J = I_tot_0 / (A_ap * A_ap)

        dx = H_ap * math.tan(math.radians(tx_deg))
        dy = H_ap * math.tan(math.radians(ty_deg))

        sx0, sx1 = dx - A_ap / 2.0, dx + A_ap / 2.0
        sy0, sy1 = dy - A_ap / 2.0, dy + A_ap / 2.0

        def q_area_fd(qx0, qx1, qy0, qy1):
            ox = max(0.0, min(qx1, sx1) - max(qx0, sx0))
            oy = max(0.0, min(qy1, sy1) - max(qy0, sy0))
            return ox * oy

        # Quadrants matching FSS-FD19KK-3D.py: A=(-X,+Y), B=(+X,+Y), C=(+X,-Y), D=(-X,-Y)
        IA = J * q_area_fd(-W_act / 2.0, -gap / 2.0,  gap / 2.0, W_act / 2.0)
        IB = J * q_area_fd( gap / 2.0,  W_act / 2.0,  gap / 2.0, W_act / 2.0)
        IC = J * q_area_fd( gap / 2.0,  W_act / 2.0, -W_act / 2.0, -gap / 2.0)
        ID = J * q_area_fd(-W_act / 2.0, -gap / 2.0, -W_act / 2.0, -gap / 2.0)

        Isum = IA + IB + IC + ID
        X_norm = ((IB + IC) - (IA + ID)) / Isum if Isum > 1e-6 else 0.0
        Y_norm = ((IA + IB) - (IC + ID)) / Isum if Isum > 1e-6 else 0.0

        # Exact dead-gap compensated ratiometric inverse: dx = X_norm * (A_ap - gap) / 2
        tx_calc = math.degrees(math.atan((X_norm * A_eff) / (2.0 * H_ap)))
        ty_calc = math.degrees(math.atan((Y_norm * A_eff) / (2.0 * H_ap)))

        max_ang = max(abs(tx_deg), abs(ty_deg))
        if Isum < 1e-4:
            status = "OUT"
        elif max_ang <= fov_lin:
            status = "OK"
        else:
            status = "EDGE"

        # TIA Rf = 8.2 kOhm -> 0.40 mA = 3.28 V -> 16-bit full scale
        adc_scale = 65535.0 / 0.40
        channels = [
            ("Quad A (-X,+Y)", f"{IA:.4f} mA", int(min(65535, IA * adc_scale)), IA / 0.36),
            ("Quad B (+X,+Y)", f"{IB:.4f} mA", int(min(65535, IB * adc_scale)), IB / 0.36),
            ("Quad C (+X,-Y)", f"{IC:.4f} mA", int(min(65535, IC * adc_scale)), IC / 0.36),
            ("Quad D (-X,-Y)", f"{ID:.4f} mA", int(min(65535, ID * adc_scale)), ID / 0.36),
            ("Pt1000 (≤+60°C)", f"{r_pt1:.2f} Ω", int(min(65535, (r_pt1 / 1600.0) * 65535)), (temp_c + 60.0) / 175.0),
        ]
        return {
            "tx_calc": tx_calc,
            "ty_calc": ty_calc,
            "sx": X_norm,
            "sy": Y_norm,
            "status": status,
            "fov_limit": fov_lin,
            "channels": channels,
            "spot_dx": dx,
            "spot_dy": dy,
            "extra": {"IA": IA, "IB": IB, "IC": IC, "ID": ID, "r_pt1": r_pt1},
        }

    # -------------------------------------------------------------------------
    # 5: 1x Toshiba TCD1254GFG — N-Slit 2-Axis Linear CCD FSS (FSS-TCD1254GFG-3D)
    # -------------------------------------------------------------------------
    if sensor_idx == 5:
        H_ap = 4.50
        D0 = 3.20
        pitch_mm = 0.00525
        n_pix = 2500
        half_len = (n_pix * pitch_mm) / 2.0  # 6.5625 mm
        fov_x = math.degrees(math.atan((half_len - D0 - 0.45) / H_ap))  # 32.91 deg
        fov_y = math.degrees(math.atan((D0 - 0.45) / H_ap))             # 31.43 deg
        fov_lin = min(fov_x, fov_y)

        dx = H_ap * math.tan(math.radians(tx_deg))
        dy = H_ap * math.tan(math.radians(ty_deg))

        x1_true = dx - D0
        x2_true = dx - dy
        x3_true = dx + D0

        in_x1 = abs(x1_true) <= half_len and abs(dy) <= 3.3
        in_x3 = abs(x3_true) <= half_len and abs(dy) <= 3.3
        in_x2 = abs(x2_true) <= half_len and abs(dy) <= 2.9 and abs(dy) < D0 - 0.35
        all_visible = in_x1 and in_x2 and in_x3

        x1 = max(-half_len, min(half_len, x1_true))
        x2 = max(-half_len, min(half_len, x2_true))
        x3 = max(-half_len, min(half_len, x3_true))

        px1 = n_pix / 2.0 + x1 / pitch_mm
        px2 = n_pix / 2.0 + x2 / pitch_mm
        px3 = n_pix / 2.0 + x3 / pitch_mm

        dx_calc = 0.5 * (x1 + x3)
        dy_calc = dx_calc - x2
        tx_calc = math.degrees(math.atan(dx_calc / H_ap))
        ty_calc = math.degrees(math.atan(dy_calc / H_ap))

        cos_inc = 1.0 / math.sqrt(1.0 + math.tan(math.radians(tx_deg)) ** 2 + math.tan(math.radians(ty_deg)) ** 2)
        if all_visible:
            v_peak_mv = min(1000.0, max(0.0, 780.0 * (flux_wm2 / 1361.0) * cos_inc * (1.0 - 0.0004 * (temp_c - 20.0))))
        else:
            v_peak_mv = min(1000.0, max(0.0, 420.0 * (flux_wm2 / 1361.0) * cos_inc))

        max_ang = max(abs(tx_deg), abs(ty_deg))
        if not all_visible:
            status = "OUT"
        elif max_ang > 27.5:
            status = "EDGE"
        else:
            status = "OK"

        sx_norm = max(-1.0, min(1.0, dx_calc / (half_len - D0 - 0.45)))
        sy_norm = max(-1.0, min(1.0, dy_calc / (D0 - 0.45)))

        channels = [
            ("Peak 1 (L-Slit)", f"{px1:.1f} px ({x1:+.2f} mm)", int(min(65535, max(0, (px1 / n_pix) * 65535))), max(0.0, min(1.0, px1 / n_pix))),
            ("Peak 2 (45° Diag)", f"{px2:.1f} px ({x2:+.2f} mm)", int(min(65535, max(0, (px2 / n_pix) * 65535))), max(0.0, min(1.0, px2 / n_pix))),
            ("Peak 3 (R-Slit)", f"{px3:.1f} px ({x3:+.2f} mm)", int(min(65535, max(0, (px3 / n_pix) * 65535))), max(0.0, min(1.0, px3 / n_pix))),
            ("CCD OS Peak (V_sig)", f"{v_peak_mv:.1f} mV", int(min(65535, (v_peak_mv / 1000.0) * 65535)), v_peak_mv / 1000.0),
            ("Pt1000 (≤+60°C)", f"{r_pt1:.2f} Ω", int(min(65535, (r_pt1 / 1600.0) * 65535)), (temp_c + 60.0) / 175.0),
        ]
        return {
            "tx_calc": tx_calc,
            "ty_calc": ty_calc,
            "sx": sx_norm,
            "sy": sy_norm,
            "status": status,
            "fov_limit": fov_lin,
            "channels": channels,
            "spot_dx": dx,
            "spot_dy": dy,
            "extra": {"px1": px1, "px2": px2, "px3": px3, "v_peak_mv": v_peak_mv, "r_pt1": r_pt1},
        }

    # -------------------------------------------------------------------------
    # 6: 4x ams OSRAM AS7331-AQF — Anti-Albedo UV 4-Sided Pyramid (45 deg, MSS)
    # -------------------------------------------------------------------------
    alpha_uv = math.radians(45.0)
    ca_uv, sa_uv = math.cos(alpha_uv), math.sin(alpha_uv)
    # AM0 UVC (240-280 nm) solar flux ~720 uW/cm2 through KU-1 UV fused silica (T=0.92, NO Cerium)
    E_uvc0 = 720.0 * (flux_wm2 / 1361.0) * 0.92 * (1.0 + 0.0002 * (temp_c - 20.0))

    vx_uv = math.tan(math.radians(tx_deg))
    vy_uv = math.tan(math.radians(ty_deg))
    vz_uv = 1.0
    norm_uv = math.sqrt(vx_uv * vx_uv + vy_uv * vy_uv + vz_uv * vz_uv)
    sx_uv, sy_uv, sz_uv = vx_uv / norm_uv, vy_uv / norm_uv, vz_uv / norm_uv

    uvc_xp = E_uvc0 * max(0.0, sa_uv * sx_uv + ca_uv * sz_uv)
    uvc_xm = E_uvc0 * max(0.0, -sa_uv * sx_uv + ca_uv * sz_uv)
    uvc_yp = E_uvc0 * max(0.0, sa_uv * sy_uv + ca_uv * sz_uv)
    uvc_ym = E_uvc0 * max(0.0, -sa_uv * sy_uv + ca_uv * sz_uv)

    sx = (uvc_xp - uvc_xm) / (uvc_xp + uvc_xm) if (uvc_xp + uvc_xm) > 1e-4 else 0.0
    sy = (uvc_yp - uvc_ym) / (uvc_yp + uvc_ym) if (uvc_yp + uvc_ym) > 1e-4 else 0.0

    tx_calc = math.degrees(math.atan(sx / math.tan(alpha_uv)))
    ty_calc = math.degrees(math.atan(sy / math.tan(alpha_uv)))

    max_ang_uv = max(abs(tx_deg), abs(ty_deg))
    if max_ang_uv <= 40.0:
        status = "OK"
    elif max_ang_uv <= 65.0:
        status = "EDGE"
    else:
        status = "OUT"

    # AS7331-AQF datasheet: Re_UVC(GAIN=1x, T=64ms) = 0.388 cts/(uW/cm2) -> GAIN=128x = 49.664
    re_uvc_128 = 0.388 * 128.0
    channels = [
        ("UVC_X+ (0x74)", f"{uvc_xp:.1f} µW/cm²", int(min(65535, uvc_xp * re_uvc_128)), uvc_xp / 720.0),
        ("UVC_X- (0x76)", f"{uvc_xm:.1f} µW/cm²", int(min(65535, uvc_xm * re_uvc_128)), uvc_xm / 720.0),
        ("UVC_Y+ (0x75)", f"{uvc_yp:.1f} µW/cm²", int(min(65535, uvc_yp * re_uvc_128)), uvc_yp / 720.0),
        ("UVC_Y- (0x77)", f"{uvc_ym:.1f} µW/cm²", int(min(65535, uvc_ym * re_uvc_128)), uvc_ym / 720.0),
        ("Pt1000 (RTD)", f"{r_pt1:.2f} Ω", int(min(65535, (r_pt1 / 1600.0) * 65535)), (temp_c + 60.0) / 175.0),
    ]
    return {
        "tx_calc": tx_calc,
        "ty_calc": ty_calc,
        "sx": sx,
        "sy": sy,
        "status": status,
        "fov_limit": 45.0,
        "channels": channels,
        "spot_dx": 0.0,
        "spot_dy": 0.0,
        "extra": {"uvc_xp": uvc_xp, "uvc_xm": uvc_xm, "uvc_yp": uvc_yp, "uvc_ym": uvc_ym, "r_pt1": r_pt1},
    }


# =============================================================================
# ANGLE CALCULATION SOURCE CODE LISTINGS (C / PYTHON) FOR ALL 7 SENSORS
# =============================================================================
CODE_LISTINGS = {
    0: """// =========================================================================
// 1. 4x OPR2101 — 4-Slit Differential Knife-Edge Sun Sensor (FSS)
//    OPR2101 6-element 1-2-2-1 2D cluster (A; F+B; E+C; D), 2.73 mm u-span
//    Slits 3.20 x 6.60 mm at H_ap = 1.60 mm (linear FOV +-40.5 deg)
// =========================================================================
#include <math.h>

#define H_AP_MM        1.60f   // Vacuum distance from Si die to chrome mask
#define RAD_TO_DEG     57.2957795f

typedef struct {
    float theta_x_deg;
    float theta_y_deg;
    int   valid;
} SunAngles_t;

// Exact 3-segment piecewise-linear inverse of differential S across 1-2-2-1 cluster
static float opr2101_offset_from_S(float S)
{
    float f = fabsf(S) * 3.69f;
    if (f > 3.69f) f = 3.69f;
    float mag;
    if (f <= 0.27f) {
        mag = f / 2.0f;                      // |u| in [0.000, 0.135] (2 dice: A,D)
    } else if (f <= 2.19f) {
        mag = 0.135f + (f - 0.27f) / 4.0f;   // |u| in [0.135, 0.615] (4 dice: A,D + F,E or B,C)
    } else {
        mag = 0.615f + (f - 2.19f) / 2.0f;   // |u| in [0.615, 1.365] (2 dice: F,E or B,C)
    }
    return (S < 0.0f) ? -mag : mag;
}

SunAngles_t ComputeSunAngles_4SlitDiff(float I_xp, float I_xm,
                                       float I_yp, float I_ym)
{
    SunAngles_t out = {0.0f, 0.0f, 0};
    float sum_x = I_xp + I_xm;
    float sum_y = I_yp + I_ym;

    if (sum_x < 1e-4f || sum_y < 1e-4f) {
        return out; // Sun outside FOV or eclipse
    }

    // Normalized differential signals (cancels AM0 & TID drift)
    float S_x = (I_xp - I_xm) / sum_x;
    float S_y = (I_yp - I_ym) / sum_y;

    // Exact piecewise-linear inverse for 1-2-2-1 OPR2101 cluster (+-40.5 deg)
    out.theta_x_deg = atanf(opr2101_offset_from_S(S_x) / H_AP_MM) * RAD_TO_DEG;
    out.theta_y_deg = atanf(opr2101_offset_from_S(S_y) / H_AP_MM) * RAD_TO_DEG;
    out.valid = 1;
    return out;
}
""",
    1: """# =========================================================================
# 2. 4x OPR2101 — 6-Element 2D Cluster Centroid Redundant Sun Sensor (FSS)
#    OPR2101 1-2-2-1 cluster: rows at v = +1.50 (A), +0.50 (F,B), -0.50 (E,C), -1.50 (D)
#    Slit 1.44 x 5.60 mm at H_ap = 1.60 mm (FOV +-41.2 deg, 2x redundant)
# =========================================================================
import math

H_AP_MM = 1.60
SLIT_W_MM = 1.44
DIE_V_MM = 0.72
ROW_V_MM = (1.50, 0.50, -0.50, -1.50)

def _invert_row_centroid(v_raw):
    # Remove 0.28 mm inter-row gap S-curve via monotonic 1D model inversion
    lo, hi = -1.50, 1.50
    for _ in range(24):
        mid = 0.5 * (lo + hi)
        num = den = 0.0
        for rv in ROW_V_MM:
            ov = max(0.0, min(rv + DIE_V_MM / 2, mid + SLIT_W_MM / 2)
                        - max(rv - DIE_V_MM / 2, mid - SLIT_W_MM / 2))
            num += rv * ov
            den += ov
        if (num / den if den > 1e-9 else 0.0) < v_raw:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)

def _cluster_offset(elem_AFBE_CD):
    # Row-normalize 1-2-2-1 cluster: R1=A, R2=(F+B)/2, R3=(E+C)/2, R4=D
    r1 = elem_AFBE_CD[0]
    r2 = 0.5 * (elem_AFBE_CD[1] + elem_AFBE_CD[2])
    r3 = 0.5 * (elem_AFBE_CD[3] + elem_AFBE_CD[4])
    r4 = elem_AFBE_CD[5]
    s = r1 + r2 + r3 + r4
    if s < 1e-3:
        return None
    v_raw = (1.50 * r1 + 0.50 * r2 - 0.50 * r3 - 1.50 * r4) / s
    return _invert_row_centroid(v_raw)

def compute_sun_angles_centroid(px_pri, py_pri, px_red=None, py_red=None):
    # Compute 2-axis Sun angles from 6-element (A,F,B,E,C,D) OPR2101 clusters
    dx = _cluster_offset(px_pri)
    dy = _cluster_offset(py_pri)
    if dx is None or dy is None:
        return None, None, False

    theta_x = math.degrees(math.atan(dx / H_AP_MM))
    theta_y = math.degrees(math.atan(dy / H_AP_MM))

    # Optional hot-redundancy fusion with backup X_RED, Y_RED OPR2101 chips
    if px_red is not None:
        dx_r = _cluster_offset(px_red)
        if dx_r is not None:
            theta_x = 0.5 * (theta_x + math.degrees(math.atan(dx_r / H_AP_MM)))
    if py_red is not None:
        dy_r = _cluster_offset(py_red)
        if dy_r is not None:
            theta_y = 0.5 * (theta_y + math.degrees(math.atan(dy_r / H_AP_MM)))

    return theta_x, theta_y, True
""",
    2: """// =========================================================================
// 3. 4x VEML4031X00/40311X00 — 4-Sided Pyramid Medium Sun Sensor (MSS)
//    Pyramid face tilt alpha = 45.0 deg: (E+ - E-) / (E+ + E-) = tan(alpha)*tan(theta)
// =========================================================================
#include <math.h>

#define PYRAMID_TILT_DEG  45.0f
#define TAN_ALPHA         1.0000000f  // tan(45 deg) = 1.0
#define RAD_TO_DEG        57.2957795f

typedef struct {
    float theta_x_deg;
    float theta_y_deg;
    int   dual_fov_valid;
} PyramidAngles_t;

PyramidAngles_t ComputeSunAngles_Pyramid(float E_xp, float E_xm,
                                         float E_yp, float E_ym)
{
    PyramidAngles_t out = {0.0f, 0.0f, 0};
    float sum_x = E_xp + E_xm;
    float sum_y = E_yp + E_ym;

    if (sum_x < 0.5f || sum_y < 0.5f) {
        return out;
    }

    // Trigonometric ratio cancels cos(theta) and uniform irradiance drift
    float S_x = (E_xp - E_xm) / sum_x;
    float S_y = (E_yp - E_ym) / sum_y;

    out.theta_x_deg = atanf(S_x / TAN_ALPHA) * RAD_TO_DEG;
    out.theta_y_deg = atanf(S_y / TAN_ALPHA) * RAD_TO_DEG;
    out.dual_fov_valid = (E_xp > 0.5f && E_xm > 0.5f && E_yp > 0.5f && E_ym > 0.5f);
    return out;
}
""",
    3: """// =========================================================================
// 4. 1x Hamamatsu S5980 — 4-Quadrant PIN Photodiode Fine Sun Sensor (FSS)
//    Square pinhole A_ap = 2.50 x 2.50 mm at H_ap = 2.00 mm (linear FOV +-32 deg)
// =========================================================================
#include <math.h>

#define H_AP_MM    2.00f   // Pinhole height above 4-quadrant Si die
#define A_AP_MM    2.50f   // Square aperture side
#define RAD_TO_DEG 57.2957795f

// Quadrant layout: A=(-X,+Y), B=(+X,+Y), C=(+X,-Y), D=(-X,-Y)
void ComputeSunAngles_QuadPIN(float IA, float IB, float IC, float ID,
                              float *theta_x_deg, float *theta_y_deg)
{
    float I_total = IA + IB + IC + ID;
    if (I_total < 1e-4f) {
        *theta_x_deg = 0.0f;
        *theta_y_deg = 0.0f;
        return;
    }

    // Ratiometric spot displacement (invariant to TID & seasonal AM0 +-3.3%)
    float X_norm = ((IB + IC) - (IA + ID)) / I_total;
    float Y_norm = ((IA + IB) - (IC + ID)) / I_total;

    *theta_x_deg = atanf((X_norm * A_AP_MM) / (2.0f * H_AP_MM)) * RAD_TO_DEG;
    *theta_y_deg = atanf((Y_norm * A_AP_MM) / (2.0f * H_AP_MM)) * RAD_TO_DEG;
}
""",
    4: """// =========================================================================
// 5. 1x ФД-19КК (гр. А/Б) — 4-Quadrant Hermetic TO-Can Fine Sun Sensor (FSS)
//    4x (1.00 x 1.00 mm) quadrants, 0.05 mm gap (2.05 x 2.05 mm active die)
//    Square pinhole A_ap = 1.00 x 1.00 mm at H_ap = 2.00 mm (FOV +-13.4 deg)
// =========================================================================
#include <math.h>

#define H_AP_MM      2.00f   // 1.50 mm die recess + 0.50 mm air gap to mask
#define A_AP_MM      1.00f   // Square quartz-chrome aperture side
#define QUAD_GAP_MM  0.05f   // Inter-quadrant dead gap of FD-19KK
#define A_EFF_MM     (A_AP_MM - QUAD_GAP_MM) // 0.95 mm gap-compensated span
#define RAD_TO_DEG   57.2957795f

// Quadrant layout (FSS-FD19KK-3D): A=(-X,+Y), B=(+X,+Y), C=(+X,-Y), D=(-X,-Y)
void ComputeSunAngles_FD19KK(float IA, float IB, float IC, float ID,
                             float *theta_x_deg, float *theta_y_deg)
{
    float I_total = IA + IB + IC + ID;
    if (I_total < 1e-4f) {
        *theta_x_deg = 0.0f;
        *theta_y_deg = 0.0f;
        return;
    }

    // Ratiometric spot displacement (invariant to AM0 flux & radiation drift)
    float X_norm = ((IB + IC) - (IA + ID)) / I_total;
    float Y_norm = ((IA + IB) - (IC + ID)) / I_total;

    // Exact dead-gap compensated projection (16-bit resolution ~0.79 arcsec)
    *theta_x_deg = atanf((X_norm * A_EFF_MM) / (2.0f * H_AP_MM)) * RAD_TO_DEG;
    *theta_y_deg = atanf((Y_norm * A_EFF_MM) / (2.0f * H_AP_MM)) * RAD_TO_DEG;
}
""",
    5: """// =========================================================================
// 6. 1x Toshiba TCD1254GFG — N-Slit 2-Axis Linear CCD Fine Sun Sensor (FSS)
//    2500 effective pixels (pitch 5.25 um, L_act = 13.125 mm)
//    Chrome N-slit mask at H_ap = 4.50 mm: L(-3.20), 45-deg Diag, R(+3.20)
//    Balanced 2-axis FOV: +-32.9 deg (X) x +-31.4 deg (Y), ~12 arcsec (0.05 px)
// =========================================================================
#include <math.h>
#include <stdint.h>

#define H_AP_MM      4.50f      // Distance from chrome N-slit mask to CCD Si
#define PIX_PITCH_MM 0.00525f   // 5.25 um horizontal pixel pitch
#define PIX_CENTER   1250.0f    // Optical center pixel index
#define RAD_TO_DEG   57.2957795f

// Compute sub-pixel centroid around peak index k_peak (window +-12 px)
static float SubPixelCentroid(const uint16_t *line, int k_peak, uint16_t dark) {
    float num = 0.0f, den = 0.0f;
    for (int k = k_peak - 12; k <= k_peak + 12; k++) {
        if (k < 0 || k >= 2500) continue;
        // TCD1254GFG OS is negative-going relative to dark reference
        float sig = (dark > line[k]) ? (float)(dark - line[k]) : 0.0f;
        if (sig > 120.0f) {
            num += (float)k * sig;
            den += sig;
        }
    }
    return (den > 1.0f) ? (num / den) : (float)k_peak;
}

// Recover 2-axis Sun angles from the 3 ordered N-slit peaks (px1 < px2 < px3)
void ComputeSunAngles_TCD1254GFG(float px1, float px2, float px3,
                                 float *theta_x_deg, float *theta_y_deg)
{
    float x1_mm = (px1 - PIX_CENTER) * PIX_PITCH_MM; // Left vertical slit
    float x2_mm = (px2 - PIX_CENTER) * PIX_PITCH_MM; // 45-deg diagonal slit
    float x3_mm = (px3 - PIX_CENTER) * PIX_PITCH_MM; // Right vertical slit

    // Midpoint of outer vertical slits gives dx; diagonal offset gives dy
    float dx_mm = 0.5f * (x1_mm + x3_mm);
    float dy_mm = dx_mm - x2_mm;

    *theta_x_deg = atanf(dx_mm / H_AP_MM) * RAD_TO_DEG;
    *theta_y_deg = atanf(dy_mm / H_AP_MM) * RAD_TO_DEG;
}
""",
    6: """// =========================================================================
// 7. 4x ams OSRAM AS7331-AQF — Anti-Albedo UV 4-Sided Pyramid (45 deg, MSS)
//    Single-bus I2C (0x74 +X, 0x75 +Y, 0x76 -X, 0x77 -Y), zero I2C MUX
//    Synthetic UV Fused Silica KU-1/JGS1 windows (NO Cerium! UVC 240-280 nm)
//    Zero LEO Earth albedo error thanks to stratospheric ozone UVC absorption
// =========================================================================
#include <math.h>
#include <stdint.h>

#define PYRAMID_TAN_ALPHA  1.000000f  // tan(45.0 deg) = 1.0
#define RAD_TO_DEG         57.2957795f

// MRES3 (UVC 240-280 nm) 16-bit counts read over single I2C bus (400 kHz)
// +X: 0x74, +Y: 0x75, -X: 0x76, -Y: 0x77 (GAIN=128x, T_CONV=64 ms)
void ComputeSunAngles_4xAS7331_UVC(uint16_t uvc_xp, uint16_t uvc_xm,
                                  uint16_t uvc_yp, uint16_t uvc_ym,
                                  float *theta_x_deg, float *theta_y_deg)
{
    float sum_x = (float)uvc_xp + (float)uvc_xm;
    float sum_y = (float)uvc_yp + (float)uvc_ym;

    // Ratiometric UVC response cancels AM0 flux & UV aging equally on all faces
    float sx = (sum_x > 10.0f) ? (((float)uvc_xp - (float)uvc_xm) / sum_x) : 0.0f;
    float sy = (sum_y > 10.0f) ? (((float)uvc_yp - (float)uvc_ym) / sum_y) : 0.0f;

    *theta_x_deg = atanf(sx / PYRAMID_TAN_ALPHA) * RAD_TO_DEG;
    *theta_y_deg = atanf(sy / PYRAMID_TAN_ALPHA) * RAD_TO_DEG;
}
""",
}


# =============================================================================
# BUILT-IN ZERO-DEPENDENCY VECTOR PDF GENERATOR (WITH TRUETYPE UNICODE FONT)
# =============================================================================
def _find_system_ttf():
    """Search common Windows and Linux paths for a Unicode TrueType font for PDF embedding."""
    candidates = [
        r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\tahoma.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for path in candidates:
        if os.path.isfile(path):
            return path
    return None


class VectorUnicodePDF:
    """
    Pure-Python PDF 1.4 writer with embedded TrueType Cyrillic/Latin font (CIDFontType2
    + Identity-H CMap + ToUnicode table) and vector graphics primitives (rectangles,
    lines, polygons, cubic-Bezier circles). Requires zero external PDF libraries.
    """

    def __init__(self, ttf_path, page_w=595.28, page_h=841.89):
        self.page_w = page_w  # A4 width in PostScript points (210 mm)
        self.page_h = page_h  # A4 height in PostScript points (297 mm)
        self.pages = []
        self._cur = []
        # Pre-seed ASCII and common engineering symbols so ToUnicode map is always populated
        self.used_chars = set(
            " !\"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~°±×ΔΣθμπΩµ≤≥—–"
        )
        with open(ttf_path, "rb") as f:
            self.ttf_data = f.read()
        self._parse_ttf()

    def _parse_ttf(self):
        """Parse TrueType directory tables (head, hhea, maxp, hmtx, cmap Format 4) to map Unicode code points to glyph IDs and widths."""
        data = self.ttf_data
        num_tables = struct.unpack(">H", data[4:6])[0]
        tables = {}
        for i in range(num_tables):
            off = 12 + i * 16
            tag = data[off : off + 4].decode("latin1")
            t_off, t_len = struct.unpack(">II", data[off + 8 : off + 16])
            tables[tag] = (t_off, t_len)

        h_off = tables["head"][0]
        self.units_per_em = struct.unpack(">H", data[h_off + 18 : h_off + 20])[0]
        self.bbox = struct.unpack(">hhhh", data[h_off + 36 : h_off + 44])

        hh_off = tables["hhea"][0]
        self.ascent, self.descent = struct.unpack(">hh", data[hh_off + 4 : hh_off + 8])
        self.num_hmetrics = struct.unpack(">H", data[hh_off + 34 : hh_off + 36])[0]

        m_off = tables["maxp"][0]
        self.num_glyphs = struct.unpack(">H", data[m_off + 4 : m_off + 6])[0]

        hm_off = tables["hmtx"][0]
        self.adv_widths = []
        last_aw = 500
        for i in range(self.num_glyphs):
            if i < self.num_hmetrics:
                last_aw = struct.unpack(">H", data[hm_off + i * 4 : hm_off + i * 4 + 2])[0]
            self.adv_widths.append(last_aw)

        c_off = tables["cmap"][0]
        num_sub = struct.unpack(">H", data[c_off + 2 : c_off + 4])[0]
        sub_off = None
        for i in range(num_sub):
            plat, enc, s_off = struct.unpack(">HHI", data[c_off + 4 + i * 8 : c_off + 12 + i * 8])
            if (plat == 3 and enc == 1) or plat == 0:
                sub_off = c_off + s_off
                if plat == 3 and enc == 1:
                    break
        self.char_to_gid = {}
        fmt = struct.unpack(">H", data[sub_off : sub_off + 2])[0]
        if fmt == 4:
            seg_count = struct.unpack(">H", data[sub_off + 6 : sub_off + 8])[0] // 2
            end_codes = struct.unpack(f">{seg_count}H", data[sub_off + 14 : sub_off + 14 + seg_count * 2])
            start_off = sub_off + 16 + seg_count * 2
            start_codes = struct.unpack(f">{seg_count}H", data[start_off : start_off + seg_count * 2])
            delta_off = start_off + seg_count * 2
            id_deltas = struct.unpack(f">{seg_count}h", data[delta_off : delta_off + seg_count * 2])
            range_off_base = delta_off + seg_count * 2
            id_range_offsets = struct.unpack(
                f">{seg_count}H", data[range_off_base : range_off_base + seg_count * 2]
            )
            for seg in range(seg_count):
                sc, ec, delta, ro = start_codes[seg], end_codes[seg], id_deltas[seg], id_range_offsets[seg]
                if sc == 0xFFFF:
                    continue
                for cp in range(sc, ec + 1):
                    if ro == 0:
                        gid = (cp + delta) & 0xFFFF
                    else:
                        idx_off = range_off_base + seg * 2 + ro + (cp - sc) * 2
                        gid = struct.unpack(">H", data[idx_off : idx_off + 2])[0]
                        if gid != 0:
                            gid = (gid + delta) & 0xFFFF
                    if gid != 0:
                        self.char_to_gid[cp] = gid

    def new_page(self):
        if self._cur:
            self.pages.append("\n".join(self._cur))
        self._cur = []
        # Paint solid pure black (#000000) full-page background on every PDF sheet
        self.fill_rgb(0.0, 0.0, 0.0)
        self.rect(0.0, 0.0, self.page_w, self.page_h, fill=True, stroke=False)

    def save_state(self):
        self._cur.append("q")

    def restore_state(self):
        self._cur.append("Q")

    def clip_rect(self, x, y_top, w, h):
        y_bot = self._py(y_top + h)
        self._cur.append(f"{x:.2f} {y_bot:.2f} {w:.2f} {h:.2f} re W n")

    def measure_text(self, txt, size=9.5):
        total = 0.0
        scale = size / float(self.units_per_em)
        for ch in txt:
            gid = self.char_to_gid.get(ord(ch), 0)
            aw = self.adv_widths[gid] if gid < len(self.adv_widths) else 500
            total += aw * scale
        return total

    def wrap_text(self, txt, max_w, size=9.0):
        words = txt.split(" ")
        lines = []
        cur = ""
        for w in words:
            cand = (cur + " " + w) if cur else w
            if cur and self.measure_text(cand, size) > max_w:
                lines.append(cur)
                cur = w
            else:
                cur = cand
        if cur:
            lines.append(cur)
        return lines if lines else [""]

    def _py(self, y_top):
        return self.page_h - y_top

    def fill_rgb(self, r, g, b):
        self._cur.append(f"{r:.3f} {g:.3f} {b:.3f} rg")

    def stroke_rgb(self, r, g, b):
        self._cur.append(f"{r:.3f} {g:.3f} {b:.3f} RG")

    def line_w(self, w):
        self._cur.append(f"{w:.2f} w")

    def rect(self, x, y_top, w, h, fill=False, stroke=True):
        y_bot = self._py(y_top + h)
        op = "B" if (fill and stroke) else ("f" if fill else "S")
        self._cur.append(f"{x:.2f} {y_bot:.2f} {w:.2f} {h:.2f} re {op}")

    def line(self, x1, y1_top, x2, y2_top):
        self._cur.append(f"{x1:.2f} {self._py(y1_top):.2f} m {x2:.2f} {self._py(y2_top):.2f} l S")

    def polygon(self, pts, fill=False, stroke=True):
        if len(pts) < 2:
            return
        cmds = [f"{pts[0][0]:.2f} {self._py(pts[0][1]):.2f} m"]
        for x, y in pts[1:]:
            cmds.append(f"{x:.2f} {self._py(y):.2f} l")
        cmds.append("h")
        cmds.append("B" if (fill and stroke) else ("f" if fill else "S"))
        self._cur.append(" ".join(cmds))

    def circle(self, cx, cy_top, r, fill=False, stroke=True):
        k = 0.55228475 * r
        cy = self._py(cy_top)
        cmds = [
            f"{cx + r:.2f} {cy:.2f} m",
            f"{cx + r:.2f} {cy + k:.2f} {cx + k:.2f} {cy + r:.2f} {cx:.2f} {cy + r:.2f} c",
            f"{cx - k:.2f} {cy + r:.2f} {cx - r:.2f} {cy + k:.2f} {cx - r:.2f} {cy:.2f} c",
            f"{cx - r:.2f} {cy - k:.2f} {cx - k:.2f} {cy - r:.2f} {cx:.2f} {cy - r:.2f} c",
            f"{cx + k:.2f} {cy - r:.2f} {cx + r:.2f} {cy - k:.2f} {cx + r:.2f} {cy:.2f} c",
            "B" if (fill and stroke) else ("f" if fill else "S"),
        ]
        self._cur.append(" ".join(cmds))

    def text(self, x, y_top, txt, size=9.5):
        for ch in txt:
            self.used_chars.add(ch)
        hex_gids = [f"{self.char_to_gid.get(ord(ch), 0):04X}" for ch in txt]
        self._cur.append(f"BT /F1 {size:.1f} Tf {x:.2f} {self._py(y_top):.2f} Td <{''.join(hex_gids)}> Tj ET")

    def save(self, out_path):
        if self._cur:
            self.pages.append("\n".join(self._cur))
            self._cur = []

        gid_to_cp = {}
        for ch in self.used_chars:
            cp = ord(ch)
            gid = self.char_to_gid.get(cp, 0)
            if gid not in gid_to_cp:
                gid_to_cp[gid] = cp

        scale = 1000.0 / self.units_per_em
        w_entries = [f"{gid} [{int(round(self.adv_widths[gid] * scale))}]" for gid in sorted(gid_to_cp.keys())]
        w_str = "[" + " ".join(w_entries) + "]"

        bf_lines = [f"<{gid:04X}> <{cp:04X}>" for gid, cp in sorted(gid_to_cp.items())]
        cmap_lines = [
            "/CIDInit /ProcSet findresource begin",
            "12 dict begin begincmap",
            "/CIDSystemInfo << /Registry (Adobe) /Ordering (UCS) /Supplement 0 >> def",
            "/CMapName /Adobe-Identity-UCS def /CMapType 2 def",
            "1 begincodespacerange <0000> <FFFF> endcodespacerange",
        ]
        for i in range(0, len(bf_lines), 100):
            chunk = bf_lines[i : i + 100]
            cmap_lines.append(f"{len(chunk)} beginbfchar")
            cmap_lines.extend(chunk)
            cmap_lines.append("endbfchar")
        cmap_lines.append("endcmap CMapName currentdict /CMap defineresource pop end end")
        cmap_bytes = "\n".join(cmap_lines).encode("ascii")

        ttf_comp = zlib.compress(self.ttf_data)
        bbox_scaled = [int(round(v * scale)) for v in self.bbox]
        asc_scaled = int(round(self.ascent * scale))
        desc_scaled = int(round(self.descent * scale))

        objs = {
            3: b"<< /Type /Font /Subtype /Type0 /BaseFont /EmbeddedTTF /Encoding /Identity-H /DescendantFonts [4 0 R] /ToUnicode 7 0 R >>",
            4: (
                f"<< /Type /Font /Subtype /CIDFontType2 /BaseFont /EmbeddedTTF /CIDToGIDMap /Identity "
                f"/CIDSystemInfo << /Registry (Adobe) /Ordering (Identity) /Supplement 0 >> "
                f"/FontDescriptor 5 0 R /DW 500 /W {w_str} >>"
            ).encode("ascii"),
            5: (
                f"<< /Type /FontDescriptor /FontName /EmbeddedTTF /Flags 32 "
                f"/FontBBox [{bbox_scaled[0]} {bbox_scaled[1]} {bbox_scaled[2]} {bbox_scaled[3]}] "
                f"/ItalicAngle 0 /Ascent {asc_scaled} /Descent {desc_scaled} /CapHeight {asc_scaled} /StemV 80 "
                f"/FontFile2 6 0 R >>"
            ).encode("ascii"),
            6: f"<< /Length {len(ttf_comp)} /Length1 {len(self.ttf_data)} /Filter /FlateDecode >>\nstream\n".encode("ascii")
            + ttf_comp
            + b"\nendstream",
            7: f"<< /Length {len(cmap_bytes)} >>\nstream\n".encode("ascii") + cmap_bytes + b"\nendstream",
        }

        page_ids = []
        next_id = 8
        for p_str in self.pages:
            p_bytes = zlib.compress(p_str.encode("ascii"))
            c_id = next_id
            p_id = next_id + 1
            next_id += 2
            objs[c_id] = (
                f"<< /Length {len(p_bytes)} /Filter /FlateDecode >>\nstream\n".encode("ascii") + p_bytes + b"\nendstream"
            )
            objs[p_id] = (
                f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {self.page_w:.2f} {self.page_h:.2f}] "
                f"/Resources << /Font << /F1 3 0 R >> >> /Contents {c_id} 0 R >>"
            ).encode("ascii")
            page_ids.append(p_id)

        kids = " ".join(f"{pid} 0 R" for pid in page_ids)
        objs[2] = f"<< /Type /Pages /Kids [{kids}] /Count {len(page_ids)} >>".encode("ascii")
        objs[1] = b"<< /Type /Catalog /Pages 2 0 R >>"

        out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
        xref = {0: 0}
        for oid in sorted(objs.keys()):
            xref[oid] = len(out)
            out.extend(f"{oid} 0 obj\n".encode("ascii"))
            out.extend(objs[oid])
            out.extend(b"\nendobj\n")
        xref_pos = len(out)
        max_oid = max(objs.keys())
        out.extend(f"xref\n0 {max_oid + 1}\n".encode("ascii"))
        out.extend(b"0000000000 65535 f \n")
        for oid in range(1, max_oid + 1):
            out.extend(f"{xref[oid]:010d} 00000 n \n".encode("ascii"))
        out.extend(f"trailer\n<< /Size {max_oid + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("ascii"))

        with open(out_path, "wb") as f:
            f.write(out)


# =============================================================================
# 3D WIREFRAME / SOLID POLYGON GEOMETRY BUILDER FOR ALL 4 SENSORS
# =============================================================================
def build_3d_scene_primitives(sensor_idx, tx_deg, ty_deg, show_lid=True):
    """
    Return list of 3D primitives with structural layer, backface culling mode,
    outward normal, and sub-object grouping metadata so internal sensors and
    lines stay visible and properly sorted across all 360-degree rotations:
      ("poly", [(x,y,z), ...], fill_hex, outline_hex, meta_dict)
      ("line", (x1,y1,z1), (x2,y2,z2), color_hex, width, meta_dict)
      ("sun",  (sx,sy,sz), radius, meta_dict)
    All coordinates are in millimeters centered at the sensor optical origin.
    """
    prims = []

    def add_solid_box(x0, x1, y0, y1, z0, z1, fill, edge, layer, group_center=None):
        """Append the 6 outward-wound faces of a solid convex box for backface culling."""
        v = [
            (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
            (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1),
        ]
        faces = [
            ([v[0], v[3], v[2], v[1]], ( 0.0,  0.0, -1.0)),  # bottom
            ([v[4], v[5], v[6], v[7]], ( 0.0,  0.0,  1.0)),  # top
            ([v[0], v[1], v[5], v[4]], ( 0.0, -1.0,  0.0)),  # front (-Y)
            ([v[2], v[3], v[7], v[6]], ( 0.0,  1.0,  0.0)),  # back (+Y)
            ([v[1], v[2], v[6], v[5]], ( 1.0,  0.0,  0.0)),  # right (+X)
            ([v[3], v[0], v[4], v[7]], (-1.0,  0.0,  0.0)),  # left (-X)
        ]
        for pts, nrm in faces:
            prims.append((
                "poly",
                pts,
                fill,
                edge,
                {
                    "layer": layer,
                    "sub_order": 0,
                    "group_center": group_center,
                    "normal": nrm,
                    "cull_mode": "solid",
                },
            ))

    def make_ring_2d(radius, segments, flat_y_min=None, cx=0.0, cy=0.0):
        pts = []
        for i in range(segments):
            ang = (i * 2.0 * math.pi) / segments
            x = cx + math.cos(ang) * radius
            y = cy + math.sin(ang) * radius
            if flat_y_min is not None and y < flat_y_min:
                y = flat_y_min
            pts.append((x, y))
        return pts

    def add_solid_cylinder(
        radius, z0, z1, segments, side_fill, top_fill, edge,
        layer, sub_order=0, group_center=None, flat_y_min=None, cx=0.0, cy=0.0
    ):
        """Append bottom cap, outward-wound side quads, and top cap of a solid cylinder."""
        ring = make_ring_2d(radius, segments, flat_y_min, cx, cy)
        bot_pts = [(x, y, z0) for x, y in ring]
        top_pts = [(x, y, z1) for x, y in ring]
        prims.append((
            "poly", list(reversed(bot_pts)), side_fill, edge,
            {
                "layer": layer, "sub_order": sub_order, "group_center": group_center,
                "normal": (0.0, 0.0, -1.0), "cull_mode": "solid", "line_width": 0.75,
            },
        ))
        n_ring = len(ring)
        for i in range(n_ring):
            j = (i + 1) % n_ring
            x0, y0 = ring[i]
            x1, y1 = ring[j]
            dx_e, dy_e = x1 - x0, y1 - y0
            ln = math.hypot(dx_e, dy_e)
            if ln < 1e-5:
                continue
            prims.append((
                "poly", [bot_pts[i], bot_pts[j], top_pts[j], top_pts[i]], side_fill, edge,
                {
                    "layer": layer, "sub_order": sub_order, "group_center": group_center,
                    "normal": (dy_e / ln, -dx_e / ln, 0.0), "cull_mode": "solid", "line_width": 0.65,
                },
            ))
        prims.append((
            "poly", top_pts, top_fill, edge,
            {
                "layer": layer, "sub_order": sub_order, "group_center": group_center,
                "normal": (0.0, 0.0, 1.0), "cull_mode": "solid", "line_width": 0.9,
            },
        ))

    def add_hollow_housing(x0, x1, y0, y1, z0, z1, back_fill, edge):
        """
        Append an open-top hollow enclosure shell.
        Rear cavity walls facing away from the camera draw dark behind the PCB/sensors
        (layer 1), while near walls facing the camera switch automatically to transparent
        wireframe (layer 8) so internal sensors are never hidden during rotation.
        """
        v = [
            (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
            (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1),
        ]
        walls = [
            ([v[0], v[1], v[5], v[4]], ( 0.0, -1.0, 0.0)),  # front (-Y)
            ([v[2], v[3], v[7], v[6]], ( 0.0,  1.0, 0.0)),  # back (+Y)
            ([v[1], v[2], v[6], v[5]], ( 1.0,  0.0, 0.0)),  # right (+X)
            ([v[3], v[0], v[4], v[7]], (-1.0,  0.0, 0.0)),  # left (-X)
        ]
        for pts, nrm in walls:
            prims.append((
                "poly",
                pts,
                back_fill,
                edge,
                {
                    "layer": 1,
                    "sub_order": 0,
                    "normal": nrm,
                    "cull_mode": "shell",
                },
            ))
        # Crisp open-top perimeter rim
        prims.append((
            "poly",
            [v[4], v[5], v[6], v[7]],
            "",
            edge,
            {"layer": 8, "sub_order": 1, "normal": (0.0, 0.0, 1.0), "cull_mode": "none"},
        ))

    # Sun direction unit vector and visual AM0 solar source position
    tx = math.radians(tx_deg)
    ty = math.radians(ty_deg)
    vx, vy, vz = math.tan(tx), math.tan(ty), 1.0
    vnorm = math.sqrt(vx * vx + vy * vy + vz * vz)
    sx_u, sy_u, sz_u = vx / vnorm, vy / vnorm, vz / vnorm
    sun_dist = 36.0
    sun_pos = (sx_u * sun_dist, sy_u * sun_dist, sz_u * sun_dist)

    # -------------------------------------------------------------------------
    # Sensor 0 & 1: Unified 44x44 mm Cross (+) 4x OPR2101 Platform
    # -------------------------------------------------------------------------
    if sensor_idx in (0, 1):
        # Layer 0: Base mounting flange
        add_solid_box(-29, 29, -22, 22, 0, 3.5, "#141414", "#555555", layer=0)
        # Layer 1 (rear interior) & Layer 8 (front cutaway wireframe): Housing walls
        if show_lid:
            add_hollow_housing(-22, 22, -22, 22, 3.5, 14.2, "#141414", "#888888")
        else:
            add_hollow_housing(-22, 22, -22, 22, 3.5, 6.2, "#141414", "#777777")

        # Layer 2: Internal PCB substrate
        add_solid_box(-14.5, 14.5, -14.5, 14.5, 4.2, 5.5, "#332200", "#B8860B", layer=2)

        R = 8.40
        dx_spot = 1.60 * math.tan(tx)
        dy_spot = 1.60 * math.tan(ty)

        # Layer 3: Four OPR2101 SMD packages (7.24 x 6.35 x 1.47 mm) with 12 gold wraparound
        # pads, 5.20 x 4.63 mm recessed optical cavity, and 6 staggered 1-2-2-1 photodiode
        # dice (A, F, B, E, C, D — each 1.23 x 0.72 mm) + per-die clipped solar spot overlays.
        die_u, die_v = 1.23, 0.72
        opr_dice = (
            ( 0.00,  1.50),  # A (Row 1)
            (-0.75,  0.50),  # F (Row 2 left)
            ( 0.75,  0.50),  # B (Row 2 right)
            (-0.75, -0.50),  # E (Row 3 left)
            ( 0.75, -0.50),  # C (Row 3 right)
            ( 0.00, -1.50),  # D (Row 4)
        )

        if sensor_idx == 0:
            opr_chips = [
                ( R,  0.0, False, (dx_spot - 3.20, dx_spot),        (dy_spot - 3.30, dy_spot + 3.30)),
                (-R,  0.0, False, (dx_spot,        dx_spot + 3.20), (dy_spot - 3.30, dy_spot + 3.30)),
                (0.0,  R,  True,  (dy_spot - 3.20, dy_spot),        (dx_spot - 3.30, dx_spot + 3.30)),
                (0.0, -R,  True,  (dy_spot,        dy_spot + 3.20), (dx_spot - 3.30, dx_spot + 3.30)),
            ]
        else:
            # Sensor 1: 4-row centroid along v-axis (W_s = 1.44 mm, L_s = 5.60 mm)
            opr_chips = [
                ( R,  0.0, False, ( dx_spot - 2.80,  dx_spot + 2.80), (dy_spot - 0.72, dy_spot + 0.72)),
                (-R,  0.0, False, ( dx_spot - 2.80,  dx_spot + 2.80), (dy_spot - 0.72, dy_spot + 0.72)),
                (0.0,  R,  True,  (-dy_spot - 2.80, -dy_spot + 2.80), (dx_spot - 0.72, dx_spot + 0.72)),
                (0.0, -R,  True,  (-dy_spot - 2.80, -dy_spot + 2.80), (dx_spot - 0.72, dx_spot + 0.72)),
            ]

        for cx, cy, rot90, u_win, v_win in opr_chips:
            chip_center = (cx, cy, 6.24)
            lx = 6.35 if rot90 else 7.24
            ly = 7.24 if rot90 else 6.35

            def to_world(u_val, v_val, z_val, _cx=cx, _cy=cy, _rot=rot90):
                if not _rot:
                    return (_cx + u_val, _cy + v_val, z_val)
                return (_cx + v_val, _cy + u_val, z_val) if sensor_idx == 0 else (_cx + v_val, _cy - u_val, z_val)

            def add_local_rect(u0, u1, v0, v1, z_val, fill_c, edge_c, sub_ord, lw=1.0, _cc=chip_center):
                prims.append((
                    "poly",
                    [
                        to_world(u0, v0, z_val),
                        to_world(u1, v0, z_val),
                        to_world(u1, v1, z_val),
                        to_world(u0, v1, z_val),
                    ],
                    fill_c,
                    edge_c,
                    {
                        "layer": 3,
                        "sub_order": sub_ord,
                        "group_center": _cc,
                        "normal": (0.0, 0.0, 1.0),
                        "cull_mode": "front_only",
                        "line_width": lw,
                    },
                ))

            # 1) Black polyimide SMD carrier (7.24 x 6.35 x 1.47 mm)
            add_solid_box(
                cx - lx / 2, cx + lx / 2, cy - ly / 2, cy + ly / 2, 5.5, 6.97,
                "#101010", "#FFFFFF", layer=3, group_center=chip_center
            )

            # 2) 12 gold wraparound solder pads (6 per 6.35 mm side, pitch 1.01 mm)
            for k in range(6):
                pv = (-2.5 + k) * 1.01
                add_local_rect(-3.62, -2.85, pv - 0.28, pv + 0.28, 6.99, "#B89220", "#F0D060", 1, 0.65)
                add_local_rect( 2.85,  3.62, pv - 0.28, pv + 0.28, 6.99, "#B89220", "#F0D060", 1, 0.65)

            # 3) Recessed optical cavity (5.20 x 4.63 mm)
            add_local_rect(-2.60, 2.60, -2.315, 2.315, 7.00, "#070707", "#666666", 1, 0.90)

            # 4) Six individual staggered 1-2-2-1 photodiode dice (A, F, B, E, C, D) + per-die spots
            for du, dv in opr_dice:
                u0, u1 = du - die_u / 2.0, du + die_u / 2.0
                v0, v1 = dv - die_v / 2.0, dv + die_v / 2.0
                add_local_rect(u0, u1, v0, v1, 7.05, "#2B0000", "#FF2E2E", 2, 0.95)

                su0, su1 = max(u0, u_win[0]), min(u1, u_win[1])
                sv0, sv1 = max(v0, v_win[0]), min(v1, v_win[1])
                if su1 > su0 + 0.02 and sv1 > sv0 + 0.02:
                    add_local_rect(su0, su1, sv0, sv1, 7.12, "#FFD700", "#FFFFFF", 3, 0.85)

        # Layer 6 & 7: Transparent-interior gold aperture mask frame & optical slits
        if show_lid:
            prims.append((
                "poly",
                [(-16, -16, 8.5), (16, -16, 8.5), (16, 16, 8.5), (-16, 16, 8.5)],
                "", "#FFD700",
                {"layer": 6, "sub_order": 0, "normal": (0.0, 0.0, 1.0), "cull_mode": "none"},
            ))
            slit_boxes = (
                [(R - 3.20, R, -3.30, 3.30), (-R, -R + 3.20, -3.30, 3.30), (-3.30, 3.30, R - 3.20, R), (-3.30, 3.30, -R, -R + 3.20)]
                if sensor_idx == 0
                else [(R - 2.80, R + 2.80, -0.72, 0.72), (-R - 2.80, -R + 2.80, -0.72, 0.72), (-0.72, 0.72, R - 2.80, R + 2.80), (-0.72, 0.72, -R - 2.80, -R + 2.80)]
            )
            for x0, x1, y0, y1 in slit_boxes:
                prims.append((
                    "poly",
                    [(x0, y0, 8.6), (x1, y0, 8.6), (x1, y1, 8.6), (x0, y1, 8.6)],
                    "", "#FFD700",
                    {"layer": 7, "sub_order": 0, "normal": (0.0, 0.0, 1.0), "cull_mode": "none", "line_width": 1.35},
                ))

        # Optical coordinate axes at PCB center
        prims.append(("line", (0, 0, 5.6), (14, 0, 5.6), "#FF2E2E", 1.5, {"layer": 8, "sub_order": 2}))
        prims.append(("line", (0, 0, 5.6), (0, 14, 5.6), "#FFD700", 1.5, {"layer": 8, "sub_order": 2}))
        prims.append(("line", (0, 0, 5.6), (0, 0, 20.0), "#FFFFFF", 1.5, {"layer": 8, "sub_order": 2}))

        # Layer 9: Incoming AM0 solar rays
        for rx, ry in [(R, 0), (-R, 0), (0, R), (0, -R)]:
            prims.append(("line", sun_pos, (rx, ry, 8.6), "#FFD700", 1.2, {"layer": 9, "sub_order": 0}))

    # -------------------------------------------------------------------------
    # Sensor 2: 4x VEML4031X00 — 4-Sided 45 deg Pyramid (MSS)
    # -------------------------------------------------------------------------
    elif sensor_idx == 2:
        # Layer 0: Base mounting flange
        add_solid_box(-33, 33, -26, 26, 0, 4.0, "#141414", "#666666", layer=0)

        # Layer 2: Solid 45-degree machined aluminum inner pyramid mounting core
        zb, zt = 4.0, 17.0
        hb, ht = 21.0, 8.0
        vb = [(-hb, -hb, zb), (hb, -hb, zb), (hb, hb, zb), (-hb, hb, zb)]
        vt = [(-ht, -ht, zt), (ht, -ht, zt), (ht, ht, zt), (-ht, ht, zt)]
        prims.append((
            "poly", vt, "#1C1C1C", "#AAAAAA",
            {"layer": 2, "sub_order": 0, "group_center": (0.0, 0.0, zt), "normal": (0.0, 0.0, 1.0), "cull_mode": "solid"},
        ))

        inv_sqrt2 = 1.0 / math.sqrt(2.0)
        sloped = [
            ([vb[1], vb[2], vt[2], vt[1]], ( inv_sqrt2,  0.0,       inv_sqrt2), ( 14.5,  0.0, 10.5)),  # +X
            ([vb[2], vb[3], vt[3], vt[2]], ( 0.0,        inv_sqrt2, inv_sqrt2), (  0.0, 14.5, 10.5)),  # +Y
            ([vb[3], vb[0], vt[0], vt[3]], (-inv_sqrt2,  0.0,       inv_sqrt2), (-14.5,  0.0, 10.5)),  # -X
            ([vb[0], vb[1], vt[1], vt[0]], ( 0.0,       -inv_sqrt2, inv_sqrt2), (  0.0,-14.5, 10.5)),  # -Y
        ]
        for poly_pts, n_vec, w_center in sloped:
            illum = max(0.0, n_vec[0] * sx_u + n_vec[1] * sy_u + n_vec[2] * sz_u)
            prims.append((
                "poly", poly_pts, "#151515", "#777777",
                {"layer": 2, "sub_order": 0, "group_center": w_center, "normal": n_vec, "cull_mode": "solid"},
            ))

            # Exact right-handed orthonormal 45-deg facet frame (u: horizontal, v: up-slope, n: outward)
            nx, ny, nz = n_vec
            u_vec = (-ny / inv_sqrt2, nx / inv_sqrt2, 0.0)
            v_vec = (-nx, -ny, nz)

            def _facet_pt(su, sv, sn):
                return (
                    w_center[0] + su * u_vec[0] + sv * v_vec[0] + sn * nx,
                    w_center[1] + su * u_vec[1] + sv * v_vec[1] + sn * ny,
                    w_center[2] + su * u_vec[2] + sv * v_vec[2] + sn * nz,
                )

            def _add_oriented_box(u0, u1, v0, v1, n0, n1, side_fill, top_fill, outline, side_sub, top_sub):
                """Extrude a true 3D solid box along a 45-degree pyramid facet normal."""
                b0 = _facet_pt(u0, v0, n0)
                b1 = _facet_pt(u1, v0, n0)
                b2 = _facet_pt(u1, v1, n0)
                b3 = _facet_pt(u0, v1, n0)
                t0 = _facet_pt(u0, v0, n1)
                t1 = _facet_pt(u1, v0, n1)
                t2 = _facet_pt(u1, v1, n1)
                t3 = _facet_pt(u0, v1, n1)

                side_faces = [
                    ([b0, b1, t1, t0], (-v_vec[0], -v_vec[1], -v_vec[2])),
                    ([b2, b3, t3, t2], v_vec),
                    ([b1, b2, t2, t1], u_vec),
                    ([b3, b0, t0, t3], (-u_vec[0], -u_vec[1], -u_vec[2])),
                ]
                for f_pts, f_nrm in side_faces:
                    prims.append((
                        "poly", f_pts, side_fill, outline,
                        {
                            "layer": 3,
                            "sub_order": side_sub,
                            "group_center": w_center,
                            "normal": f_nrm,
                            "parent_normal": n_vec,
                            "cull_mode": "solid",
                        },
                    ))
                prims.append((
                    "poly", [t0, t1, t2, t3], top_fill, outline,
                    {
                        "layer": 3,
                        "sub_order": top_sub,
                        "group_center": w_center,
                        "normal": n_vec,
                        "parent_normal": n_vec,
                        "cull_mode": "solid",
                    },
                ))

            # 1) Thick 3D extruded 45-degree sensor carrier PCB (12.4 x 10.4 x 1.4 mm)
            _add_oriented_box(-6.2, 6.2, -5.2, 5.2, 0.0, 1.4, "#241700", "#3E2800", "#D4A017", 1, 2)

            # 2) Four Vishay VEML4031X00 metallic PCB footprint solder pads (datasheet p.12)
            for pu0, pu1, pv0, pv1 in [
                (-3.6, -2.5, -1.35, -0.35),
                (-3.6, -2.5,  0.35,  1.35),
                ( 2.5,  3.6, -1.35, -0.35),
                ( 2.5,  3.6,  0.35,  1.35),
            ]:
                prims.append((
                    "poly",
                    [_facet_pt(pu0, pv0, 1.43), _facet_pt(pu1, pv0, 1.43), _facet_pt(pu1, pv1, 1.43), _facet_pt(pu0, pv1, 1.43)],
                    "#9E9E9E", "#E0E0E0",
                    {
                        "layer": 3,
                        "sub_order": 2,
                        "group_center": w_center,
                        "normal": n_vec,
                        "parent_normal": n_vec,
                        "cull_mode": "front_only",
                        "line_width": 0.7,
                    },
                ))

            # 3) Thick 3D extruded VEML4031X00 elongated SMD package (4.38 x 1.45 x 0.60 mm ~ 3:1 bar)
            _add_oriented_box(-3.3, 3.3, -1.15, 1.15, 1.4, 2.55, "#2A2A2A", "#0D0D0D", "#FFFFFF", 3, 4)

            # 4) Central circular/octagonal VEML4031 optical photodiode aperture on top of chip
            win_col = "#FFD700" if illum > 0.35 else ("#FF2E2E" if illum > 0.01 else "#2B0000")
            oct_pts = []
            rad = 0.92
            for k in range(8):
                ang = k * math.pi / 4.0 + math.pi / 8.0
                oct_pts.append(_facet_pt(math.cos(ang) * rad, math.sin(ang) * rad, 2.62))
            prims.append((
                "poly", oct_pts, win_col, "#FFFFFF",
                {
                    "layer": 3,
                    "sub_order": 5,
                    "group_center": w_center,
                    "normal": n_vec,
                    "parent_normal": n_vec,
                    "cull_mode": "front_only",
                },
            ))

            # 5) Optional outer protective pyramid shroud window cutout when lid is ON
            if show_lid:
                sh = 3.6
                prims.append((
                    "poly",
                    [_facet_pt(-4.2, -2.1, sh), _facet_pt(4.2, -2.1, sh), _facet_pt(4.2, 2.1, sh), _facet_pt(-4.2, 2.1, sh)],
                    "", "#FFD700",
                    {
                        "layer": 8,
                        "sub_order": 1,
                        "group_center": w_center,
                        "normal": n_vec,
                        "parent_normal": n_vec,
                        "cull_mode": "front_only",
                        "line_width": 1.25,
                    },
                ))

            if illum > 0.01:
                prims.append((
                    "line",
                    sun_pos,
                    _facet_pt(0.0, 0.0, 2.62),
                    "#FFD700", 1.2, {"layer": 9, "sub_order": 0},
                ))

        # Outer cutaway wireframe protective pyramid shroud when show_lid is enabled
        if show_lid:
            zb_l, zt_l = 4.0, 20.0
            hb_l, ht_l = 26.0, 10.0
            vb_l = [(-hb_l, -hb_l, zb_l), (hb_l, -hb_l, zb_l), (hb_l, hb_l, zb_l), (-hb_l, hb_l, zb_l)]
            vt_l = [(-ht_l, -ht_l, zt_l), (ht_l, -ht_l, zt_l), (ht_l, ht_l, zt_l), (-ht_l, ht_l, zt_l)]
            shroud_walls = [
                ([vb_l[1], vb_l[2], vt_l[2], vt_l[1]], ( inv_sqrt2,  0.0,       inv_sqrt2)),
                ([vb_l[2], vb_l[3], vt_l[3], vt_l[2]], ( 0.0,        inv_sqrt2, inv_sqrt2)),
                ([vb_l[3], vb_l[0], vt_l[0], vt_l[3]], (-inv_sqrt2,  0.0,       inv_sqrt2)),
                ([vb_l[0], vb_l[1], vt_l[1], vt_l[0]], ( 0.0,       -inv_sqrt2, inv_sqrt2)),
            ]
            for s_pts, s_nrm in shroud_walls:
                prims.append((
                    "poly", s_pts, "", "#888888",
                    {"layer": 8, "sub_order": 0, "normal": s_nrm, "cull_mode": "none", "line_width": 1.0},
                ))
            prims.append((
                "poly", vt_l, "", "#AAAAAA",
                {"layer": 8, "sub_order": 0, "normal": (0.0, 0.0, 1.0), "cull_mode": "none", "line_width": 1.0},
            ))

        z_axis_base = 20.2 if show_lid else (zt + 0.2)
        prims.append(("line", (0, 0, z_axis_base), (12, 0, z_axis_base), "#FF2E2E", 1.5, {"layer": 8, "sub_order": 2}))
        prims.append(("line", (0, 0, z_axis_base), (0, 12, z_axis_base), "#FFD700", 1.5, {"layer": 8, "sub_order": 2}))
        prims.append(("line", (0, 0, z_axis_base), (0, 0, z_axis_base + 10.0), "#FFFFFF", 1.5, {"layer": 8, "sub_order": 2}))

    # -------------------------------------------------------------------------
    # Sensor 3: 1x Hamamatsu S5980 — 4-Quadrant PIN Photodiode
    # -------------------------------------------------------------------------
    elif sensor_idx == 3:
        add_solid_box(-24, 24, -17, 17, 0, 4.0, "#141414", "#666666", layer=0)
        if show_lid:
            add_hollow_housing(-17, 17, -17, 17, 4.0, 14.4, "#141414", "#888888")
        else:
            add_hollow_housing(-17, 17, -17, 17, 4.0, 6.2, "#141414", "#777777")

        # Layer 2: Internal PCB substrate supporting the Hamamatsu S5980 ceramic package
        add_solid_box(-11.5, 11.5, -11.5, 11.5, 4.2, 5.5, "#332200", "#B8860B", layer=2)

        # Layer 3: Ceramic carrier + 4 quadrants + yellow square sun spot
        chip_center = (0.0, 0.0, 6.2)
        add_solid_box(-4.5, 4.5, -5.0, 5.0, 5.5, 6.9, "#D8D8D8", "#FFFFFF", layer=3, group_center=chip_center)
        quads = [
            (-2.5, -0.05,  0.05,  2.5),  # A
            ( 0.05,  2.5,  0.05,  2.5),  # B
            ( 0.05,  2.5, -2.5, -0.05),  # C
            (-2.5, -0.05, -2.5, -0.05),  # D
        ]
        for qx0, qx1, qy0, qy1 in quads:
            prims.append((
                "poly",
                [(qx0, qy0, 6.95), (qx1, qy0, 6.95), (qx1, qy1, 6.95), (qx0, qy1, 6.95)],
                "#2B0000", "#FF2E2E",
                {"layer": 3, "sub_order": 1, "group_center": chip_center, "normal": (0.0, 0.0, 1.0), "cull_mode": "front_only"},
            ))

        dx_spot = 2.00 * math.tan(tx)
        dy_spot = 2.00 * math.tan(ty)
        sx0 = max(-2.5, dx_spot - 1.25)
        sx1 = min(2.5, dx_spot + 1.25)
        sy0 = max(-2.5, dy_spot - 1.25)
        sy1 = min(2.5, dy_spot + 1.25)
        if sx1 > sx0 + 0.02 and sy1 > sy0 + 0.02:
            prims.append((
                "poly",
                [(sx0, sy0, 7.05), (sx1, sy0, 7.05), (sx1, sy1, 7.05), (sx0, sy1, 7.05)],
                "#FFD700", "#FFFFFF",
                {"layer": 3, "sub_order": 2, "group_center": chip_center, "normal": (0.0, 0.0, 1.0), "cull_mode": "front_only"},
            ))

        if show_lid:
            prims.append((
                "poly",
                [(-11, -11, 8.7), (11, -11, 8.7), (11, 11, 8.7), (-11, 11, 8.7)],
                "", "#FFD700",
                {"layer": 6, "sub_order": 0, "normal": (0.0, 0.0, 1.0), "cull_mode": "none"},
            ))
            prims.append((
                "poly",
                [(-1.25, -1.25, 8.8), (1.25, -1.25, 8.8), (1.25, 1.25, 8.8), (-1.25, 1.25, 8.8)],
                "", "#FFD700",
                {"layer": 7, "sub_order": 0, "normal": (0.0, 0.0, 1.0), "cull_mode": "none", "line_width": 1.35},
            ))

        prims.append(("line", (0, 0, 5.6), (12, 0, 5.6), "#FF2E2E", 1.5, {"layer": 8, "sub_order": 2}))
        prims.append(("line", (0, 0, 5.6), (0, 12, 5.6), "#FFD700", 1.5, {"layer": 8, "sub_order": 2}))
        prims.append(("line", (0, 0, 5.6), (0, 0, 19.0), "#FFFFFF", 1.5, {"layer": 8, "sub_order": 2}))

        for cx_p, cy_p in [(-1.25, -1.25), (1.25, -1.25), (1.25, 1.25), (-1.25, 1.25)]:
            prims.append(("line", sun_pos, (cx_p, cy_p, 8.8), "#FFD700", 1.1, {"layer": 9, "sub_order": 0}))

    # -------------------------------------------------------------------------
    # Sensor 4: 1x ФД-19КК (гр. А/Б) — 4-Quadrant Hermetic TO-Can PIN (FSS-FD19KK-3D)
    # -------------------------------------------------------------------------
    elif sensor_idx == 4:
        # Layer 0: Spacecraft mounting flange (48 x 34 x 4.0 mm)
        add_solid_box(-24, 24, -17, 17, 0, 4.0, "#141414", "#666666", layer=0)
        # Layer 1 & 8: Monolithic Al housing + White thermal-control bezel (34 x 34 x 22.75 mm)
        if show_lid:
            add_hollow_housing(-17, 17, -17, 17, 4.0, 22.75, "#141414", "#EAEAEA")
        else:
            add_hollow_housing(-17, 17, -17, 17, 4.0, 9.5, "#141414", "#888888")

        # Layer 2: Circular D20 mm Polyimide PCB (flat key Y=-9.1), Pt1000 RTD, Copper thermal collet
        add_solid_cylinder(10.0, 5.5, 7.0, 16, "#261800", "#382400", "#B8860B", layer=2, sub_order=0, group_center=(0.0, 0.0, 6.25), flat_y_min=-9.1)
        add_solid_box(-1.05, 1.05, 5.98, 7.22, 7.0, 7.58, "#D8D8D8", "#FFD700", layer=2, group_center=(0.0, 6.6, 7.29))
        add_solid_cylinder(9.8, 8.5, 10.8, 16, "#5A3114", "#7A441E", "#D98245", layer=2, sub_order=2, group_center=(0.0, 0.0, 9.65), flat_y_min=-9.0)

        # Layer 3: Hermetic Metal-Glass ФД-19КК TO-Can + 4 Quadrants + Square Solar Spot
        can_center = (0.0, 0.0, 10.75)
        add_solid_cylinder(3.6, 7.0, 8.5, 12, "#8F772E", "#C8A84B", "#FFE082", layer=3, sub_order=0, group_center=can_center)
        add_solid_box(-3.3, -2.1, 2.1, 3.3, 7.0, 8.5, "#A68B38", "#FFE082", layer=3, group_center=can_center)
        add_solid_cylinder(3.0, 8.5, 14.5, 12, "#7A6424", "#C8A84B", "#FFE082", layer=3, sub_order=1, group_center=can_center)

        win_pts = [(x, y, 14.53) for x, y in make_ring_2d(1.9, 12)]
        prims.append((
            "poly", win_pts, "#080808", "#88CCEE",
            {"layer": 3, "sub_order": 2, "group_center": can_center, "normal": (0.0, 0.0, 1.0), "cull_mode": "front_only", "line_width": 0.9},
        ))

        fd_quads = [
            (-1.025, -0.025,  0.025,  1.025),  # Quad A (-X,+Y)
            ( 0.025,  1.025,  0.025,  1.025),  # Quad B (+X,+Y)
            ( 0.025,  1.025, -1.025, -0.025),  # Quad C (+X,-Y)
            (-1.025, -0.025, -1.025, -0.025),  # Quad D (-X,-Y)
        ]
        for qx0, qx1, qy0, qy1 in fd_quads:
            prims.append((
                "poly",
                [(qx0, qy0, 14.58), (qx1, qy0, 14.58), (qx1, qy1, 14.58), (qx0, qy1, 14.58)],
                "#2B0000", "#FF2E2E",
                {"layer": 3, "sub_order": 3, "group_center": can_center, "normal": (0.0, 0.0, 1.0), "cull_mode": "front_only", "line_width": 0.9},
            ))

        dx_spot = 2.00 * math.tan(tx)
        dy_spot = 2.00 * math.tan(ty)
        sx0 = max(-1.025, dx_spot - 0.50)
        sx1 = min(1.025, dx_spot + 0.50)
        sy0 = max(-1.025, dy_spot - 0.50)
        sy1 = min(1.025, dy_spot + 0.50)
        if sx1 > sx0 + 0.02 and sy1 > sy0 + 0.02:
            prims.append((
                "poly",
                [(sx0, sy0, 14.66), (sx1, sy0, 14.66), (sx1, sy1, 14.66), (sx0, sy1, 14.66)],
                "#FFD700", "#FFFFFF",
                {"layer": 3, "sub_order": 4, "group_center": can_center, "normal": (0.0, 0.0, 1.0), "cull_mode": "front_only"},
            ))

        if show_lid:
            mask_pts = [(x, y, 15.0) for x, y in make_ring_2d(12.0, 20)]
            prims.append((
                "poly", mask_pts, "", "#FFD700",
                {"layer": 6, "sub_order": 0, "normal": (0.0, 0.0, 1.0), "cull_mode": "none"},
            ))
            prims.append((
                "poly",
                [(-0.5, -0.5, 15.1), (0.5, -0.5, 15.1), (0.5, 0.5, 15.1), (-0.5, 0.5, 15.1)],
                "", "#FFD700",
                {"layer": 7, "sub_order": 0, "normal": (0.0, 0.0, 1.0), "cull_mode": "none", "line_width": 1.35},
            ))
            bez_pts = [(x, y, 22.75) for x, y in make_ring_2d(9.2, 20)]
            prims.append((
                "poly", bez_pts, "", "#EAEAEA",
                {"layer": 8, "sub_order": 1, "normal": (0.0, 0.0, 1.0), "cull_mode": "none", "line_width": 1.0},
            ))

        prims.append(("line", (0, 0, 7.2), (12, 0, 7.2), "#FF2E2E", 1.5, {"layer": 8, "sub_order": 2}))
        prims.append(("line", (0, 0, 7.2), (0, 12, 7.2), "#FFD700", 1.5, {"layer": 8, "sub_order": 2}))
        prims.append(("line", (0, 0, 7.2), (0, 0, 26.0), "#FFFFFF", 1.5, {"layer": 8, "sub_order": 2}))

        for cx_p, cy_p in [(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)]:
            prims.append(("line", sun_pos, (cx_p, cy_p, 15.1), "#FFD700", 1.1, {"layer": 9, "sub_order": 0}))

    # -------------------------------------------------------------------------
    # Sensor 5: 1x Toshiba TCD1254GFG — N-Slit 2-Axis Linear CCD (FSS-TCD1254GFG-3D)
    # -------------------------------------------------------------------------
    elif sensor_idx == 5:
        add_solid_box(-29, 29, -18, 18, 0, 4.5, "#141414", "#666666", layer=0)
        if show_lid:
            add_hollow_housing(-22, 22, -18, 18, 4.5, 20.2, "#141414", "#EAEAEA")
        else:
            add_hollow_housing(-22, 22, -18, 18, 4.5, 8.8, "#141414", "#888888")

        # Layer 2: Polyimide PCB (32x24x1.6), OPA350 buffer, Pt1000 RTD, 1206 heater
        add_solid_box(-16, 16, -12, 12, 4.5, 6.1, "#2B1B00", "#B8860B", layer=2)
        add_solid_box(-5.5, -1.5, -8.5, -5.5, 6.1, 7.1, "#1A1A1A", "#CCCCCC", layer=2, group_center=(-3.5, -7.0, 6.6))
        add_solid_box(2.0, 4.4, -7.8, -6.2, 6.1, 6.8, "#D8D8D8", "#FFD700", layer=2, group_center=(3.2, -7.0, 6.45))
        add_solid_box(-2.2, 1.4, 5.8, 7.8, 6.1, 6.9, "#8B0000", "#FF2E2E", layer=2, group_center=(-0.4, 6.8, 6.5))

        # Layer 3: TCD1254GFG 16-pin GLCC (19.0 x 6.0 x 2.2 mm)
        ccd_center = (0.0, 0.0, 7.2)
        add_solid_box(-9.5, 9.5, -3.0, 3.0, 6.1, 8.3, "#181818", "#FFFFFF", layer=3, group_center=ccd_center)

        for k in range(8):
            px_pad = (-3.5 + k) * 2.2
            for py_pad in (-3.05, 2.35):
                prims.append((
                    "poly",
                    [(px_pad - 0.55, py_pad, 8.32), (px_pad + 0.55, py_pad, 8.32), (px_pad + 0.55, py_pad + 0.7, 8.32), (px_pad - 0.55, py_pad + 0.7, 8.32)],
                    "#C8A84B", "#FFE082",
                    {"layer": 3, "sub_order": 1, "group_center": ccd_center, "normal": (0.0, 0.0, 1.0), "cull_mode": "front_only", "line_width": 0.6},
                ))

        prims.append((
            "poly",
            [(-8.0, -1.7, 8.33), (8.0, -1.7, 8.33), (8.0, 1.7, 8.33), (-8.0, 1.7, 8.33)],
            "#070707", "#88CCEE",
            {"layer": 3, "sub_order": 2, "group_center": ccd_center, "normal": (0.0, 0.0, 1.0), "cull_mode": "front_only", "line_width": 0.9},
        ))
        prims.append((
            "poly",
            [(-6.5625, -0.35, 8.38), (6.5625, -0.35, 8.38), (6.5625, 0.35, 8.38), (-6.5625, 0.35, 8.38)],
            "#2B0000", "#FF2E2E",
            {"layer": 3, "sub_order": 3, "group_center": ccd_center, "normal": (0.0, 0.0, 1.0), "cull_mode": "front_only", "line_width": 0.9},
        ))

        dx_n = 4.50 * math.tan(tx)
        dy_n = 4.50 * math.tan(ty)
        for xk, valid_y in [(dx_n - 3.2, abs(dy_n) <= 3.3), (dx_n - dy_n, abs(dy_n) <= 2.9), (dx_n + 3.2, abs(dy_n) <= 3.3)]:
            if valid_y and abs(xk) <= 6.5625:
                px0 = max(-6.5625, xk - 0.32)
                px1 = min(6.5625, xk + 0.32)
                prims.append((
                    "poly",
                    [(px0, -0.46, 8.46), (px1, -0.46, 8.46), (px1, 0.46, 8.46), (px0, 0.46, 8.46)],
                    "#FFD700", "#FFFFFF",
                    {"layer": 3, "sub_order": 4, "group_center": ccd_center, "normal": (0.0, 0.0, 1.0), "cull_mode": "front_only", "line_width": 0.9},
                ))

        if show_lid:
            mask_pts = [(x, y, 11.95) for x, y in make_ring_2d(13.0, 20)]
            prims.append(("poly", mask_pts, "", "#FFD700", {"layer": 6, "sub_order": 0, "normal": (0.0, 0.0, 1.0), "cull_mode": "none"}))
            prims.append(("poly", [(-3.38, -3.3, 12.05), (-3.02, -3.3, 12.05), (-3.02, 3.3, 12.05), (-3.38, 3.3, 12.05)], "#4D3B00", "#FFD700", {"layer": 7, "sub_order": 0, "normal": (0.0, 0.0, 1.0), "cull_mode": "none", "line_width": 1.35}))
            prims.append(("poly", [(3.02, -3.3, 12.05), (3.38, -3.3, 12.05), (3.38, 3.3, 12.05), (3.02, 3.3, 12.05)], "#4D3B00", "#FFD700", {"layer": 7, "sub_order": 0, "normal": (0.0, 0.0, 1.0), "cull_mode": "none", "line_width": 1.35}))
            d_diag, hw_d = 2.9, 0.14
            prims.append(("poly", [(-d_diag - hw_d, -d_diag + hw_d, 12.05), (-d_diag + hw_d, -d_diag - hw_d, 12.05), (d_diag + hw_d, d_diag - hw_d, 12.05), (d_diag - hw_d, d_diag + hw_d, 12.05)], "#4D3B00", "#FFD700", {"layer": 7, "sub_order": 1, "normal": (0.0, 0.0, 1.0), "cull_mode": "none", "line_width": 1.35}))
            bez_pts = [(x, y, 20.20) for x, y in make_ring_2d(11.0, 20)]
            prims.append(("poly", bez_pts, "", "#EAEAEA", {"layer": 8, "sub_order": 1, "normal": (0.0, 0.0, 1.0), "cull_mode": "none", "line_width": 1.0}))

        prims.append(("line", (0, 0, 6.2), (14, 0, 6.2), "#FF2E2E", 1.5, {"layer": 8, "sub_order": 2}))
        prims.append(("line", (0, 0, 6.2), (0, 12, 6.2), "#FFD700", 1.5, {"layer": 8, "sub_order": 2}))
        prims.append(("line", (0, 0, 6.2), (0, 0, 24.0), "#FFFFFF", 1.5, {"layer": 8, "sub_order": 2}))
        for rx_s, ry_s in [(-3.2, 0.0), (0.0, 0.0), (3.2, 0.0)]:
            prims.append(("line", sun_pos, (rx_s, ry_s, 12.05), "#FFD700", 1.15, {"layer": 9, "sub_order": 0}))

    # -------------------------------------------------------------------------
    # Sensor 6: 4x ams OSRAM AS7331-AQF — Anti-Albedo UV Pyramid (MSS-4xAS7331-3D)
    # -------------------------------------------------------------------------
    else:
        add_solid_box(-36, 36, -29, 29, 0, 4.0, "#141414", "#666666", layer=0)
        zb, zt = 4.0, 14.5
        hb, ht = 17.5, 7.0
        vb = [(-hb, -hb, zb), (hb, -hb, zb), (hb, hb, zb), (-hb, hb, zb)]
        vt = [(-ht, -ht, zt), (ht, -ht, zt), (ht, ht, zt), (-ht, ht, zt)]

        prims.append(("poly", vt, "#1C1C1C", "#AAAAAA", {"layer": 2, "sub_order": 0, "group_center": (0.0, 0.0, zt), "normal": (0.0, 0.0, 1.0), "cull_mode": "solid"}))
        add_solid_box(-6.5, 6.5, -6.5, 6.5, zt, zt + 0.8, "#3E2800", "#D4A017", layer=3, group_center=(0.0, 0.0, zt + 0.4))
        add_solid_box(-1.4, 1.4, -0.8, 0.8, zt + 0.8, zt + 1.4, "#D8D8D8", "#FFD700", layer=3, group_center=(0.0, 0.0, zt + 1.1))

        inv_s2 = math.sqrt(0.5)
        sloped_uv = [
            ([vb[1], vb[2], vt[2], vt[1]], (inv_s2, 0.0, inv_s2), (12.25, 0.0, 9.25)),
            ([vb[2], vb[3], vt[3], vt[2]], (0.0, inv_s2, inv_s2), (0.0, 12.25, 9.25)),
            ([vb[3], vb[0], vt[0], vt[3]], (-inv_s2, 0.0, inv_s2), (-12.25, 0.0, 9.25)),
            ([vb[0], vb[1], vt[1], vt[0]], (0.0, -inv_s2, inv_s2), (0.0, -12.25, 9.25)),
        ]
        for poly_pts, n_vec, w_center in sloped_uv:
            illum = max(0.0, n_vec[0] * sx_u + n_vec[1] * sy_u + n_vec[2] * sz_u)
            prims.append(("poly", poly_pts, "#151515", "#777777", {"layer": 2, "sub_order": 0, "group_center": w_center, "normal": n_vec, "cull_mode": "solid"}))
            nx, ny, nz = n_vec
            u_vec = (-ny / inv_s2, nx / inv_s2, 0.0)
            v_vec = (-nx, -ny, nz)

            def facet_pt_uv(su, sv, sn):
                return (
                    w_center[0] + su * u_vec[0] + sv * v_vec[0] + sn * nx,
                    w_center[1] + su * u_vec[1] + sv * v_vec[1] + sn * ny,
                    w_center[2] + su * u_vec[2] + sv * v_vec[2] + sn * nz,
                )

            def add_oriented_box_uv(u0, u1, v0, v1, n0, n1, s_fill, t_fill, out_c, s_sub, t_sub):
                b0, b1, b2, b3 = facet_pt_uv(u0, v0, n0), facet_pt_uv(u1, v0, n0), facet_pt_uv(u1, v1, n0), facet_pt_uv(u0, v1, n0)
                t0, t1, t2, t3 = facet_pt_uv(u0, v0, n1), facet_pt_uv(u1, v0, n1), facet_pt_uv(u1, v1, n1), facet_pt_uv(u0, v1, n1)
                for f_pts, f_nrm in [
                    ([b0, b1, t1, t0], (-v_vec[0], -v_vec[1], -v_vec[2])),
                    ([b2, b3, t3, t2], v_vec),
                    ([b1, b2, t2, t1], u_vec),
                    ([b3, b0, t0, t3], (-u_vec[0], -u_vec[1], -u_vec[2])),
                ]:
                    prims.append(("poly", f_pts, s_fill, out_c, {"layer": 3, "sub_order": s_sub, "group_center": w_center, "normal": f_nrm, "parent_normal": n_vec, "cull_mode": "solid"}))
                prims.append(("poly", [t0, t1, t2, t3], t_fill, out_c, {"layer": 3, "sub_order": t_sub, "group_center": w_center, "normal": n_vec, "parent_normal": n_vec, "cull_mode": "solid"}))

            add_oriented_box_uv(-6.3, 6.3, -5.6, 5.6, 0.0, 0.9, "#2B1B00", "#4A2F00", "#D4A017", 1, 2)
            add_oriented_box_uv(3.0, 4.6, -1.6, -0.6, 0.9, 1.5, "#1A1A1A", "#333333", "#CCCCCC", 2, 2)
            add_oriented_box_uv(-4.6, -3.2, -1.5, -0.6, 0.9, 1.45, "#5A3A1A", "#8A5A2B", "#E0B060", 2, 2)
            add_oriented_box_uv(-1.6, 1.6, -2.2, 2.2, 0.9, 2.25, "#262626", "#0E0E0E", "#FFFFFF", 3, 4)

            uv_col = "#C880FF" if illum > 0.35 else ("#8844EE" if illum > 0.01 else "#24143D")
            uv_out = "#FFD700" if illum > 0.35 else "#B48CFF"
            prims.append(("poly", [facet_pt_uv(-0.85, -0.85, 2.32), facet_pt_uv(0.85, -0.85, 2.32), facet_pt_uv(0.85, 0.85, 2.32), facet_pt_uv(-0.85, 0.85, 2.32)], uv_col, uv_out, {"layer": 3, "sub_order": 5, "group_center": w_center, "normal": n_vec, "parent_normal": n_vec, "cull_mode": "front_only", "line_width": 1.0}))

            if show_lid:
                uv_glass = [facet_pt_uv(math.cos(k * 2 * math.pi / 12) * 5.2, math.sin(k * 2 * math.pi / 12) * 5.2, 3.5) for k in range(12)]
                prims.append(("poly", uv_glass, "", "#B48CFF", {"layer": 8, "sub_order": 1, "group_center": w_center, "normal": n_vec, "parent_normal": n_vec, "cull_mode": "front_only", "line_width": 1.25}))

            if illum > 0.01:
                prims.append(("line", sun_pos, facet_pt_uv(0, 0, 2.32), "#D699FF", 1.2, {"layer": 9, "sub_order": 0}))

        if show_lid:
            zb_l, zt_l, hb_l, ht_l = 4.0, 21.2, 27.2, 10.0
            vb_l = [(-hb_l, -hb_l, zb_l), (hb_l, -hb_l, zb_l), (hb_l, hb_l, zb_l), (-hb_l, hb_l, zb_l)]
            vt_l = [(-ht_l, -ht_l, zt_l), (ht_l, -ht_l, zt_l), (ht_l, ht_l, zt_l), (-ht_l, ht_l, zt_l)]
            for s_pts, s_nrm in [
                ([vb_l[1], vb_l[2], vt_l[2], vt_l[1]], (inv_s2, 0.0, inv_s2)),
                ([vb_l[2], vb_l[3], vt_l[3], vt_l[2]], (0.0, inv_s2, inv_s2)),
                ([vb_l[3], vb_l[0], vt_l[0], vt_l[3]], (-inv_s2, 0.0, inv_s2)),
                ([vb_l[0], vb_l[1], vt_l[1], vt_l[0]], (0.0, -inv_s2, inv_s2)),
            ]:
                prims.append(("poly", s_pts, "", "#EAEAEA", {"layer": 8, "sub_order": 0, "normal": s_nrm, "cull_mode": "none", "line_width": 1.0}))
            prims.append(("poly", vt_l, "", "#EAEAEA", {"layer": 8, "sub_order": 0, "normal": (0.0, 0.0, 1.0), "cull_mode": "none", "line_width": 1.0}))

        z_ax_uv = 21.4 if show_lid else zt + 1.6
        prims.append(("line", (0, 0, z_ax_uv), (12, 0, z_ax_uv), "#FF2E2E", 1.5, {"layer": 8, "sub_order": 2}))
        prims.append(("line", (0, 0, z_ax_uv), (0, 12, z_ax_uv), "#FFD700", 1.5, {"layer": 8, "sub_order": 2}))
        prims.append(("line", (0, 0, z_ax_uv), (0, 0, z_ax_uv + 10.0), "#FFFFFF", 1.5, {"layer": 8, "sub_order": 2}))

    prims.append(("sun", sun_pos, 4.2, {"layer": 9}))
    return prims


def prepare_3d_render_list(prims, yaw_deg, pitch_deg, zoom, cx2, cy2, min_sun_r=8.0):
    """
    Project 3D primitives with Z-up orthographic projection, apply exact backface culling
    and hollow-housing cutaway classification, and return items sorted cleanly back-to-front
    by (effective_layer, group_depth, sub_order, face_depth).
    """
    yaw_r = math.radians(yaw_deg)
    pitch_r = math.radians(pitch_deg)
    cy_a, sy_a = math.cos(yaw_r), math.sin(yaw_r)
    cp_a, sp_a = math.cos(pitch_r), math.sin(pitch_r)
    cam_dir = (-sy_a * cp_a, -cy_a * cp_a, sp_a)

    def project(pt3):
        x, y, z = pt3
        x1 = x * cy_a - y * sy_a
        y1 = x * sy_a + y * cy_a
        screen_up = y1 * sp_a + z * cp_a
        depth = -y1 * cp_a + z * sp_a
        return (cx2 + x1 * zoom, cy2 - screen_up * zoom, depth)

    def map_layer(raw_layer):
        if pitch_deg >= 0.0:
            return raw_layer
        # Invert vertical stacking when inspecting the underside of the base flange
        return {9: -1, 0: 7, 1: 5, 2: 4, 3: 3, 6: 1, 7: 0}.get(raw_layer, 6)

    render_list = []
    for item in prims:
        kind = item[0]
        if kind == "poly":
            pts3, fcol, ecol = item[1], item[2], item[3]
            meta = item[4] if len(item) > 4 else {}
            p_nrm = meta.get("parent_normal")
            if p_nrm is not None:
                p_facing = p_nrm[0] * cam_dir[0] + p_nrm[1] * cam_dir[1] + p_nrm[2] * cam_dir[2]
                if p_facing <= 1e-6:
                    continue
            cull_mode = meta.get("cull_mode", "none")
            nrm = meta.get("normal", (0.0, 0.0, 1.0))
            facing = nrm[0] * cam_dir[0] + nrm[1] * cam_dir[1] + nrm[2] * cam_dir[2]
            raw_layer = meta.get("layer", 3)
            lw = meta.get("line_width", 1.1)

            if cull_mode in ("solid", "front_only"):
                if facing <= 1e-6:
                    continue
            elif cull_mode == "shell":
                if facing >= -1e-6:
                    # Front housing wall facing viewer -> transparent cutaway wireframe
                    raw_layer = 8
                    fcol = ""
                else:
                    # Rear inner wall behind cavity -> solid dark fill
                    raw_layer = 1

            p2 = [project(p) for p in pts3]
            z_avg = sum(p[2] for p in p2) / len(p2)
            g_center = meta.get("group_center")
            g_depth = project(g_center)[2] if g_center is not None else z_avg
            sort_key = (map_layer(raw_layer), g_depth, meta.get("sub_order", 0), z_avg)
            render_list.append((sort_key, "poly", [(p[0], p[1]) for p in p2], fcol, ecol, lw))
        elif kind == "line":
            p1, p2, lcol, lw = item[1], item[2], item[3], item[4]
            meta = item[5] if len(item) > 5 else {}
            q1 = project(p1)
            q2 = project(p2)
            z_avg = 0.5 * (q1[2] + q2[2])
            sort_key = (map_layer(meta.get("layer", 9)), z_avg, meta.get("sub_order", 0), z_avg)
            render_list.append((sort_key, "line", (q1[0], q1[1]), (q2[0], q2[1]), lcol, lw))
        elif kind == "sun":
            sp, sr = item[1], item[2]
            meta = item[3] if len(item) > 3 else {}
            qs = project(sp)
            sort_key = (map_layer(meta.get("layer", 9)), qs[2], 10, qs[2])
            render_list.append((sort_key, "sun", (qs[0], qs[1]), max(min_sun_r, sr * zoom)))

    render_list.sort(key=lambda t: t[0])
    return render_list


# =============================================================================
# ELECTRICAL WIRING SCHEMATIC RENDERER (CANVAS & PDF VECTOR COMPATIBLE)
# =============================================================================
def draw_wiring_schematic(draw_api, sensor_idx, lang, w, h, theme="dark"):
    """
    Draw crisp Dark or Light electrical wiring & conditioning schematic using an
    abstract drawing adapter `draw_api` (supports both tk.Canvas and VectorUnicodePDF).
    PDF export calls with default theme='dark' to keep pure-black pages.
    """
    is_ru = (lang == "RU")
    is_light = (theme == "light")
    if is_light:
        c_outer = "#F8FAFC"
        c_block = "#FFFFFF"
        c_box = "#F8FAFC"
        c_box_red = "#FEF2F2"
        c_box_neu = "#F1F5F9"
        c_box_amb = "#FFFBEB"
        c_pin_bg = "#FFFBEB"
        c_av_bg = "#F8FAFC"
        c_av_red = "#FEF2F2"
        c_txt = "#0F172A"
        c_dim = "#475569"
        c_gold = "#9A5B00"
        c_red = "#B91C1C"
        c_red_ln = "#DC2626"
        c_wire_w = "#334155"
        c_violet = "#7E22CE"
    else:
        c_outer = "#080808"
        c_block = "#111111"
        c_box = "#161616"
        c_box_red = "#2B0000"
        c_box_neu = "#1A1A1A"
        c_box_amb = "#2A2200"
        c_pin_bg = "#000000"
        c_av_bg = "#181818"
        c_av_red = "#2A0000"
        c_txt = "#FFFFFF"
        c_dim = "#B8B8B8"
        c_gold = "#FFD700"
        c_red = "#FF2E2E"
        c_red_ln = "#CC1111"
        c_wire_w = "#FFFFFF"
        c_violet = "#D699FF"

    draw_api.clear()
    draw_api.rect(4, 4, w - 8, h - 8, fill=c_outer, stroke=c_gold, lw=1.5)

    titles = {
        0: ("СХЕМА ПОДКЛЮЧЕНИЯ: 4× OPR2101 (4-ЩЕЛЕВАЯ, ЖГУТ 2×3)" if is_ru else "WIRING SCHEMATIC: 4× OPR2101 (4-SLIT DIFF, 2×3 HARNESS)"),
        1: ("СХЕМА ПОДКЛЮЧЕНИЯ: 4× OPR2101 (6-ПИКСЕЛЬНАЯ, 28 КОНТ.)" if is_ru else "WIRING SCHEMATIC: 4× OPR2101 (6-PIXEL CENTROID, 28-PIN)"),
        2: ("СХЕМА ПОДКЛЮЧЕНИЯ: 4× VEML4031 (ПИРАМИДА, 2× I²C + LCL)" if is_ru else "WIRING SCHEMATIC: 4× VEML4031 (PYRAMID, DUAL I²C + LCL)"),
        3: ("СХЕМА ПОДКЛЮЧЕНИЯ: HAMAMATSU S5980 (4-КВАДР., ЖГУТ 2×3)" if is_ru else "WIRING SCHEMATIC: HAMAMATSU S5980 (QUAD-PIN, 2×3 HARNESS)"),
        4: ("СХЕМА ПОДКЛЮЧЕНИЯ: ФД-19КК (4-КВАДР. ТО-КОРПУС, ЖГУТ 2×3)" if is_ru else "WIRING SCHEMATIC: FD-19KK (4-QUAD TO-CAN, 2×3 HARNESS)"),
        5: ("СХЕМА ПОДКЛЮЧЕНИЯ: TCD1254GFG (N-ЩЕЛЕВОЙ ПЗС, ЖГУТ 2×6)" if is_ru else "WIRING SCHEMATIC: TCD1254GFG (N-SLIT LINEAR CCD, 2×6 HARNESS)"),
        6: ("СХЕМА ПОДКЛЮЧЕНИЯ: 4× AS7331-AQF (УФ-ПИРАМИДА, 1× I²C + LCL)" if is_ru else "WIRING SCHEMATIC: 4× AS7331-AQF (UV PYRAMID, SINGLE I²C + LCL)"),
    }
    draw_api.text(14, 18, titles[sensor_idx], color=c_gold, size=10, bold=True)
    draw_api.line(12, 34, w - 12, 34, color=c_red_ln, lw=1.2)

    lx0, ly0, lw, lh = 16, 48, int(w * 0.43), h - 92
    draw_api.rect(lx0, ly0, lw, lh, fill=c_block, stroke=c_wire_w, lw=1.3)
    draw_api.text(lx0 + 8, ly0 + 14, "ГОЛОВКА СД (ВНЕШНЯЯ)" if is_ru else "EXTERNAL SENSOR HEAD", color=c_gold, size=9, bold=True)

    rx0, ry0, rw, rh = int(w * 0.56), 48, int(w * 0.41), h - 92
    draw_api.rect(rx0, ry0, rw, rh, fill=c_block, stroke=c_gold, lw=1.3)
    draw_api.text(rx0 + 8, ry0 + 14, "ПРИБОРНЫЙ ОТСЕК КА (ТИУ/АЦП)" if is_ru else "SPACECRAFT AVIONICS (TIA/ADC)", color=c_gold, size=9, bold=True)

    mx = int(w * 0.495)
    draw_api.line(mx, ly0 + 20, mx, ly0 + lh - 10, color=c_red, lw=1.0, dashed=True)
    draw_api.text(mx - 22, ly0 + lh + 12, "ЭКРАН / SHIELD" if is_ru else "SHIELDED CABLE", color=c_red, size=8, bold=False)

    if sensor_idx in (0, 3, 4):
        if sensor_idx == 0:
            ch_names = ["OPR1 (X+, 6×PIN)", "OPR2 (X-, 6×PIN)", "OPR3 (Y+, 6×PIN)", "OPR4 (Y-, 6×PIN)", "COM (VR = 0 В)", "Pt1000 (0805)"]
            pin_labels = ["P1: X+", "P2: X-", "P3: Y+", "P4: Y-", "P5: COM", "P6: PT"]
            rf_ru, rf_en = "3.3к", "3.3k"
        elif sensor_idx == 3:
            ch_names = ["Quad A (-X,+Y)", "Quad B (+X,+Y)", "Quad C (+X,-Y)", "Quad D (-X,-Y)", "Cathode (VR=0 В)", "Pt1000 (0805)"]
            pin_labels = ["P1: QA", "P2: QB", "P3: QC", "P4: QD", "P5: COM", "P6: PT"]
            rf_ru, rf_en = "3.3к", "3.3k"
        else:
            ch_names = (
                ["ФД-19КК Квадр. A (-X,+Y)", "ФД-19КК Квадр. B (+X,+Y)", "ФД-19КК Квадр. C (+X,-Y)", "ФД-19КК Квадр. D (-X,-Y)", "Общий катод (К5, 0В)", "Pt1000 (0805, ≤60°C)"]
                if is_ru
                else ["FD-19KK Quad A (-X,+Y)", "FD-19KK Quad B (+X,+Y)", "FD-19KK Quad C (+X,-Y)", "FD-19KK Quad D (-X,-Y)", "Common Cathode (K5, 0V)", "Pt1000 (0805, ≤60°C)"]
            )
            pin_labels = ["P1: QA", "P2: QB", "P3: QC", "P4: QD", "P5: COM", "P6: PT"]
            rf_ru, rf_en = "8.2к", "8.2k"
        step_y = (lh - 55) // 6
        for i in range(6):
            yy = ly0 + 44 + i * step_y
            box_c = c_box_red if i < 4 else (c_box_neu if i == 4 else c_box_amb)
            bdr_c = c_red if i < 4 else (c_wire_w if i == 4 else c_gold)
            draw_api.rect(lx0 + 10, yy - 13, lw - 62, 26, fill=box_c, stroke=bdr_c, lw=1.1)
            draw_api.text(lx0 + 15, yy, ch_names[i], color=c_txt, size=8, bold=False)

            px_pin = lx0 + lw - 46
            draw_api.rect(px_pin, yy - 9, 44, 18, fill=c_pin_bg, stroke=c_gold, lw=1.0)
            draw_api.text(px_pin + 4, yy, pin_labels[i], color=c_gold, size=7.5, bold=True)

            wire_c = c_gold if i < 4 else (c_wire_w if i == 4 else c_red)
            draw_api.line(px_pin + 44, yy, rx0 + 10, yy, color=wire_c, lw=1.4)

            if i < 4:
                draw_api.rect(rx0 + 10, yy - 13, rw - 20, 26, fill=c_av_bg, stroke=c_gold, lw=1.1)
                lbl_rx = f"ТИУ Rf={rf_ru} + АЦП16[{i}]" if is_ru else f"TIA Rf={rf_en} + ADC16[{i}]"
                draw_api.text(rx0 + 16, yy, lbl_rx, color=c_txt, size=8, bold=False)
            elif i == 4:
                draw_api.rect(rx0 + 10, yy - 13, rw - 20, 26, fill=c_av_bg, stroke=c_wire_w, lw=1.1)
                lbl_rx = "Виртуальный 0 В (AGND)" if is_ru else "Virtual 0V Ref (AGND)"
                draw_api.text(rx0 + 16, yy, lbl_rx, color=c_txt, size=8, bold=False)
            else:
                draw_api.rect(rx0 + 10, yy - 13, rw - 20, 26, fill=c_av_red, stroke=c_red, lw=1.1)
                lbl_rx = "Ист. тока 0.5мА + АЦП16" if is_ru else "0.5mA I-Src + ADC16[4]"
                draw_api.text(rx0 + 16, yy, lbl_rx, color=c_gold, size=8, bold=False)

    elif sensor_idx == 1:
        groups = [
            ("X_PRI (1-2-2-1, 1.00мм)", "R1[1..4]+R2[1..2]", "MUX8_A -> ТИУ_A -> АЦП16", c_gold),
            ("Y_PRI (1-2-2-1, 1.00мм)", "R1[5..8]+R2[3..4]", "MUX8_A -> ТИУ_A -> АЦП16", c_gold),
            ("X_RED (Резерв 6 эл.)", "R1[9..12]+R2[5..6]", "MUX8_B -> ТИУ_B -> АЦП16", c_red),
            ("Y_RED (Резерв 6 эл.)", "R1[13..16]+R2[7..8]", "MUX8_B -> ТИУ_B -> АЦП16", c_red),
            ("COM_PRI / COM_RED", "R3[+45°] / R3[-135°]", "Раздельные шины AGND_A/B", c_wire_w),
            ("Pt1000_1 / Pt1000_2", "R3[-45°] / R3[+135°]", "2× канала термоконтроля", c_gold),
        ]
        step_y = (lh - 55) // 6
        for i, (g_src, g_pin, g_dst, col) in enumerate(groups):
            yy = ly0 + 44 + i * step_y
            draw_api.rect(lx0 + 10, yy - 14, lw - 20, 28, fill=c_box, stroke=col, lw=1.1)
            draw_api.text(lx0 + 14, yy - 4, g_src, color=c_txt, size=8, bold=True)
            draw_api.text(lx0 + 14, yy + 7, f"Жгут Ø6.4: {g_pin}", color=col, size=7.2, bold=False)

            draw_api.line(lx0 + lw - 10, yy, rx0 + 10, yy, color=col, lw=1.5)

            draw_api.rect(rx0 + 10, yy - 14, rw - 20, 28, fill=c_box, stroke=col, lw=1.1)
            draw_api.text(rx0 + 14, yy, g_dst, color=c_txt, size=8, bold=False)

    elif sensor_idx == 2:
        rows = [
            ("VEML4031X00 (+X, 0x29)", "VDD_X1 + C1(100нФ)", "LCL Ключ #1 (10мА, 200мс)", c_gold),
            ("VEML40311X00 (-X, 0x10)", "VDD_X2 + C2(100нФ)", "LCL Ключ #2 (10мА, 200мс)", c_gold),
            ("Шина I²C_X (SDA/SCL)", "2× 220 Ом (0603)", "Изолятор I²C_X -> МК КА", c_wire_w),
            ("VEML4031X00 (+Y, 0x29)", "VDD_Y1 + C3(100нФ)", "LCL Ключ #3 (10мА, 200мс)", c_red),
            ("VEML40311X00 (-Y, 0x10)", "VDD_Y2 + C4(100нФ)", "LCL Ключ #4 (10мА, 200мс)", c_red),
            ("Шина I²C_Y + Pt1000", "2× 220 Ом + RTD", "Изолятор I²C_Y + АЦП Pt1000", c_wire_w),
        ]
        step_y = (lh - 55) // 6
        for i, (s_lbl, p_lbl, d_lbl, col) in enumerate(rows):
            yy = ly0 + 44 + i * step_y
            draw_api.rect(lx0 + 10, yy - 14, lw - 20, 28, fill=c_box, stroke=col, lw=1.1)
            draw_api.text(lx0 + 14, yy - 4, s_lbl, color=c_txt, size=8, bold=True)
            draw_api.text(lx0 + 14, yy + 7, p_lbl, color=col, size=7.2, bold=False)

            draw_api.line(lx0 + lw - 10, yy, rx0 + 10, yy, color=col, lw=1.5)

            draw_api.rect(rx0 + 10, yy - 14, rw - 20, 28, fill=c_box, stroke=col, lw=1.1)
            draw_api.text(rx0 + 14, yy, d_lbl, color=c_txt, size=8, bold=False)

    elif sensor_idx == 5:
        rows = (
            [
                ("TCD1254GFG OS (Видео)", "Буфер OPA350 (50 Ом)", "OPA388 ФНЧ + АЦП (SPI/I²C)", c_gold),
                ("Тактовые SH / ICG", "Пин 3, 4 (3.3 В КМОП)", "Таймер МК КА (74HC04 буфер)", c_wire_w),
                ("Мастер-такт fM (2 МГц)", "Пин 2 (50% скваж.)", "ШИМ МК КА -> 33 Ом демпфер", c_wire_w),
                ("Питание +3.3 В (AD/OD)", "Пин 11,12 + 2×100нФ", "LCL Ключ (30мА, 200мс) + FB1", c_red),
                ("Подогреватель 1206 (22 Ом)", "Теневая фаза (-35°C)", "ШИМ-ключ ТЕРМ (≤ +60°C)", c_red),
                ("Pt1000 (0805) + AGND", "Защита ≤ +60°C (CCD)", "IDAC 250мкА -> АЦП Pt1000", c_gold),
            ]
            if is_ru
            else [
                ("TCD1254GFG OS (Video)", "OPA350 Buffer (50 Ω)", "OPA388 LPF + ADC (SPI/I²C)", c_gold),
                ("SH / ICG Clocks", "Pin 3, 4 (3.3V CMOS)", "S/C MCU Timer (74HC04 Drv)", c_wire_w),
                ("Master Clock fM (2 MHz)", "Pin 2 (50% duty)", "MCU PWM -> 33 Ω Series Damp", c_wire_w),
                ("Supply +3.3V (AD/OD)", "Pin 11,12 + 2×100nF", "LCL Switch (30mA/200ms)+FB1", c_red),
                ("1206 Shadow Heater (22 Ω)", "Eclipse Warm-up (-35°C)", "Thermal PWM Switch (≤+60°C)", c_red),
                ("Pt1000 (0805) + AGND", "Guard ≤ +60°C (CCD)", "IDAC 250µA -> Pt1000 ADC", c_gold),
            ]
        )
        step_y = (lh - 55) // 6
        for i, (s_lbl, p_lbl, d_lbl, col) in enumerate(rows):
            yy = ly0 + 44 + i * step_y
            draw_api.rect(lx0 + 10, yy - 14, lw - 20, 28, fill=c_box, stroke=col, lw=1.1)
            draw_api.text(lx0 + 14, yy - 4, s_lbl, color=c_txt, size=8, bold=True)
            draw_api.text(lx0 + 14, yy + 7, p_lbl, color=col, size=7.2, bold=False)
            draw_api.line(lx0 + lw - 10, yy, rx0 + 10, yy, color=col, lw=1.5)
            draw_api.rect(rx0 + 10, yy - 14, rw - 20, 28, fill=c_box, stroke=col, lw=1.1)
            draw_api.text(rx0 + 14, yy, d_lbl, color=c_txt, size=8, bold=False)

    else:
        rows = (
            [
                ("AS7331-AQF (+X, 0x74)", "A1=0,A0=0 | REXT 3.3M", "LCL #1 (10мА) + Общ. I²C", c_violet),
                ("AS7331-AQF (+Y, 0x75)", "A1=0,A0=1 | REXT 3.3M", "LCL #2 (10мА) + Общ. I²C", c_violet),
                ("AS7331-AQF (-X, 0x76)", "A1=1,A0=0 | REXT 3.3M", "LCL #3 (10мА) + Общ. I²C", c_gold),
                ("AS7331-AQF (-Y, 0x77)", "A1=1,A0=1 | REXT 3.3M", "LCL #4 (10мА) + Общ. I²C", c_gold),
                ("Единая шина I²C (400 кГц)", "SDA/SCL + 2×220 Ом", "Изолятор ISO1540 -> МК КА", c_wire_w),
                ("Pt1000 (0805, вершина)", "КУ-1 кварц (без Ce!)", "I²C АЦП ADS122C04 (0x40)", c_red),
            ]
            if is_ru
            else [
                ("AS7331-AQF (+X, 0x74)", "A1=0,A0=0 | REXT 3.3M", "LCL #1 (10mA) + Single I²C", c_violet),
                ("AS7331-AQF (+Y, 0x75)", "A1=0,A0=1 | REXT 3.3M", "LCL #2 (10mA) + Single I²C", c_violet),
                ("AS7331-AQF (-X, 0x76)", "A1=1,A0=0 | REXT 3.3M", "LCL #3 (10mA) + Single I²C", c_gold),
                ("AS7331-AQF (-Y, 0x77)", "A1=1,A0=1 | REXT 3.3M", "LCL #4 (10mA) + Single I²C", c_gold),
                ("Single I²C Bus (400 kHz)", "SDA/SCL + 2×220 Ω", "ISO1540 Isolator -> S/C MCU", c_wire_w),
                ("Pt1000 (0805, Top Hub)", "KU-1 Silica (No Ce!)", "I²C ADC ADS122C04 (0x40)", c_red),
            ]
        )
        step_y = (lh - 55) // 6
        for i, (s_lbl, p_lbl, d_lbl, col) in enumerate(rows):
            yy = ly0 + 44 + i * step_y
            draw_api.rect(lx0 + 10, yy - 14, lw - 20, 28, fill=c_box, stroke=col, lw=1.1)
            draw_api.text(lx0 + 14, yy - 4, s_lbl, color=c_txt, size=8, bold=True)
            draw_api.text(lx0 + 14, yy + 7, p_lbl, color=col, size=7.2, bold=False)
            draw_api.line(lx0 + lw - 10, yy, rx0 + 10, yy, color=col, lw=1.5)
            draw_api.rect(rx0 + 10, yy - 14, rw - 20, 28, fill=c_box, stroke=col, lw=1.1)
            draw_api.text(rx0 + 14, yy, d_lbl, color=c_txt, size=8, bold=False)

    note = (
        "Примечание: вся активная электроника (ТИУ, АЦП, ключи LCL, изоляторы I²C) вынесена в экранированный отсек КА."
        if is_ru
        else "Note: All active electronics (TIA, ADC, LCL switches, I2C isolators) are located inside the shielded S/C bay."
    )
    draw_api.text(14, h - 22, note, color=c_dim, size=8, bold=False)


# =============================================================================
# FULL ELECTRICAL CIRCUIT SCHEMATIC (E3) GENERATOR (OPA388 + ADS124S08 / ADS122C04)
# =============================================================================
def get_circuit_schematic_spec(sensor_idx, adc_interface, lang):
    """Return structured metadata, ADC selection, and notes for the generated E3 schematic."""
    is_ru = (lang == "RU")
    is_digital = (sensor_idx in (2, 6))
    eff_iface = "I2C" if is_digital else ("I2C" if adc_interface == "I2C" else "SPI")

    if sensor_idx == 6:
        return {
            "is_digital": True,
            "effective_interface": "I2C",
            "adc_chip": "TI ADS122C04 (I²C, 0x40)",
            "title": (
                "ПРИНЦИПИАЛЬНАЯ СХЕМА (Э3): 4× AS7331-AQF (ЕДИНАЯ I²C 0x74..0x77) + ADS122C04 (Pt1000)"
                if is_ru
                else "ELECTRICAL SCHEMATIC (E3): 4× AS7331-AQF (SINGLE I²C 0x74..0x77) + ADS122C04 (Pt1000)"
            ),
            "subtitle": (
                "Питание +3.3 В | 1 шина I²C без мультиплексора (0x74..0x77) + 4× LCL + REXT 3.3 МОм | 24-бит I²C АЦП ADS122C04 (Pt1000)"
                if is_ru
                else "Supply +3.3 V | Single Zero-MUX I²C Bus (0x74..0x77) + 4× LCL + REXT 3.3 MΩ | 24-bit I²C ADC ADS122C04 (Pt1000)"
            ),
            "pga_hint": "AS7331 UVC: GAIN 128×, 64 ms | Pt1000: PGA 1× (250 µA)",
            "notes": (
                [
                    "1. 4× ams OSRAM AS7331-AQF на одной шине I²C (0x74 +X, 0x75 +Y, 0x76 -X, 0x77 -Y) через пины A1/A0 — мультиплексор не нужен.",
                    "2. Каждый датчик имеет опорный резистор REXT = 3.3 МОм (1%), 2× 100 нФ (VDDA/VDDD) и отдельный ключ LCL (10 мА, 200 мс) от SEL.",
                    "3. Окна из синтетического УФ-кварца КУ-1/JGS1 (БЕЗ церия!) пропускают UVC 240–280 нм, обнуляя ошибку альбедо Земли на НОО.",
                    "4. Pt1000 (0805) на вершине пирамиды оцифровывается логометрически по I²C АЦП TI ADS122C04 (0x40): IDAC1 (250 мкА) -> R_REF (2.49 кОм).",
                ]
                if is_ru
                else [
                    "1. All 4× ams OSRAM AS7331-AQF share a single I²C bus (0x74 +X, 0x75 +Y, 0x76 -X, 0x77 -Y) via A1/A0 pins — zero I²C MUX needed.",
                    "2. Each sensor uses REXT = 3.3 MOhm (1%), dual 100 nF decoupling (VDDA/VDDD), and an individual LCL switch (10 mA, 200 ms).",
                    "3. Synthetic UV fused silica windows (KU-1 / JGS1, NO Cerium!) transmit UVC 240–280 nm for zero LEO Earth albedo error.",
                    "4. Top-hub Pt1000 (0805) is digitized ratiometrically by I²C ADC TI ADS122C04 (0x40): IDAC1 (250 uA) -> R_REF (2.49 kOhm).",
                ]
            ),
        }

    if is_digital:
        return {
            "is_digital": True,
            "effective_interface": "I2C",
            "adc_chip": "TI ADS122C04 (I²C, 0x40)",
            "title": (
                "ПРИНЦИПИАЛЬНАЯ СХЕМА (Э3): 4× VEML4031 (I²C) + АЦП ADS122C04 (I²C) ДЛЯ Pt1000"
                if is_ru
                else "ELECTRICAL SCHEMATIC (E3): 4× VEML4031 (I²C) + ADS122C04 (I²C ADC) FOR Pt1000"
            ),
            "subtitle": (
                "Питание +3.3 В | 2 шины I²C (0x29 / 0x10) с изоляцией + 4× ключа LCL | 24-бит I²C АЦП ADS122C04 + IDAC1 для Pt1000"
                if is_ru
                else "Supply +3.3 V | Dual Isolated I²C Buses (0x29 / 0x10) + 4× LCL Switches | 24-bit I²C ADC ADS122C04 + IDAC1 for Pt1000"
            ),
            "pga_hint": "Pt1000: PGA 1× (IDAC1 250 µA, R_REF 2.49 kΩ)",
            "notes": (
                [
                    "1. Две раздельные шины I²C (I²C_X и I²C_Y) исключают конфликт адресов 0x29 / 0x10 и обеспечивают резервирование осей.",
                    "2. Четыре ключа LCL (10 мА, 200 мс) отключают и перезапускают любой датчик при защёлкивании (SEL) на НОО.",
                    "3. Резисторы 220 Ом и изоляторы ISO1540 защищают МК КА от ЭСР; подтяжка 2.2 кОм к +3.3 В.",
                    "4. Pt1000 (0805) оцифровывается логометрически по I²C АЦП TI ADS122C04 (0x40): IDAC1 (250 мкА) -> R_REF (2.49 кОм) -> Pt1000.",
                ]
                if is_ru
                else [
                    "1. Dual isolated I²C buses (I²C_X & I²C_Y) avoid 0x29 / 0x10 address collision and isolate single-axis faults.",
                    "2. Four per-sensor LCL switches (10 mA, 200 ms) protect every VEML4031 rail against LEO heavy-ion SEL.",
                    "3. Series 220 Ohm ESD resistors and ISO1540 isolators protect the S/C MCU; 2.2 kOhm pull-ups to +3.3 V.",
                    "4. Base Pt1000 (0805) is digitized ratiometrically via I²C ADC TI ADS122C04 (0x40): IDAC1 (250 uA) -> R_REF (2.49k) -> Pt1000.",
                ]
            ),
        }

    tags = {
        0: "4× OPR2101 (4-ЩЕЛЕВАЯ)" if is_ru else "4× OPR2101 (4-SLIT DIFF)",
        1: "4× OPR2101 (6-ПИКС. + MUX 16:4)" if is_ru else "4× OPR2101 (6-PIXEL + MUX 16:4)",
        3: "HAMAMATSU S5980 (4-КВАДР.)" if is_ru else "HAMAMATSU S5980 (QUAD-PIN)",
        4: "ФД-19КК гр. А/Б (ТО-КОРПУС)" if is_ru else "FD-19KK gr. A/B (TO-CAN)",
        5: "TCD1254GFG (N-ЩЕЛЕВОЙ ПЗС)" if is_ru else "TCD1254GFG (N-SLIT LINEAR CCD)",
    }
    pga_map = {
        0: "OPR2101 (4-slit): PGA 4× / 8× (Rf = 1.00 kΩ)",
        1: "OPR2101 (6-px): PGA 8× / 16× + MUX 16:4 (GPIO0..3)",
        3: "Hamamatsu S5980: PGA 1× / 2× (Imax ~ 0.90 mA)",
        4: "ФД-19КК: PGA 4× / 8× (Imax ~ 0.36 mA, T ≤ +60°C)",
        5: "TCD1254GFG: OS Video 0–1.0V (PGA 1×/2×, fM=2MHz)",
    }
    adc_chip = "TI ADS124S08 (SPI, TQFP-32)" if eff_iface == "SPI" else "2× TI ADS122C04 (I²C, 0x40 + 0x41)"
    if sensor_idx == 5:
        return {
            "is_digital": False,
            "effective_interface": eff_iface,
            "adc_chip": adc_chip,
            "title": (
                f"ПРИНЦИПИАЛЬНАЯ СХЕМА (Э3): {tags[5]} + OPA388/OPA350 + {'ADS124S08 (SPI)' if eff_iface == 'SPI' else '2× ADS122C04 (I²C)'}"
                if is_ru
                else f"ELECTRICAL SCHEMATIC (E3): {tags[5]} + OPA388/OPA350 + {'ADS124S08 (SPI)' if eff_iface == 'SPI' else '2× ADS122C04 (I²C)'}"
            ),
            "subtitle": (
                f"Питание +3.3 В | TCD1254GFG (2500 пикс., SH/ICG/fM) + OPA350 буфер + OPA388 ФНЧ | {adc_chip} + Pt1000 + Подогрев 22 Ом"
                if is_ru
                else f"Supply +3.3 V | TCD1254GFG (2500 px, SH/ICG/fM) + OPA350 Buffer + OPA388 LPF | {adc_chip} + Pt1000 + 22 Ω Heater"
            ),
            "pga_hint": pga_map[5],
            "notes": (
                [
                    "1. Выход ПЗС OS (темновой ~2.3 В, насыщение ~1.0 В) буферизуется OPA350 и нормируется каскадом OPA388 с активным ФНЧ.",
                    "2. Тактовые сигналы SH, ICG, fM (2 МГц, 3.3 В КМОП) формируются таймерами МК КА через буфер 74HC04 и демпферы 33 Ом.",
                    "3. Тепловой контур TCD1254GFG (-25..+60°C): Pt1000 (R_REF 2.49 кОм, IDAC1 250 мкА) + теневой подогреватель 1206 (22 Ом).",
                    (
                        "4. Режим SPI: TI ADS124S08 (24-бит, SPI CRC-8) оцифровывает видео-отсчёты ПЗС (AIN0/1), VMID и канал Pt1000."
                        if eff_iface == "SPI"
                        else "4. Режим I²C: 2× TI ADS122C04 (I²C 1 МГц, CRC-16) — U3A (0x40) видео-тракт и ШИМ-монитор, U3B (0x41) — VMID и Pt1000."
                    ),
                ]
                if is_ru
                else [
                    "1. TCD1254GFG OS video (~2.3 V dark, ~1.0 V saturation) is buffered by OPA350 and conditioned by OPA388 + Active LPF.",
                    "2. CMOS 3.3 V clocks SH, ICG, fM (2 MHz) are driven from S/C MCU timers via 74HC04 buffers and 33 Ohm damping resistors.",
                    "3. Thermal guard (-25..+60 deg C): Pt1000 (R_REF 2.49 kOhm, IDAC1 250 uA) + 1206 22 Ohm shadow micro-heater.",
                    (
                        "4. SPI mode: TI ADS124S08 (24-bit, SPI CRC-8) digitizes conditioned CCD video/dark reference, VMID and Pt1000."
                        if eff_iface == "SPI"
                        else "4. I²C mode: 2x TI ADS122C04 (I²C 1 MHz, CRC-16) — U3A (0x40) CCD video channels, U3B (0x41) VMID & Pt1000."
                    ),
                ]
            ),
        }
    return {
        "is_digital": False,
        "effective_interface": eff_iface,
        "adc_chip": adc_chip,
        "title": (
            f"ПРИНЦИПИАЛЬНАЯ СХЕМА (Э3): {tags[sensor_idx]} + OPA388 (ТИУ/ФНЧ) + {'ADS124S08 (SPI)' if eff_iface == 'SPI' else '2× ADS122C04 (I²C)'}"
            if is_ru
            else f"ELECTRICAL SCHEMATIC (E3): {tags[sensor_idx]} + OPA388 (TIA/LPF) + {'ADS124S08 (SPI)' if eff_iface == 'SPI' else '2× ADS122C04 (I²C)'}"
        ),
        "subtitle": (
            f"Питание +3.3 В | Фотогальванический режим VR = 0 В (VMID = 1.650 В) | ТИУ + ФНЧ на OPA388 | {adc_chip} + IDAC для Pt1000"
            if is_ru
            else f"Supply +3.3 V | Photovoltaic Mode VR = 0 V (VMID = 1.650 V) | TIA + Active LPF on OPA388 | {adc_chip} + IDAC for Pt1000"
        ),
        "pga_hint": pga_map[sensor_idx],
        "notes": (
            [
                "1. Фотогальванический режим VR = 0 В: буфер U2 (OPA388) задаёт VMID = +1.650 В — совместим с общим катодом и общим анодом.",
                "2. ТИУ (U1A..D OPA388, Rf=1.00k 0.1%, Cf=10nF, 15.9 кГц) + активный ФНЧ 2-го пор. на OPA388 (U4A..D, 1.0k/47nF, 3.4 кГц), защита BAV199.",
                "3. Логометрический канал Pt1000 (R_REF=2.49k 0.05%, IDAC1=250 мкА, <93 мкВт) включается импульсно (1–5 Гц) без наводок.",
                (
                    "4. Режим SPI: TI ADS124S08 (24-бит, 12 кан., PGA 1–128×, ИОН 2.500 В, CRC-8) оцифровывает CH1..4, Pt1000 и управляет MUX (GPIO0..3)."
                    if eff_iface == "SPI"
                    else "4. Режим I²C: 2× TI ADS122C04 (24-бит, I²C 1 МГц, CRC-16) — U3A (0x40) оцифровывает CH1..4, U3B (0x41) — VMID, Pt1000 и AVDD/2."
                ),
            ]
            if is_ru
            else [
                "1. Photovoltaic mode VR = 0 V: U2 (OPA388) holds VMID = +1.650 V — compatible with common-cathode and common-anode photodiodes.",
                "2. Zero-drift TIA (U1A..D OPA388, Rf=1.00k 0.1%, Cf=10nF, 15.9 kHz) + 2nd-order Active LPF on OPA388 (U4A..D, 1.0k/47nF, 3.4 kHz), BAV199 ESD.",
                "3. Ratiometric Pt1000 (R_REF=2.49k 0.05%, IDAC1=250 uA, <93 uW) pulses at 1-5 Hz between photodiode reads for zero crosstalk.",
                (
                    "4. SPI mode: TI ADS124S08 (24-bit, 12-ch, PGA 1-128x, 2.500 V ref, CRC-8) digitizes CH1..4, Pt1000 and drives optional MUX (GPIO0..3)."
                    if eff_iface == "SPI"
                    else "4. I²C mode: 2x TI ADS122C04 (24-bit, I²C 1 MHz, CRC-16) — U3A (0x40) digitizes CH1..4, U3B (0x41) digitizes VMID, Pt1000 & AVDD/2."
                ),
            ]
        ),
    }


def draw_circuit_schematic(draw_api, sensor_idx, adc_interface, lang, w, h):
    """
    Draw the full Electrical Circuit Schematic (E3) scaled cleanly from a 1200x760 grid
    into either Tkinter Canvas (`TkCanvasDrawAdapter`) or Vector PDF (`PdfDrawAdapter`).
    """
    is_ru = (lang == "RU")
    spec = get_circuit_schematic_spec(sensor_idx, adc_interface, lang)

    sc = min(w / 1200.0, h / 760.0)
    ox = (w - 1200.0 * sc) * 0.5
    oy = (h - 760.0 * sc) * 0.5

    def X(v): return ox + v * sc
    def Y(v): return oy + v * sc
    def S(v): return v * sc

    def box(x, y, bw, bh, fill, stroke, lw=1.3):
        draw_api.rect(X(x), Y(y), S(bw), S(bh), fill=fill, stroke=stroke, lw=max(0.5, lw * sc))

    def ln(x1, y1, x2, y2, col, lw=1.4, dashed=False):
        draw_api.line(X(x1), Y(y1), X(x2), Y(y2), color=col, lw=max(0.5, lw * sc), dashed=dashed)

    def dot(cx, cy, col, r=3.0):
        draw_api.circle(X(cx), Y(cy), max(1.2, r * sc), fill=col, stroke=col, lw=0.5)

    def txt(x, y, s, col="#FFFFFF", size=10.5, bold=False, align="left"):
        draw_api.text(X(x), Y(y), s, color=col, size=max(4.5, size * sc), bold=bold, align=align)

    def opamp(cx, cy, sz=17, stroke="#FFD700", fill="#181400"):
        pts = [(X(cx - sz), Y(cy - sz * 0.85)), (X(cx + sz), Y(cy)), (X(cx - sz), Y(cy + sz * 0.85))]
        draw_api.poly(pts, fill=fill, stroke=stroke, lw=max(0.6, 1.3 * sc))
        txt(cx - sz + 3, cy - sz * 0.35, "-", "#FF2E2E", 9.5, True)
        txt(cx - sz + 3, cy + sz * 0.45, "+", "#FFD700", 9.5, True)

    def resistor(x, y, rw=36, rh=11, stroke="#FFD700", fill="#1A1400"):
        box(x, y - rh * 0.5, rw, rh, fill, stroke, 1.1)

    def capacitor(x, y, vertical=False, col="#66D9EF"):
        if vertical:
            ln(x - 8, y - 3, x + 8, y - 3, col, 1.6)
            ln(x - 8, y + 3, x + 8, y + 3, col, 1.6)
        else:
            ln(x - 3, y - 8, x - 3, y + 8, col, 1.6)
            ln(x + 3, y - 8, x + 3, y + 8, col, 1.6)

    def gnd_sym(x, y, col="#B8B8B8"):
        ln(x, y, x, y + 8, col, 1.1)
        ln(x - 9, y + 8, x + 9, y + 8, col, 1.4)
        ln(x - 6, y + 12, x + 6, y + 12, col, 1.2)
        ln(x - 3, y + 16, x + 3, y + 16, col, 1.0)

    draw_api.clear()
    box(8, 8, 1184, 744, "#080808", "#FFD700", 1.7)
    box(14, 14, 1172, 54, "#111111", "#CC1111", 1.3)
    txt(28, 34, spec["title"], "#FFD700", 14.0, True)
    txt(28, 54, spec["subtitle"], "#D4D4D4", 10.0, False)

    if spec["is_digital"]:
        is_as = (sensor_idx == 6)
        box(22, 82, 236, 520, "#0D0D0D", "#FFFFFF", 1.3)
        head_d_title = (
            ("1. ГОЛОВКА СД (4× AS7331-AQF)" if is_ru else "1. SENSOR HEAD (4× AS7331-AQF)")
            if is_as
            else ("1. ГОЛОВКА СД (4× VEML4031)" if is_ru else "1. SENSOR HEAD (4× VEML4031)")
        )
        txt(140, 102, head_d_title, "#FFD700", 11.0, True, "center")
        txt(140, 118, "45° UV Pyramid · KU-1 Silica (No Ce)" if is_as else "45° Pyramid · ND 0.25 Cerium", "#D699FF" if is_as else "#B8B8B8", 9.0, False, "center")

        dig_rows = (
            [
                ("AS7331-AQF (+X)", "I²C 0x74 · REXT 3.3M · 2×100nF", 156, "#D699FF"),
                ("AS7331-AQF (+Y)", "I²C 0x75 · REXT 3.3M · 2×100nF", 238, "#D699FF"),
                ("AS7331-AQF (-X)", "I²C 0x76 · REXT 3.3M · 2×100nF", 320, "#FFD700"),
                ("AS7331-AQF (-Y)", "I²C 0x77 · REXT 3.3M · 2×100nF", 402, "#FFD700"),
            ]
            if is_as
            else [
                ("VEML4031X00 (+X)", "I²C_X · 0x29 · C1 100nF", 156, "#FFD700"),
                ("VEML40311X00 (-X)", "I²C_X · 0x10 · C2 100nF", 238, "#FFD700"),
                ("VEML4031X00 (+Y)", "I²C_Y · 0x29 · C3 100nF", 320, "#FF2E2E"),
                ("VEML40311X00 (-Y)", "I²C_Y · 0x10 · C4 100nF", 402, "#FF2E2E"),
            ]
        )
        for name, sub, cy, col in dig_rows:
            box(36, cy - 24, 186, 48, "#161616", col, 1.2)
            txt(129, cy - 6, name, "#FFFFFF", 10.0, True, "center")
            txt(129, cy + 12, sub, col, 8.2, False, "center")
            ln(222, cy, 294, cy, col, 1.4)
            dot(294, cy, col, 2.8)

        box(36, 496, 186, 54, "#241B00", "#FFD700", 1.2)
        txt(129, 516, "Pt1000 (0805 RTD)", "#FFD700", 10.0, True, "center")
        txt(129, 534, "763..1480 Ω (-60..+125°C)", "#E5E5E5", 8.6, False, "center")
        ln(222, 514, 294, 514, "#FFD700", 1.4)
        ln(222, 534, 294, 534, "#FFFFFF", 1.2)
        dot(294, 514, "#FFD700", 2.8)
        dot(294, 534, "#FFFFFF", 2.8)

        ln(272, 82, 272, 608, "#FF2E2E", 1.1, dashed=True)
        box(282, 118, 48, 466, "#121212", "#666666", 1.0)
        txt(306, 134, "J1", "#FFD700", 10.0, True, "center")
        txt(306, 574, "SHLD", "#FF2E2E", 8.2, True, "center")

        box(350, 82, 344, 346, "#0D0D0D", "#FFD700", 1.3)
        txt(522, 102, ("2. ЕДИНАЯ ШИНА I²C И 4× LCL (SEL)" if is_ru else "2. SINGLE I²C ISOLATOR & 4× LCL (SEL)") if is_as else ("2. ИЗОЛЯЦИЯ I²C И 4× LCL (SEL)" if is_ru else "2. I²C ISOLATORS & 4× LCL (SEL)"), "#FFD700", 10.5, True, "center")

        box(368, 132, 308, 118, "#141414", "#D699FF" if is_as else "#FFD700", 1.1)
        txt(522, 149, "Single I²C (0x74..0x77, 400 kHz, Zero-MUX)" if is_as else "I²C_X (SDA_X, SCL_X) + LCL #1, #2", "#D699FF" if is_as else "#FFD700", 9.0, True, "center")
        ln(330, 156, 384, 156, "#D699FF" if is_as else "#FFD700", 1.3)
        ln(330, 238, 384, 238, "#D699FF" if is_as else "#FFD700", 1.3)
        resistor(384, 174, 38, 11, "#FFD700")
        txt(403, 163, "220 Ω", "#D4D4D4", 8.2, False, "center")
        box(444, 160, 132, 42, "#1E1800", "#FFD700", 1.1)
        txt(510, 177, "ISO1540 / TCA9517", "#FFFFFF", 8.8, True, "center")
        txt(510, 192, "Pull-up 2.2 kΩ", "#FFD700", 8.2, False, "center")
        box(444, 210, 214, 30, "#2B0000", "#FF2E2E", 1.0)
        txt(551, 228, "LCL #1, #2 (10 мА / 200 мс) -> +X, +Y" if is_as else "2× LCL (10 мА / 200 мс) -> VDD_X1,X2", "#FFFFFF", 8.2, False, "center")
        ln(422, 174, 444, 174, "#FFD700", 1.3)
        ln(576, 180, 1020, 180, "#D699FF" if is_as else "#FFD700", 1.5)

        box(368, 266, 308, 144, "#141414", "#FFD700" if is_as else "#FF2E2E", 1.1)
        txt(522, 283, "LCL #3, #4 (-X 0x76, -Y 0x77) + SYNCH" if is_as else "I²C_Y (SDA_Y, SCL_Y) + LCL #3, #4", "#FFD700" if is_as else "#FF2E2E", 9.0, True, "center")
        ln(330, 320, 384, 320, "#FFD700" if is_as else "#FF2E2E", 1.3)
        ln(330, 402, 384, 402, "#FFD700" if is_as else "#FF2E2E", 1.3)
        resistor(384, 316, 38, 11, "#FFD700" if is_as else "#FF2E2E")
        txt(403, 305, "220 Ω", "#D4D4D4", 8.2, False, "center")
        box(444, 302, 132, 42, "#1E1800" if is_as else "#2B0000", "#FFD700" if is_as else "#FF2E2E", 1.1)
        txt(510, 319, "BAV199 + SYNCH" if is_as else "ISO1540 / TCA9517", "#FFFFFF", 8.6, True, "center")
        txt(510, 334, "READY / INT Flags" if is_as else "Pull-up 2.2 kΩ", "#FFD700", 8.2, False, "center")
        box(444, 356, 214, 34, "#2B0000", "#FF2E2E", 1.0)
        txt(551, 376, "LCL #3, #4 (10 мА / 200 мс) -> -X, -Y" if is_as else "2× LCL (10 мА / 200 мс) -> VDD_Y1,Y2", "#FFFFFF", 8.2, False, "center")
        ln(422, 316, 444, 316, "#FFD700" if is_as else "#FF2E2E", 1.3)
        ln(576, 322, 1020, 322, "#FFD700" if is_as else "#FF2E2E", 1.5)

        box(350, 444, 344, 158, "#0D0D0D", "#FFD700", 1.3)
        txt(522, 464, "3. ТРАКТ Pt1000 (HIGH-SIDE R_REF)" if is_ru else "3. Pt1000 RATIOMETRIC FRONT-END", "#FFD700", 10.5, True, "center")
        ln(330, 514, 378, 514, "#FFD700", 1.4)
        ln(330, 534, 694, 534, "#FFFFFF", 1.2)
        box(378, 502, 56, 24, "#2B0000", "#FF2E2E", 1.0)
        txt(406, 517, "BAV199", "#FFFFFF", 8.2, True, "center")
        ln(434, 514, 468, 514, "#FFD700", 1.3)
        resistor(468, 514, 54, 13, "#FFD700")
        txt(495, 500, "R_REF 2.49k", "#FFD700", 8.5, True, "center")
        ln(522, 514, 560, 514, "#FFD700", 1.3)
        resistor(560, 514, 44, 12, "#FFFFFF")
        txt(582, 500, "1.0k", "#FFFFFF", 8.2, False, "center")
        ln(604, 514, 718, 514, "#FFD700", 1.4)
        ln(636, 514, 636, 550, "#66D9EF", 1.1)
        capacitor(636, 554, True, "#66D9EF")
        gnd_sym(636, 558, "#B8B8B8")
        txt(522, 588, "IDAC1 (250 µA) -> R_REF (2.49k) -> Pt1000 -> AGND", "#E5E5E5", 8.8, False, "center")

        box(718, 366, 260, 236, "#10141A", "#FFD700", 1.5)
        txt(848, 388, "4. I²C АЦП U3 — TI ADS122C04" if is_ru else "4. I²C ADC U3 — TI ADS122C04", "#FFD700", 11.0, True, "center")
        txt(848, 406, "TSSOP-16 · 24-bit · I²C Addr 0x40", "#D4D4D4", 8.8, False, "center")
        txt(848, 422, "2× IDAC · PGA 1–128× · CRC-16", "#B8B8B8", 8.5, False, "center")
        txt(728, 464, "REFP / AIN0 (IDAC1)", "#FFD700", 8.8, True)
        txt(728, 492, "REFN / AIN1 (PT+)", "#FFD700", 8.8, True)
        txt(728, 518, "AIN2 (PT- / AGND)", "#FFFFFF", 8.8, False)
        txt(728, 544, "AIN3 (AVDD / 2)", "#B8B8B8", 8.8, False)
        ln(694, 514, 718, 490, "#FFD700", 1.4)
        ln(694, 534, 718, 516, "#FFFFFF", 1.2)
        ln(978, 458, 1020, 458, "#FFD700", 1.5)
        ln(978, 486, 1020, 486, "#FFD700", 1.5)
        ln(978, 514, 1020, 514, "#FF2E2E", 1.2)
        txt(972, 461, "SDA", "#FFD700", 8.8, True, "right")
        txt(972, 489, "SCL", "#FFD700", 8.8, True, "right")
        txt(972, 517, "DRDY#", "#FF2E2E", 8.8, True, "right")

        box(1020, 82, 158, 344, "#0D0D0D", "#FFFFFF", 1.3)
        txt(1099, 104, "5. МК КА (БОРТ)" if is_ru else "5. S/C MCU", "#FFD700", 11.0, True, "center")
        txt(1099, 122, "STM32 / 1906ВМ", "#D4D4D4", 9.0, False, "center")
        txt(1099, 184, "I²C1 (0x74..0x77)" if is_as else "I²C1 (X-Axis)", "#D699FF" if is_as else "#FFD700", 9.0, True, "center")
        txt(1099, 326, "SYNCH / READY" if is_as else "I²C2 (Y-Axis)", "#FFD700" if is_as else "#FF2E2E", 9.0, True, "center")
        txt(1099, 382, "LCL_EN[1..4]", "#FFFFFF", 8.6, False, "center")
        txt(1099, 400, "LCL_FLT[1..4]", "#FF2E2E", 8.6, False, "center")

        box(1020, 440, 158, 162, "#1A0808", "#FF2E2E", 1.3)
        txt(1099, 462, "6. ПИТАНИЕ +3.3 В" if is_ru else "6. POWER +3.3 V", "#FFD700", 10.0, True, "center")
        txt(1099, 486, "I²C -> ADS122C04", "#FFD700", 8.8, True, "center")
        txt(1099, 512, "+3.3V -> FB1 600Ω", "#FFFFFF", 8.6, False, "center")
        txt(1099, 536, "10 µF + 4× 100 nF", "#D4D4D4", 8.4, False, "center")
        txt(1099, 562, "AVDD / DVDD 3.3V", "#FF2E2E", 8.8, True, "center")

        box(22, 616, 1156, 126, "#0E0E0E", "#FFD700", 1.1)
        note_hdr = (
            ("ИНЖЕНЕРНЫЕ ПРИМЕЧАНИЯ (4× AS7331-AQF + I²C АЦП ADS122C04):" if is_ru else "ENGINEERING NOTES (4× AS7331-AQF + I²C ADC ADS122C04):")
            if is_as
            else ("ИНЖЕНЕРНЫЕ ПРИМЕЧАНИЯ (VEML4031 + I²C АЦП ADS122C04):" if is_ru else "ENGINEERING NOTES (VEML4031 + I²C ADC ADS122C04):")
        )
        txt(36, 636, note_hdr, "#FFD700", 10.0, True)
        for idx_n, n_txt in enumerate(spec["notes"]):
            txt(36, 658 + idx_n * 20, n_txt, "#E8E8E8", 9.0, False)
        return

    # ANALOG SENSORS (OPR2101 / S5980 / FD-19KK / TCD1254GFG + Pt1000)
    ch_labels = {
        0: ["CH1 (X+ OPR1)", "CH2 (X- OPR2)", "CH3 (Y+ OPR3)", "CH4 (Y- OPR4)"],
        1: ["CH1 (X_PRI MUX)", "CH2 (Y_PRI MUX)", "CH3 (X_RED MUX)", "CH4 (Y_RED MUX)"],
        3: ["CH1 (Quad A)", "CH2 (Quad B)", "CH3 (Quad C)", "CH4 (Quad D)"],
        4: ["CH1 (Квадр. A, К1)", "CH2 (Квадр. B, К2)", "CH3 (Квадр. C, К3)", "CH4 (Квадр. D, К4)"],
        5: ["CH1 (CCD OS Video)", "CH2 (Dark Ref OS)", "CH3 (SH / ICG / fM)", "CH4 (Heater 22 Ω)"],
    }[sensor_idx]
    head_sub = {
        0: "4× OPR2101 (4-Slit)",
        1: "4× OPR2101 (24 PIN + MUX)",
        3: "Hamamatsu S5980",
        4: "ФД-19КК гр. А/Б (TO-Can)",
        5: "Toshiba TCD1254GFG (2500 px)",
    }[sensor_idx]

    box(20, 82, 186, 518, "#0D0D0D", "#FFFFFF", 1.3)
    txt(113, 102, "1. ГОЛОВКА СД (ВНЕШН.)" if is_ru else "1. EXTERNAL HEAD", "#FFD700", 10.5, True, "center")
    txt(113, 118, head_sub, "#B8B8B8", 8.5, False, "center")

    ch_y = [176, 250, 314, 378]
    for idx_c, lbl in enumerate(ch_labels):
        cy = ch_y[idx_c]
        box(32, cy - 22, 152, 42, "#1A0808", "#FF2E2E", 1.1)
        txt(108, cy - 5, lbl, "#FFFFFF", 9.0, True, "center")
        sub_ch = (
            ("OPA350 Buf / 74HC04" if idx_c < 3 else "1206 Shadow Heater")
            if sensor_idx == 5
            else ("6×PIN -> MUX (VR=0V)" if sensor_idx == 1 else "PIN ФД (VR = 0 В)")
        )
        txt(108, cy + 12, sub_ch, "#FFD700", 8.0, False, "center")
        ln(184, cy, 242, cy, "#FFD700", 1.3)
        dot(242, cy, "#FFD700", 2.6)

    box(32, 428, 152, 34, "#141414", "#FFFFFF", 1.0)
    txt(108, 448, "AGND / CCD_GND" if sensor_idx == 5 else ("COM (Катод / Анод)" if is_ru else "COM (Cathode/Anode)"), "#FFFFFF", 8.5, True, "center")
    ln(184, 445, 242, 445, "#FFFFFF", 1.4)
    dot(242, 445, "#FFFFFF", 2.6)

    box(32, 536, 152, 48, "#241B00", "#FFD700", 1.1)
    pt_lbl = "Pt1000 (≤ +60°C)" if sensor_idx in (4, 5) else ("2× Pt1000 (0805)" if sensor_idx == 1 else "Pt1000 (0805)")
    txt(108, 554, pt_lbl, "#FFD700", 9.0, True, "center")
    txt(108, 571, "763..1480 Ω", "#E5E5E5", 8.2, False, "center")
    ln(184, 560, 242, 560, "#FFD700", 1.4)
    dot(242, 560, "#FFD700", 2.6)
    ln(32, 560, 26, 560, "#FFFFFF", 1.1)
    ln(26, 560, 26, 445, "#FFFFFF", 1.1)
    ln(26, 445, 32, 445, "#FFFFFF", 1.1)

    ln(220, 82, 220, 606, "#FF2E2E", 1.1, dashed=True)
    box(232, 118, 46, 466, "#121212", "#666666", 1.0)
    txt(255, 134, "J1 28p" if sensor_idx == 1 else "J1", "#FFD700", 9.0, True, "center")
    txt(255, 148, "Ø6.4" if sensor_idx == 1 else "MDM-9", "#B8B8B8", 7.8, False, "center")
    for idx_c, cy in enumerate(ch_y):
        txt(255, cy + 3, f"P{idx_c + 1}", "#FFD700", 8.0, True, "center")
    txt(255, 448, "P5", "#FFFFFF", 8.0, True, "center")
    txt(255, 563, "P6", "#FFD700", 8.0, True, "center")
    txt(255, 578, "P9 SH", "#FF2E2E", 7.2, True, "center")

    # 2. ESD + 4x OPA388 TIA + 4x OPA388 Active LPF
    box(296, 82, 396, 324, "#0D0D0D", "#FFD700", 1.3)
    txt(494, 100, "2. ЗАЩИТА (BAV199), 4× ТИУ И ФНЧ (OPA388)" if is_ru else "2. ESD (BAV199), 4× TIA & ACTIVE LPF (OPA388)", "#FFD700", 10.2, True, "center")
    txt(494, 115, "ТИУ: Rf=1.00k 0.1%, Cf=10nF (15.9kHz) | ФНЧ OPA388: 1.0k/47nF (3.4kHz)", "#D4D4D4", 8.0, False, "center")

    # CH1 Detailed TIA + Active LPF on OPA388
    ln(278, ch_y[0], 314, ch_y[0], "#FFD700", 1.3)
    box(314, ch_y[0] - 11, 44, 22, "#2B0000", "#FF2E2E", 1.0)
    txt(336, ch_y[0] + 2, "D1 ESD", "#FFFFFF", 7.5, True, "center")
    ln(358, ch_y[0], 402, ch_y[0], "#FFD700", 1.3)
    ln(380, ch_y[0], 380, 138, "#FFD700", 1.1)
    ln(380, 138, 404, 138, "#FFD700", 1.1)
    resistor(404, 138, 38, 10, "#FFD700")
    txt(423, 128, "Rf1 1.00k", "#FFD700", 7.6, True, "center")
    ln(442, 138, 466, 138, "#FFD700", 1.1)
    ln(392, 138, 392, 154, "#66D9EF", 1.0)
    ln(392, 154, 418, 154, "#66D9EF", 1.0)
    capacitor(422, 154, False, "#66D9EF")
    ln(426, 154, 456, 154, "#66D9EF", 1.0)
    ln(456, 154, 456, 138, "#66D9EF", 1.0)
    txt(374, 157, "Cf1 10nF", "#66D9EF", 7.2, False, "right")
    ln(466, 138, 466, ch_y[0] + 6, "#FFD700", 1.1)
    opamp(420, ch_y[0] + 6, 17, "#FFD700", "#1C1600")
    txt(420, ch_y[0] + 31, "U1A OPA388", "#FFD700", 7.6, True, "center")
    ln(403, ch_y[0] + 14, 388, ch_y[0] + 14, "#FFFFFF", 1.1)
    ln(388, ch_y[0] + 14, 388, 445, "#FFFFFF", 1.0, dashed=True)

    ln(437, ch_y[0] + 6, 480, ch_y[0] + 6, "#FFD700", 1.3)
    resistor(480, ch_y[0] + 6, 30, 10, "#FFFFFF")
    ln(510, ch_y[0] + 6, 526, ch_y[0] + 6, "#FFD700", 1.3)
    resistor(526, ch_y[0] + 6, 30, 10, "#FFFFFF")
    ln(556, ch_y[0] + 6, 608, ch_y[0] + 6, "#FFD700", 1.3)
    ln(572, ch_y[0] + 6, 572, ch_y[0] + 21, "#66D9EF", 1.0)
    capacitor(572, ch_y[0] + 24, True, "#66D9EF")
    gnd_sym(572, ch_y[0] + 27, "#B8B8B8")
    ln(518, ch_y[0] + 6, 518, 144, "#66D9EF", 1.0)
    ln(518, 144, 592, 144, "#66D9EF", 1.0)
    capacitor(596, 144, False, "#66D9EF")
    ln(600, 144, 662, 144, "#66D9EF", 1.0)
    ln(662, 144, 662, ch_y[0] + 6, "#66D9EF", 1.0)
    opamp(624, ch_y[0] + 6, 16, "#FF2E2E", "#200808")
    txt(634, ch_y[0] + 31, "U4A OPA388 (ФНЧ)", "#FF2E2E", 7.4, True, "center")
    ln(640, ch_y[0] + 6, 718, ch_y[0] + 6, "#FFD700", 1.4)

    for idx_c in (1, 2, 3):
        cy = ch_y[idx_c]
        ch_num = idx_c + 1
        ch_let = ["A", "B", "C", "D"][idx_c]
        ln(278, cy, 314, cy, "#FFD700", 1.3)
        box(314, cy - 11, 44, 22, "#2B0000", "#FF2E2E", 1.0)
        txt(336, cy + 2, f"D{ch_num} ESD", "#FFFFFF", 7.5, True, "center")
        ln(358, cy, 376, cy, "#FFD700", 1.3)
        box(376, cy - 18, 144, 36, "#181400", "#FFD700", 1.1)
        txt(448, cy - 4, f"U1{ch_let} OPA388 (ТИУ CH{ch_num})", "#FFD700", 8.2, True, "center")
        txt(448, cy + 10, "Rf=1.00k, Cf=10nF | (+)→VMID", "#D4D4D4", 7.3, False, "center")
        ln(520, cy, 540, cy, "#FFD700", 1.3)
        box(540, cy - 18, 134, 36, "#200808", "#FF2E2E", 1.1)
        txt(607, cy - 4, f"U4{ch_let} OPA388 (ФНЧ)", "#FF2E2E", 8.2, True, "center")
        txt(607, cy + 10, "1.0k / 47nF C0G (3.4kHz)", "#E5E5E5", 7.3, False, "center")
        ln(674, cy, 718, cy, "#FFD700", 1.4)

    # 3. VMID Buffer U2 (OPA388)
    box(296, 418, 396, 78, "#0D0D0D", "#FFFFFF", 1.2)
    txt(494, 435, "3. ОПОРА ВИРТУАЛЬНОГО НУЛЯ VMID = 1.650 В (U2 OPA388)" if is_ru else "3. VIRTUAL GROUND VMID = 1.650 V (U2 OPA388)", "#FFD700", 9.6, True, "center")
    txt(494, 456, "AVDD (+3.3V) -[R9 10.0k 0.1%]-+-[R10 10.0k 0.1%]- AGND", "#FFFFFF", 8.4, False, "center")
    txt(494, 476, "C9 100nF -> U2 (OPA388) + R11 10Ω / C11 100nF -> VMID = 1.650V", "#66D9EF", 8.4, True, "center")
    ln(278, 445, 296, 445, "#FFFFFF", 1.4)
    ln(692, 445, 718, 445, "#FFFFFF", 1.5)

    # 4. Ratiometric Pt1000 Channel
    box(296, 506, 396, 94, "#0D0D0D", "#FFD700", 1.2)
    txt(494, 523, "4. ЛОГОМЕТРИЧЕСКИЙ КАНАЛ Pt1000 (HIGH-SIDE R_REF)" if is_ru else "4. RATIOMETRIC Pt1000 CHANNEL (HIGH-SIDE R_REF)", "#FFD700", 9.4, True, "center")
    ln(278, 560, 314, 560, "#FFD700", 1.4)
    box(314, 550, 44, 20, "#2B0000", "#FF2E2E", 1.0)
    txt(336, 562, "D5 ESD", "#FFFFFF", 7.5, True, "center")
    ln(358, 560, 400, 560, "#FFD700", 1.3)
    resistor(400, 560, 58, 12, "#FFD700")
    txt(429, 545, "R13 2.49k 0.05%", "#FFD700", 7.6, True, "center")
    ln(458, 560, 514, 560, "#FFD700", 1.3)
    resistor(514, 560, 40, 11, "#FFFFFF")
    txt(534, 545, "R14 1.0k", "#D4D4D4", 7.4, False, "center")
    ln(554, 560, 718, 560, "#FFD700", 1.4)
    ln(584, 560, 584, 571, "#66D9EF", 1.1)
    capacitor(584, 574, True, "#66D9EF")
    txt(616, 576, "C12 47nF", "#66D9EF", 7.4, False, "center")
    txt(494, 593, "IDAC1 (250 µA) -> R_REF (2.49k) -> Pt1000 -> VMID (1.65V)", "#E5E5E5", 8.0, False, "center")

    # 5. Switchable 24-bit ADC: SPI (ADS124S08) vs I2C (2x ADS122C04)
    if spec["effective_interface"] == "SPI":
        box(718, 82, 268, 518, "#10141A", "#FFD700", 1.5)
        txt(852, 104, "5. 24-БИТ АЦП U3 — TI ADS124S08" if is_ru else "5. 24-BIT ADC U3 — TI ADS124S08", "#FFD700", 10.6, True, "center")
        txt(852, 122, "TQFP-32 · 12-ch · PGA 1–128× · 4 kSPS", "#D4D4D4", 8.4, False, "center")
        txt(852, 138, "Vref 2.500V · 2× IDAC · SPI CRC-8", "#B8B8B8", 8.2, False, "center")
        txt(726, ch_y[0] + 10, "AIN0 (CH1)", "#FFD700", 8.6, True)
        txt(726, ch_y[1] + 4, "AIN1 (CH2)", "#FFD700", 8.6, True)
        txt(726, ch_y[2] + 4, "AIN2 (CH3)", "#FFD700", 8.6, True)
        txt(726, ch_y[3] + 4, "AIN3 (CH4)", "#FFD700", 8.6, True)
        txt(726, 448, "AINCOM (VMID)", "#FFFFFF", 8.6, True)
        txt(726, 540, "REFP0 / AIN5 (IDAC1)", "#FFD700", 8.2, True)
        txt(726, 563, "REFN0 / AIN4 (PT+)", "#FFD700", 8.2, True)
        box(734, 464, 236, 44, "#0B0B0B", "#66D9EF", 1.0)
        txt(852, 480, "PGA PRESET:", "#66D9EF", 8.0, True, "center")
        txt(852, 497, spec["pga_hint"], "#FFFFFF", 7.8, False, "center")
        txt(852, 586, "GPIO0..3 -> MUX 16:4 (J3)", "#B8B8B8", 8.0, False, "center")
        for p_name, py, col in [("SCLK", 186, "#FFD700"), ("DIN (MOSI)", 226, "#FFD700"), ("DOUT (MISO)", 266, "#FFD700"), ("CS#", 306, "#FFFFFF"), ("DRDY#/RST#", 346, "#FF2E2E")]:
            txt(978, py + 3, p_name, col, 8.4, True, "right")
            ln(986, py, 1026, py, col, 1.4)
            dot(1026, py, col, 2.4)
    else:
        box(718, 82, 268, 518, "#10141A", "#66D9EF", 1.5)
        txt(852, 104, "5. АЦП I²C — 2× TI ADS122C04" if is_ru else "5. I²C ADCs — 2× TI ADS122C04", "#66D9EF", 10.6, True, "center")
        txt(852, 122, "2× TSSOP-16 · 24-bit · I²C 1 MHz · CRC-16", "#D4D4D4", 8.2, False, "center")
        box(730, 140, 244, 258, "#0C0F14", "#FFD700", 1.2)
        txt(852, 158, "U3A — ADS122C04 (Addr 0x40)", "#FFD700", 9.0, True, "center")
        txt(852, 173, "4× ТИУ/ФНЧ · PGA 1–128× · Vref 2.048V", "#B8B8B8", 7.6, False, "center")
        txt(738, ch_y[0] + 10, "AIN0 (CH1)", "#FFD700", 8.4, True)
        txt(738, ch_y[1] + 4, "AIN1 (CH2)", "#FFD700", 8.4, True)
        txt(738, ch_y[2] + 4, "AIN2 (CH3)", "#FFD700", 8.4, True)
        txt(738, ch_y[3] + 4, "AIN3 (CH4)", "#FFD700", 8.4, True)
        txt(968, 223, "SDA", "#66D9EF", 8.2, True, "right")
        txt(968, 255, "SCL", "#66D9EF", 8.2, True, "right")
        txt(968, 287, "DRDY_A#", "#FF2E2E", 8.0, True, "right")

        box(730, 412, 244, 174, "#0C0F14", "#66D9EF", 1.2)
        txt(852, 430, "U3B — ADS122C04 (Addr 0x41)", "#66D9EF", 9.0, True, "center")
        txt(852, 444, "VMID + Pt1000 (IDAC1) + AVDD/2", "#B8B8B8", 7.6, False, "center")
        txt(738, 466, "AIN0 (VMID 1.650V)", "#FFFFFF", 8.0, True)
        txt(738, 492, "REFP / AIN1 (IDAC1)", "#FFD700", 8.0, True)
        txt(738, 518, "REFN / AIN2 (PT+)", "#FFD700", 8.0, True)
        txt(738, 544, "AIN3 (AVDD/2 Mon)", "#B8B8B8", 8.0, False)
        txt(852, 570, spec["pga_hint"], "#FFFFFF", 7.4, False, "center")
        txt(968, 471, "SDA", "#66D9EF", 8.2, True, "right")
        txt(968, 499, "SCL", "#66D9EF", 8.2, True, "right")
        txt(968, 527, "DRDY_B#", "#FF2E2E", 8.0, True, "right")

        ln(718, 445, 730, 462, "#FFFFFF", 1.3)
        ln(718, 560, 730, 514, "#FFD700", 1.3)
        ln(974, 220, 1002, 220, "#66D9EF", 1.4)
        ln(974, 468, 1002, 468, "#66D9EF", 1.4)
        ln(1002, 220, 1002, 468, "#66D9EF", 1.4)
        ln(1002, 220, 1026, 220, "#66D9EF", 1.5)
        ln(974, 252, 1012, 252, "#FFD700", 1.4)
        ln(974, 496, 1012, 496, "#FFD700", 1.4)
        ln(1012, 252, 1012, 496, "#FFD700", 1.4)
        ln(1012, 252, 1026, 252, "#FFD700", 1.5)
        ln(974, 284, 1026, 284, "#FF2E2E", 1.2)
        ln(974, 524, 1008, 524, "#FF2E2E", 1.1)
        ln(1008, 524, 1008, 316, "#FF2E2E", 1.1)
        ln(1008, 316, 1026, 316, "#FF2E2E", 1.2)

    # 6. MCU & 7. Power + LCL
    box(1026, 82, 152, 316, "#0D0D0D", "#FFFFFF", 1.3)
    txt(1102, 104, "6. МК КА (БОРТ)" if is_ru else "6. S/C MCU", "#FFD700", 10.5, True, "center")
    txt(1102, 124, "STM32 / 1906ВМ", "#D4D4D4", 8.8, False, "center")
    if spec["effective_interface"] == "SPI":
        txt(1102, 152, "SPI + CRC-8", "#FFD700", 9.0, True, "center")
        txt(1102, 220, "SCLK / MOSI / MISO", "#FFFFFF", 8.0, False, "center")
        txt(1102, 244, "CS# / DRDY# / RST#", "#FF2E2E", 8.0, False, "center")
        txt(1102, 354, "Альт. I²C: 2× ADS122C04", "#B8B8B8", 7.8, False, "center")
    else:
        txt(1102, 152, "I²C 1 MHz + CRC-16", "#66D9EF", 9.0, True, "center")
        txt(1102, 220, "SDA / SCL (0x40,0x41)", "#FFFFFF", 8.0, False, "center")
        txt(1102, 244, "DRDY_A# / DRDY_B#", "#FF2E2E", 8.0, False, "center")
        txt(1102, 354, "Альт. SPI: ADS124S08", "#B8B8B8", 7.8, False, "center")

    box(1026, 414, 152, 186, "#1A0808", "#FF2E2E", 1.3)
    txt(1102, 434, "7. ПИТАНИЕ И LCL" if is_ru else "7. POWER & LCL", "#FFD700", 10.0, True, "center")
    txt(1102, 456, "SEL (5 лет)" if is_ru else "SEL (5 yr)", "#B8B8B8", 8.2, False, "center")
    txt(1102, 480, "+3.3 В БОРТ", "#FFFFFF", 8.8, True, "center")
    txt(1102, 500, "LCL 30 мА / 200 мс", "#FFD700", 8.2, False, "center")
    txt(1102, 520, "FB1 600Ω + 10 µF", "#D4D4D4", 8.0, False, "center")
    txt(1102, 544, "AVDD / DVDD +3.3 В", "#FF2E2E", 8.2, True, "center")
    ln(986, 554, 1026, 554, "#FF2E2E", 1.5)
    dot(1026, 554, "#FF2E2E", 2.8)

    box(20, 616, 1158, 126, "#0E0E0E", "#FFD700", 1.1)
    txt(34, 636, "КЛЮЧЕВЫЕ ПРИНЦИПЫ ПРИНЦИПИАЛЬНОЙ СХЕМЫ (OPA388 + АЦП + Pt1000):" if is_ru else "KEY CIRCUIT DESIGN PRINCIPLES (OPA388 + ADC + Pt1000):", "#FFD700", 10.0, True)
    for idx_n, n_txt in enumerate(spec["notes"]):
        txt(34, 658 + idx_n * 20, n_txt, "#E8E8E8", 9.0, False)


class TkCanvasDrawAdapter:
    """Adapter allowing `draw_wiring_schematic` and `draw_circuit_schematic` to draw onto a Tkinter Canvas."""

    def __init__(self, canvas):
        self.cv = canvas

    def clear(self):
        self.cv.delete("all")

    def rect(self, x, y, w, h, fill="#000000", stroke="#FFFFFF", lw=1.0):
        self.cv.create_rectangle(x, y, x + w, y + h, fill=fill, outline=stroke, width=lw)

    def line(self, x1, y1, x2, y2, color="#FFFFFF", lw=1.0, dashed=False):
        dash = (4, 3) if dashed else None
        self.cv.create_line(x1, y1, x2, y2, fill=color, width=lw, dash=dash)

    def poly(self, pts, fill="#000000", stroke="#FFFFFF", lw=1.0):
        flat = [c for xy in pts for c in xy]
        self.cv.create_polygon(*flat, fill=fill, outline=stroke, width=lw)

    def circle(self, cx, cy, r, fill="#000000", stroke="#FFFFFF", lw=1.0):
        self.cv.create_oval(cx - r, cy - r, cx + r, cy + r, fill=fill, outline=stroke, width=lw)

    def text(self, x, y, txt, color="#FFFFFF", size=9, bold=False, align="left"):
        weight = "bold" if bold else "normal"
        anchor = {"left": "w", "center": "center", "right": "e"}.get(align, "w")
        self.cv.create_text(x, y, text=txt, fill=color, anchor=anchor, font=("Consolas", max(6, int(round(size))), weight))


class PdfDrawAdapter:
    """Adapter allowing `draw_wiring_schematic` and `draw_circuit_schematic` to render vectors into VectorUnicodePDF."""

    def __init__(self, pdf, ox, oy):
        self.pdf = pdf
        self.ox = ox
        self.oy = oy

    @staticmethod
    def _hex_to_rgb(h):
        h = h.lstrip("#")
        return tuple(int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))

    def clear(self):
        pass

    def rect(self, x, y, w, h, fill="#000000", stroke="#FFFFFF", lw=1.0):
        self.pdf.line_w(lw * 0.7)
        if fill:
            self.pdf.fill_rgb(*self._hex_to_rgb(fill))
        if stroke:
            self.pdf.stroke_rgb(*self._hex_to_rgb(stroke))
        self.pdf.rect(self.ox + x, self.oy + y, w, h, fill=bool(fill), stroke=bool(stroke))

    def line(self, x1, y1, x2, y2, color="#FFFFFF", lw=1.0, dashed=False):
        self.pdf.line_w(lw * 0.7)
        self.pdf.stroke_rgb(*self._hex_to_rgb(color))
        self.pdf.line(self.ox + x1, self.oy + y1, self.ox + x2, self.oy + y2)

    def poly(self, pts, fill="#000000", stroke="#FFFFFF", lw=1.0):
        self.pdf.line_w(lw * 0.7)
        if fill:
            self.pdf.fill_rgb(*self._hex_to_rgb(fill))
        if stroke:
            self.pdf.stroke_rgb(*self._hex_to_rgb(stroke))
        shifted = [(self.ox + px, self.oy + py) for px, py in pts]
        self.pdf.polygon(shifted, fill=bool(fill), stroke=bool(stroke))

    def circle(self, cx, cy, r, fill="#000000", stroke="#FFFFFF", lw=1.0):
        self.pdf.line_w(lw * 0.7)
        if fill:
            self.pdf.fill_rgb(*self._hex_to_rgb(fill))
        if stroke:
            self.pdf.stroke_rgb(*self._hex_to_rgb(stroke))
        self.pdf.circle(self.ox + cx, self.oy + cy, r, fill=bool(fill), stroke=bool(stroke))

    def text(self, x, y, txt, color="#FFFFFF", size=9, bold=False, align="left"):
        self.pdf.fill_rgb(*self._hex_to_rgb(color))
        fs = max(4.2, size * 0.82)
        approx_w = len(txt) * fs * 0.52
        dx = -approx_w * 0.5 if align == "center" else (-approx_w if align == "right" else 0.0)
        self.pdf.text(self.ox + x + dx, self.oy + y + fs * 0.35, txt, size=fs)


# =============================================================================
# BILINGUAL TECHNICAL SPECIFICATIONS DATASET (ALL 7 SUN SENSOR ARCHITECTURES)
# =============================================================================
SPEC_ROW_KEYS = {
    "RU": [
        ("classification", "Класс и назначение"),
        ("detector", "Фотоприёмник и изготовитель"),
        ("aperture", "Апертура / оптическая маска"),
        ("optics", "Окно, фильтрация и альбедо"),
        ("fov", "Линейное поле зрения (FOV)"),
        ("accuracy", "Точность и разрешение"),
        ("spectrum", "Спектр и динамич. диапазон"),
        ("interface", "Тракт, АЦП и защита SEL"),
        ("harness", "Жгут, разъём и резерв"),
        ("dimensions", "Габариты корпуса и масса"),
        ("thermal", "Термодиапазон и термоконтроль"),
        ("radiation", "Стойкость на НОО (5 лет)"),
    ],
    "EN": [
        ("classification", "Class & Role"),
        ("detector", "Photodetector & OEM"),
        ("aperture", "Aperture / Optical Mask"),
        ("optics", "Window, Filtering & Albedo"),
        ("fov", "Linear Field of View (FOV)"),
        ("accuracy", "Accuracy & Resolution"),
        ("spectrum", "Spectral & Dynamic Range"),
        ("interface", "Front-End, ADC & SEL Guard"),
        ("harness", "Harness, Connector & Redund."),
        ("dimensions", "Envelope & Est. Mass"),
        ("thermal", "Thermal Range & Control"),
        ("radiation", "LEO 5-Year Resilience"),
    ],
}

SENSOR_TECH_SPECS = {
    "RU": [
        {
            "idx": 0,
            "short_name": "1. 4× OPR2101 (4-щел.)",
            "full_name": "1. 4× OPR2101 — 4-щелевая дифференциальная (Крест)",
            "model_code": "FSS-4xOPR2101-3D-A",
            "values": {
                "classification": "ТСД (точный двухосный, дифференциальный «нож»)",
                "detector": "4× TT Electronics OPR2101 (керамика 7.24×6.35 мм, 6-эл. кластер 1-2-2-1)",
                "aperture": "4 щели 3.20×6.60 мм в хром-кварцевой маске, H_ap = 1.60 мм",
                "optics": "Цериевое стекло K508 / CMG 2 мм + полосовой фильтр 500–700 нм",
                "fov": "±40.5° × ±40.5° (линейная кусочно-аналитическая зона)",
                "accuracy": "≤ 0.05° (3σ), кусочно-линейная инверсия без дрейфа от AM0",
                "spectrum": "400–1100 нм (пик 880 нм), I_ph ≈ 0.24 мА (AM0), 16/24-бит",
                "interface": "4× ТИУ OPA388 (Rf=1.0 кОм, VR=0 В) + ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "6-жильный экранированный жгут 2×3 (4× ФД, COM, Pt1000)",
                "dimensions": "44 × 44 × 16.17 мм (фланец 58×44 мм), ~48 г (АМг6)",
                "thermal": "−60…+115 °C, встроенный Pt1000 (0805) на кросс-плате",
                "radiation": "НОО ≤ 800 км, 5 лет; пассивная головка (ТИУ/АЦП в отсеке КА)",
            },
        },
        {
            "idx": 1,
            "short_name": "2. 4× OPR2101 (Центр.)",
            "full_name": "2. 4× OPR2101 — 6-пиксельная центроидная (2× резерв)",
            "model_code": "FSS-4xOPR2101-3D-B",
            "values": {
                "classification": "ТСД (точный двухосный с 100% горячим/холодным резервом)",
                "detector": "4× TT Electronics OPR2101 (24 независимых Si PIN-кристалла, шаг 1.00 мм)",
                "aperture": "4 узкие щели 1.44×5.60 мм над 4 рядами (A; F+B; E+C; D), H_ap = 1.60 мм",
                "optics": "Цериевое стекло 2 мм (защита от потемнения TID) + фильтр 500–700 нм",
                "fov": "±41.2° × ±41.2° (независимый центроид по X_PRI/RED и Y_PRI/RED)",
                "accuracy": "≤ 0.03° (3σ), субпиксельное взвешивание по 4 рядам",
                "spectrum": "400–1100 нм, 6 каналов/кристалл, автокомпенсация деградации",
                "interface": "2× MUX8 -> OPA388 (ТИУ+ФНЧ) -> ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "28-контактный жгут Ø6.4 мм (24 ФД + 2× COM + 2× Pt1000), 2× резерв",
                "dimensions": "44 × 44 × 16.17 мм (унифицированный корпус), ~52 г",
                "thermal": "−60…+115 °C, два независимых датчика Pt1000 (основной/резерв)",
                "radiation": "НОО ≤ 800 км, 5 лет; гальваническая развязка шин A/B",
            },
        },
        {
            "idx": 2,
            "short_name": "3. 4× VEML4031 (Пир.)",
            "full_name": "3. 4× VEML4031X00/40311X00 — 4-гранная пирамида (45°, ГСД)",
            "model_code": "MSS-4xVEML4031-Pyramid",
            "values": {
                "classification": "ГСД (грубый цифровой косинусный, 4 наклонные грани 45°)",
                "detector": "2× Vishay VEML4031X00 (0x29) + 2× VEML40311X00 (0x10), 4.38×1.45 мм",
                "aperture": "4 наклонные грани 45°, 4× восьмиугольные окна под углом пирамиды",
                "optics": "4× цериевых стекла Ø11×2 мм с ослабителем ND 0.25 (без насыщения AM0)",
                "fov": "±45.0° × ±45.0° (полный обзор ±60° с косинусным откликом)",
                "accuracy": "≤ 0.25° (без учёта альбедо Земли в видимом диапазоне)",
                "spectrum": "Видимый + ИК (ALS/IR, 16-бит встроенный АЦП в каждом датчике)",
                "interface": "2× изолированные I²C (ISO1540) + 4× ключа LCL (10 мА) + ADS122C04 (Pt1000)",
                "harness": "Экранированный кабель (I²C_X, I²C_Y, 4× VDD_LCL, Pt1000)",
                "dimensions": "66 × 52 × 19.70 мм (фрезерованная пирамида АМг6), ~78 г",
                "thermal": "−40…+105 °C (AEC-Q100), Pt1000 на вершине пирамиды",
                "radiation": "НОО ≤ 800 км, 5 лет; защита от SEL (4× LCL 10 мА / 200 мс)",
            },
        },
        {
            "idx": 3,
            "short_name": "4. Hamamatsu S5980",
            "full_name": "4. 1× Hamamatsu S5980 — 4-квадрантный PIN фотодиод (ТСД)",
            "model_code": "FSS-2Axis-QuadPIN",
            "values": {
                "classification": "ТСД (компактный двухосный квадрантный датчик)",
                "detector": "1× Hamamatsu S5980 (керамический SMD, 4× 2.5×2.5 мм, 5×5 мм активн.)",
                "aperture": "Квадратная апертура 2.50 × 2.50 мм на высоте H_ap = 2.00 мм",
                "optics": "Цериевое стекло + полосовой фильтр 500–700 нм (угнет. ИК альбедо)",
                "fov": "±32.0° × ±32.0° (линейная зона S = ±1)",
                "accuracy": "≤ 0.04° (3σ), логометрическая схема (A+D vs B+C)",
                "spectrum": "320–1100 нм (пик 960 нм), I_ph ≈ 0.90 мА на квадрант (AM0)",
                "interface": "4× ТИУ OPA388 (Rf=1.0 кОм, PGA 1×/2×) + ADS124S08 / 2× ADS122C04",
                "harness": "6-жильный экранированный жгут 2×3 (QA..QD, Cathode, Pt1000)",
                "dimensions": "34 × 34 × 16.40 мм (фланец 48×34 мм), ~28 г",
                "thermal": "−40…+100 °C, встроенный Pt1000 (0805) рядом с керамикой S5980",
                "radiation": "НОО ≤ 800 км, 5 лет; минимальное сечение захвата, пассивная головка",
            },
        },
        {
            "idx": 4,
            "short_name": "5. 1× ФД-19КК (ТО)",
            "full_name": "5. 1× ФД-19КК (гр. А/Б) — 4-квадрантный металлостеклянный (ТСД)",
            "model_code": "FSS-FD19KK-3D",
            "values": {
                "classification": "ТСД (сверхточный узкопольный квадрантный датчик)",
                "detector": "1× ФД-19КК гр. А/Б (герм. корпус ТО Ø7.2 мм, 4× 1.0×1.0 мм, зазор 0.05 мм)",
                "aperture": "Квадратная апертура 1.00 × 1.00 мм в маске Ø24 мм, H_ap = 2.00 мм",
                "optics": "Кварцевая хром-маска + белая ТРП бленда (малый α_s/ε от перегрева)",
                "fov": "±13.4° × ±13.4° (линейная зона, A_eff = 0.95 мм с учётом зазора)",
                "accuracy": "≤ 0.015° (~0.79″/LSB при 16-бит), компенсация мёртвого зазора",
                "spectrum": "400–1100 нм (пик 850 нм), I_ph ≈ 0.14 мА (AM0), темновой ток низк.",
                "interface": "4× ТИУ OPA388 (PGA 4×/8×) + ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "6-жильный экранированный жгут 2×3 (К1..К4, К5 катод, Pt1000)",
                "dimensions": "34 × 34 × 22.75 мм (медная цанга теплоотвода + бленда), ~44 г",
                "thermal": "−60…+60 °C (СТРОГО ≤ +60 °C!), медная цанга + Pt1000 на плате Ø20 мм",
                "radiation": "НОО ≤ 800 км, 5 лет; отечественная ЭКБ, герметичный металлостекл. корпус",
            },
        },
        {
            "idx": 5,
            "short_name": "6. TCD1254GFG (ПЗС)",
            "full_name": "6. 1× Toshiba TCD1254GFG — N-щелевой линейный ПЗС (ТСД)",
            "model_code": "FSS-TCD1254GFG-3D",
            "values": {
                "classification": "ТСД (сверхточный цифровой двухосный N-щелевой ПЗС)",
                "detector": "1× Toshiba TCD1254GFG (GLCC-16, 2500 эфф. пикс., шаг 5.25 мкм, 13.125 мм)",
                "aperture": "N-образная хром-маска (2 паралл. + 1 диаг. 45° щель, D0=3.20 мм, H_ap=4.50 мм)",
                "optics": "Кварцевое стекло с Cr-маской + белая ТРП крышка, электрон. затвор SH/ICG",
                "fov": "±32.9° (θX) × ±31.4° (θY) — одновременно 3 световых пика на одной строке",
                "accuracy": "≤ 0.0033° (~12″ субпиксельный центроид по 3 пикам P1, P2, P3)",
                "spectrum": "400–1000 нм, 2500 пикс., видеовыход OS 1 МГц (такт φM = 2 МГц)",
                "interface": "OPA350/OPA388 (OS буфер+ФНЧ) + 74HC04 + Быстрый АЦП МК + ADS124S08/122C04",
                "harness": "12-жильный экранированный жгут 2×6 (OS, φM, ICG, SH, пит., Pt1000, подогрев)",
                "dimensions": "44 × 36 × 20.20 мм (АМг6 + белая бленда), ~56 г",
                "thermal": "−25…+60 °C (работа), Pt1000 + микронагреватель 1206 (22 Ом, ШИМ <−15 °C)",
                "radiation": "НОО ≤ 800 км, 5 лет; автоэкспозиция ICG компенсирует TID и темновой ток",
            },
        },
        {
            "idx": 6,
            "short_name": "7. 4× AS7331-AQF (УФ)",
            "full_name": "7. 4× ams OSRAM AS7331-AQF — Антиальбедная УФ-пирамида (45°, ГСД)",
            "model_code": "MSS-4xAS7331-3D",
            "values": {
                "classification": "ГСД (антиальбедный цифровой УФ-датчик, 4 наклонные грани 45°)",
                "detector": "4× ams OSRAM AS7331-AQF (OLGA-16, 3.0×2.0 мм, каналы UVA/UVB/UVC)",
                "aperture": "4 наклонные грани 45°, кольцевые бленды с УФ-окнами Ø13×2 мм",
                "optics": "4× синтет. УФ-кварц КУ-1 / JGS1 (БЕЗ ЦЕРИЯ! T_UVC ≥ 92%), 0% альбедо Земли",
                "fov": "±45.0° × ±45.0° (косинусная пирамида, S = tan(θ), обзор ±60°)",
                "accuracy": "≤ 0.15° (свободен от 10–15° ошибок земного альбедо на НОО!)",
                "spectrum": "UVC 240–280 нм (озоновый экран Земли) + UVB/UVA, 16-бит АЦП, GAIN 1–2048×",
                "interface": "Единая I²C 400 кГц (0x74..0x77, без MUX!) + ISO1540 + 4× LCL + ADS122C04",
                "harness": "Экранированный жгут (1× I²C, SYN/READY, 4× VDD_LCL, Pt1000, REXT 3.3 МОм)",
                "dimensions": "72 × 58 × 21.20 мм (фрезерованная пирамида АМг6), ~92 г",
                "thermal": "−40…+125 °C (AEC-Q100 Grade 1), встроенный датчик T + Pt1000 на вершине",
                "radiation": "НОО ≤ 800 км, 5 лет; чистый КУ-1 не темнеет в УФ, 4× LCL защита от SEL",
            },
        },
    ],
    "EN": [
        {
            "idx": 0,
            "short_name": "1. 4× OPR2101 (4-Slit)",
            "full_name": "1. 4× OPR2101 — 4-Slit Differential Knife-Edge (Cross)",
            "model_code": "FSS-4xOPR2101-3D-A",
            "values": {
                "classification": "FSS (2-Axis Fine Sun Sensor, Differential Knife-Edge)",
                "detector": "4× TT Electronics OPR2101 (7.24×6.35 mm ceramic, 6-die 1-2-2-1 cluster)",
                "aperture": "4 chrome-quartz slits 3.20×6.60 mm at H_ap = 1.60 mm",
                "optics": "2 mm Cerium glass (CMG/K508) + 500–700 nm bandpass filter",
                "fov": "±40.5° × ±40.5° (exact piecewise-linear analytical zone)",
                "accuracy": "<= 0.05° (3σ), AM0 & TID drift canceled ratiometrically",
                "spectrum": "400–1100 nm (880 nm peak), I_ph ≈ 0.24 mA (AM0), 16/24-bit",
                "interface": "4× OPA388 TIA (Rf=1.0 kΩ, VR=0 V) + ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "6-wire shielded 2×3 harness (4× PD, COM, Pt1000)",
                "dimensions": "44 × 44 × 16.17 mm (58×44 mm flange), ~48 g (Al-Mg6)",
                "thermal": "-60..+115 °C, embedded 0805 Pt1000 RTD on cross PCB",
                "radiation": "LEO <= 800 km, 5 yr; fully passive head (TIA/ADC inside S/C bay)",
            },
        },
        {
            "idx": 1,
            "short_name": "2. 4× OPR2101 (Centr.)",
            "full_name": "2. 4× OPR2101 — 6-Pixel Centroid Redundant (Cross)",
            "model_code": "FSS-4xOPR2101-3D-B",
            "values": {
                "classification": "FSS (2-Axis Fine Sun Sensor with 100% Hot/Cold Redundancy)",
                "detector": "4× TT Electronics OPR2101 (24 independent Si PIN dice, 1.00 mm pitch)",
                "aperture": "4 narrow slits 1.44×5.60 mm over 4 rows (A; F+B; E+C; D), H_ap = 1.60 mm",
                "optics": "2 mm Cerium radiation-hard window + 500–700 nm bandpass filter",
                "fov": "±41.2° × ±41.2° (dual independent X_PRI/RED & Y_PRI/RED centroids)",
                "accuracy": "<= 0.03° (3σ), sub-pixel 4-row centroid weighting",
                "spectrum": "400–1100 nm, 6 channels per die cluster, self-normalizing",
                "interface": "2× MUX8 -> OPA388 (TIA+LPF) -> ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "28-pin Ø6.4 mm shielded harness (24 PD + 2× COM + 2× Pt1000)",
                "dimensions": "44 × 44 × 16.17 mm (unified cross housing), ~52 g",
                "thermal": "-60..+115 °C, dual redundant Pt1000 RTDs (primary/backup)",
                "radiation": "LEO <= 800 km, 5 yr; galvanically split A/B analog channels",
            },
        },
        {
            "idx": 2,
            "short_name": "3. 4× VEML4031 (Pyr.)",
            "full_name": "3. 4× VEML4031X00/40311X00 — 4-Sided 45° Pyramid (MSS)",
            "model_code": "MSS-4xVEML4031-Pyramid",
            "values": {
                "classification": "MSS (Medium Digital Cosine Sun Sensor, 4× 45° Faces)",
                "detector": "2× Vishay VEML4031X00 (0x29) + 2× VEML40311X00 (0x10), 4.38×1.45 mm",
                "aperture": "4× 45° tilted machined pyramid faces with octagonal sensor windows",
                "optics": "4× Ø11×2 mm Cerium windows with ND 0.25 neutral attenuator",
                "fov": "±45.0° × ±45.0° (linear S = tan(θ), coarse acquisition ±60°)",
                "accuracy": "<= 0.25° (excluding visible-band Earth albedo error)",
                "spectrum": "Visible + IR (ALS/IR, onboard 16-bit ADC per sensor die)",
                "interface": "Dual isolated I²C (ISO1540) + 4× LCL (10 mA) + ADS122C04 (Pt1000)",
                "harness": "Shielded cable (I²C_X, I²C_Y, 4× VDD_LCL, Pt1000)",
                "dimensions": "66 × 52 × 19.70 mm (CNC aluminum pyramid), ~78 g",
                "thermal": "-40..+105 °C (AEC-Q100), Pt1000 RTD on pyramid top hub",
                "radiation": "LEO <= 800 km, 5 yr; SEL latch-up protection (4× LCL 10 mA / 200 ms)",
            },
        },
        {
            "idx": 3,
            "short_name": "4. Hamamatsu S5980",
            "full_name": "4. 1× Hamamatsu S5980 — 4-Quadrant PIN Photodiode (FSS)",
            "model_code": "FSS-2Axis-QuadPIN",
            "values": {
                "classification": "FSS (Compact 2-Axis Quadrant Fine Sun Sensor)",
                "detector": "1× Hamamatsu S5980 (ceramic SMD, 4× 2.5×2.5 mm, 5×5 mm active area)",
                "aperture": "Square pinhole aperture 2.50 × 2.50 mm at H_ap = 2.00 mm",
                "optics": "Cerium window + 500–700 nm bandpass filter (suppresses IR albedo)",
                "fov": "±32.0° × ±32.0° (linear ratiometric zone S = ±1)",
                "accuracy": "<= 0.04° (3σ), ratiometric quad-cell displacement (A+D vs B+C)",
                "spectrum": "320–1100 nm (960 nm peak), I_ph ≈ 0.90 mA/quadrant (AM0)",
                "interface": "4× OPA388 TIA (Rf=1.0 kΩ, PGA 1×/2×) + ADS124S08 / 2× ADS122C04",
                "harness": "6-wire shielded 2×3 harness (QA..QD, Cathode, Pt1000)",
                "dimensions": "34 × 34 × 16.40 mm (48×34 mm mounting flange), ~28 g",
                "thermal": "-40..+100 °C, embedded 0805 Pt1000 RTD beside S5980 ceramic",
                "radiation": "LEO <= 800 km, 5 yr; minimal cross-section, passive sensor head",
            },
        },
        {
            "idx": 4,
            "short_name": "5. 1× FD-19KK (TO)",
            "full_name": "5. 1× FD-19KK (gr. A/B) — 4-Quadrant Hermetic TO-Can PIN (FSS)",
            "model_code": "FSS-FD19KK-3D",
            "values": {
                "classification": "FSS (Ultra-Fine Narrow-FOV Hermetic Quad-PIN Sensor)",
                "detector": "1× FD-19KK gr. A/B (hermetic Ø7.2 mm TO-can, 4× 1.0×1.0 mm, 0.05 mm gap)",
                "aperture": "Square pinhole 1.00 × 1.00 mm in Ø24 mm quartz mask, H_ap = 2.00 mm",
                "optics": "Quartz chrome mask + white low-α_s/ε thermal-control front bezel",
                "fov": "±13.4° × ±13.4° (linear zone, dead-gap compensated A_eff = 0.95 mm)",
                "accuracy": "<= 0.015° (~0.79″/LSB at 16-bit), exact dead-gap inverse formula",
                "spectrum": "400–1100 nm (850 nm peak), I_ph ≈ 0.14 mA (AM0), low dark current",
                "interface": "4× OPA388 TIA (PGA 4×/8×) + ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "6-wire shielded 2×3 harness (L1..L4, L5 cathode, Pt1000)",
                "dimensions": "34 × 34 × 22.75 mm (Cu thermal collet + white bezel), ~44 g",
                "thermal": "-60..+60 °C (STRICT <= +60 °C!), Cu sink collet + Pt1000 on Ø20 mm PCB",
                "radiation": "LEO <= 800 km, 5 yr; hermetic metal-glass package, passive head",
            },
        },
        {
            "idx": 5,
            "short_name": "6. TCD1254GFG (CCD)",
            "full_name": "6. 1× Toshiba TCD1254GFG — N-Slit Linear CCD (2500 px, FSS)",
            "model_code": "FSS-TCD1254GFG-3D",
            "values": {
                "classification": "FSS (High-Precision 2-Axis Digital N-Slit Linear CCD)",
                "detector": "1× Toshiba TCD1254GFG (16-pin GLCC, 2500 eff. px, 5.25 µm pitch, 13.125 mm)",
                "aperture": "Chrome N-slit mask (2 parallel + 1× 45° diagonal, D0=3.20 mm, H_ap=4.50 mm)",
                "optics": "Quartz chrome mask + white low-α_s/ε bezel, electronic shutter SH/ICG",
                "fov": "±32.9° (θX) × ±31.4° (θY) — simultaneous 3-peak single-line readout",
                "accuracy": "<= 0.0033° (~12″ sub-pixel centroid across 3 peaks P1, P2, P3)",
                "spectrum": "400–1000 nm, 2500 px, 1 MHz OS analog video (φM = 2 MHz clock)",
                "interface": "OPA350/OPA388 (OS buffer+LPF) + 74HC04 + Fast MCU ADC + ADS124S08/122C04",
                "harness": "12-wire shielded 2×6 harness (OS, φM, ICG, SH, PWR, Pt1000, Heater)",
                "dimensions": "44 × 36 × 20.20 mm (Al-Mg6 + white bezel), ~56 g",
                "thermal": "-25..+60 °C (oper.), Pt1000 + 1206 22 Ω shadow heater (PWM < -15 °C)",
                "radiation": "LEO <= 800 km, 5 yr; auto-exposure ICG compensates TID & dark current",
            },
        },
        {
            "idx": 6,
            "short_name": "7. 4× AS7331-AQF (UV)",
            "full_name": "7. 4× ams OSRAM AS7331-AQF — Anti-Albedo UV Pyramid (45°, MSS)",
            "model_code": "MSS-4xAS7331-3D",
            "values": {
                "classification": "MSS (Anti-Albedo Digital UV Cosine Sensor, 4× 45° Faces)",
                "detector": "4× ams OSRAM AS7331-AQF (OLGA-16, 3.0×2.0 mm, UVA/UVB/UVC)",
                "aperture": "4× 45° pyramid faces with circular baffles & Ø13×2 mm UV windows",
                "optics": "4× synthetic UV Fused Silica KU-1/JGS1 (NO Cerium! T_UVC >= 92%), 0% albedo",
                "fov": "±45.0° × ±45.0° (cosine pyramid S = tan(θ), coarse acquisition ±60°)",
                "accuracy": "<= 0.15° (completely immune to 10–15° LEO Earth albedo errors!)",
                "spectrum": "UVC 240–280 nm (ozone-blocked albedo) + UVB/UVA, 16-bit, GAIN 1–2048×",
                "interface": "Single I²C 400 kHz (0x74..0x77, Zero MUX!) + ISO1540 + 4× LCL + ADS122C04",
                "harness": "Shielded cable (1× I²C, SYN/READY, 4× VDD_LCL, Pt1000, REXT 3.3 MΩ)",
                "dimensions": "72 × 58 × 21.20 mm (CNC aluminum pyramid), ~92 g",
                "thermal": "-40..+125 °C (AEC-Q100 Grade 1), internal T-sensor + top-hub Pt1000",
                "radiation": "LEO <= 800 km, 5 yr; pure KU-1 resists UV solarization, 4× LCL SEL guard",
            },
        },
    ],
}


def get_sensor_tech_specs(lang):
    """Return (row_keys, specs_list) for the requested language ('RU' or 'EN')."""
    key = "RU" if lang == "RU" else "EN"
    return SPEC_ROW_KEYS[key], SENSOR_TECH_SPECS[key]


# =============================================================================
# FULL ENGINEERING PDF REPORT EXPORTER (SUMMARY, SPECS, 3D, WIRING, E3, CODE)
# =============================================================================
def export_full_pdf_report(pdf_path, active_idx, tx_deg, ty_deg, flux_wm2, temp_c, lang, adc_interface="SPI"):
    ttf = _find_system_ttf()
    if ttf is None:
        raise RuntimeError("No TrueType font (.ttf) found on system for Unicode PDF generation.")

    is_ru = (lang == "RU")
    pdf = VectorUnicodePDF(ttf)

    def draw_page_header(title_str, page_num):
        pdf.fill_rgb(0.04, 0.04, 0.04)
        pdf.stroke_rgb(1.0, 0.84, 0.0)
        pdf.line_w(1.5)
        pdf.rect(24, 18, 547, 46, fill=True, stroke=True)
        pdf.fill_rgb(1.0, 0.84, 0.0)
        pdf.text(34, 38, title_str, size=11.5)
        pdf.fill_rgb(0.85, 0.85, 0.85)
        sub = (
            f"Автор: {APP_AUTHOR} ({APP_EMAIL_1}, {APP_EMAIL_2}) | Версия {APP_VERSION} | Стр. {page_num}"
            if is_ru
            else f"Author: {APP_AUTHOR} ({APP_EMAIL_1}, {APP_EMAIL_2}) | Version {APP_VERSION} | Page {page_num}"
        )
        pdf.text(34, 54, sub, size=8.4)

    def draw_3d_quad_page(page_num, title_str, boxes):
        pdf.new_page()
        draw_page_header(title_str, page_num)
        for s_i, bx, by, bw, bh in boxes:
            pdf.fill_rgb(0.03, 0.03, 0.03)
            pdf.stroke_rgb(1.0, 0.84, 0.0)
            pdf.line_w(1.0)
            pdf.rect(bx, by, bw, bh, fill=True, stroke=True)
            pdf.fill_rgb(1.0, 0.84, 0.0)
            hdr_lines = pdf.wrap_text(TEXTS[lang]["sensors"][s_i], bw - 14, size=8.0)
            pdf.text(bx + 7, by + 15, hdr_lines[0], size=8.0)
            if len(hdr_lines) > 1:
                pdf.text(bx + 7, by + 25, hdr_lines[1], size=7.6)

            prims = build_3d_scene_primitives(s_i, tx_deg, ty_deg, show_lid=True)
            cx2, cy2 = bx + bw * 0.50, by + bh * 0.67
            sc = 2.6 if s_i in (2, 6) else 2.85
            render_items = prepare_3d_render_list(prims, 35.0, 26.0, sc, cx2, cy2, min_sun_r=4.8)

            # Clip strictly inside the 3D viewport box so long solar rays never bleed out
            pdf.save_state()
            pdf.clip_rect(bx + 2, by + 28, bw - 4, bh - 30)
            for it in render_items:
                if it[1] == "poly":
                    _, _, pts2, fcol, ecol, lw = it
                    has_fill = bool(fcol)
                    if has_fill:
                        pdf.fill_rgb(*PdfDrawAdapter._hex_to_rgb(fcol))
                    pdf.stroke_rgb(*PdfDrawAdapter._hex_to_rgb(ecol))
                    pdf.line_w(lw * 0.55)
                    pdf.polygon(pts2, fill=has_fill, stroke=True)
                elif it[1] == "line":
                    _, _, q1, q2, lcol, lw = it
                    pdf.stroke_rgb(*PdfDrawAdapter._hex_to_rgb(lcol))
                    pdf.line_w(lw * 0.72)
                    pdf.line(q1[0], q1[1], q2[0], q2[1])
                elif it[1] == "sun":
                    _, _, qs, r2 = it
                    pdf.fill_rgb(1.0, 0.84, 0.0)
                    pdf.stroke_rgb(1.0, 0.18, 0.18)
                    pdf.line_w(1.2)
                    pdf.circle(qs[0], qs[1], max(4.8, r2), fill=True, stroke=True)
            pdf.restore_state()

    # -------------------------------------------------------------------------
    # PAGE 1: SIMULATION SUMMARY, TELEMETRY & ALL 7 ARCHITECTURES OVERVIEW
    # -------------------------------------------------------------------------
    pdf.new_page()
    draw_page_header(
        "ОТЧЁТ СИМУЛЯЦИИ СОЛНЕЧНЫХ ДАТЧИКОВ КА (НОО ≤ 800 км, САС 5 ЛЕТ)"
        if is_ru
        else "SPACECRAFT SUN SENSOR SIMULATION REPORT (LEO <= 800 km, 5-YEAR MISSION)",
        1,
    )

    sim = simulate_sensor(active_idx, tx_deg, ty_deg, flux_wm2, temp_c)
    s_name = TEXTS[lang]["sensors"][active_idx]

    pdf.fill_rgb(0.05, 0.05, 0.05)
    pdf.stroke_rgb(0.8, 0.07, 0.07)
    pdf.line_w(1.0)
    pdf.rect(24, 72, 547, 146, fill=True, stroke=True)
    pdf.fill_rgb(1.0, 0.84, 0.0)
    pdf.text(34, 88, ("1. ТЕКУЩЕЕ СОСТОЯНИЕ СИМУЛЯЦИИ" if is_ru else "1. CURRENT SIMULATION STATE"), size=10.0)
    pdf.fill_rgb(1.0, 1.0, 1.0)
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines_p1 = [
        f"{'Дата / время расчёта:' if is_ru else 'Timestamp:'} {now_str}",
        f"{'Выбранный датчик:' if is_ru else 'Selected Sensor:'} {s_name}",
        f"{'Заданные углы Солнца:' if is_ru else 'True Sun Angles:'} θX = {tx_deg:+.2f}°,   θY = {ty_deg:+.2f}°   |   E = {flux_wm2:.0f} W/m², T = {temp_c:+.1f} °C",
        f"{'Вычисленные углы:' if is_ru else 'Computed Angles:'} θX_calc = {sim['tx_calc']:+.3f}°,   θY_calc = {sim['ty_calc']:+.3f}°   |   Δθ = ({sim['tx_calc']-tx_deg:+.3f}°, {sim['ty_calc']-ty_deg:+.3f}°)",
        f"{'Нормированный отклик:' if is_ru else 'Normalized Response:'} SX = {sim['sx']:+.4f},   SY = {sim['sy']:+.4f}   |   FOV: {sim['status']} (±{sim['fov_limit']:.1f}°)",
    ]
    y_cur = 106
    for ln in lines_p1:
        for wln in pdf.wrap_text(ln, 524, size=8.8):
            pdf.text(36, y_cur, wln, size=8.8)
            y_cur += 16

    pdf.fill_rgb(0.05, 0.05, 0.05)
    pdf.stroke_rgb(1.0, 0.84, 0.0)
    pdf.rect(24, 226, 547, 152, fill=True, stroke=True)
    pdf.fill_rgb(1.0, 0.84, 0.0)
    pdf.text(34, 242, ("2. ПОКАЗАНИЯ КАНАЛОВ ДАТЧИКА (ТЕЛЕМЕТРИЯ)" if is_ru else "2. SENSOR CHANNEL TELEMETRY"), size=10.0)
    y_ch = 260
    ch_step = 16 if len(sim["channels"]) > 5 else 20
    for ch_lbl, val_str, adc_cnt, _ in sim["channels"]:
        pdf.fill_rgb(0.95, 0.95, 0.95)
        pdf.text(36, y_ch, f"• {ch_lbl:<22} :  {val_str:<24}  |  ADC 16-bit = {adc_cnt:5d}", size=8.5)
        y_ch += ch_step

    pdf.fill_rgb(0.05, 0.05, 0.05)
    pdf.stroke_rgb(0.45, 0.45, 0.45)
    pdf.rect(24, 386, 547, 438, fill=True, stroke=True)
    pdf.fill_rgb(1.0, 0.84, 0.0)
    pdf.text(34, 403, ("3. СВОДНЫЕ ПАРАМЕТРЫ ВСЕХ 7 АРХИТЕКТУР (НОО ≤ 800 км, 5 ЛЕТ)" if is_ru else "3. SUMMARY OF ALL 7 ARCHITECTURES (LEO <= 800 km, 5 YEARS)"), size=10.0)

    arch_notes = (
        [
            ("1) 4× OPR2101 — 4-щелевая дифференциальная (FSS-4xOPR2101-3D-A):",
             "Корпус 44×44×16.17 мм, 2D-кластер 1-2-2-1, щели 3.20×6.60 мм на H_ap=1.60 мм. FOV ±40.5°, 4 канала ТИУ + Pt1000."),
            ("2) 4× OPR2101 — 6-пиксельная центроидная (FSS-4xOPR2101-3D-B):",
             "Корпус 44×44×16.17 мм, щели 1.44×5.60 мм над 4 рядами кластера (шаг 1.00 мм). FOV ±41.2°, 100% резерв, 28 конт."),
            ("3) 4× VEML4031X00/40311X00 — 4-гранная пирамида (α = 45°, MSS):",
             "Основание 66×52×19.70 мм, цериевые стёкла Ø11×2 мм (ND 0.25). FOV ±45°, 2× I²C (0x29/0x10), 4× LCL, S = tan(θ)."),
            ("4) 1× Hamamatsu S5980 — 4-квадрантный фотодиод (FSS_2Axis_QuadPIN):",
             "Корпус 34×34×16.40 мм, окно 2.50×2.50 мм на H_ap=2.00 мм, 4 квадранта. Линейный FOV ±32.0°, фильтр 500–700 нм."),
            ("5) 1× ФД-19КК (гр. А/Б) — 4-квадрантный металлостеклянный (FSS-FD19KK):",
             "Корпус 34×34×22.75 мм, 4 квадр. 1.0×1.0 мм (зазор 0.05), окно 1.0×1.0 на H=2.0 мм. FOV ±13.4° (~0.8″/LSB), T ≤ +60°C."),
            ("6) 1× Toshiba TCD1254GFG — N-щелевой линейный ПЗС (FSS-TCD1254GFG):",
             "2500 пикс. (шаг 5.25 мкм, L=13.125 мм), маска N на H_ap=4.50 мм (D0=3.20 мм). FOV ±31.4° (~12″), OPA350 + подогрев."),
            ("7) 4× ams OSRAM AS7331-AQF — антиальбедная УФ-пирамида (MSS-4xAS7331):",
             "Пирамида 45°, кварц КУ-1 (без Ce!), диапазон UVC 240–280 нм (нулевое альбедо Земли). FOV ±45°, 1× I²C (0x74..0x77)."),
        ]
        if is_ru
        else [
            ("1) 4× OPR2101 — 4-Slit Differential Knife-Edge (FSS-4xOPR2101-3D-A):",
             "44×44×16.17 mm body, 1-2-2-1 cluster, 3.20×6.60 mm slits at H_ap=1.60 mm. Linear FOV ±40.5°, 4 TIA channels + Pt1000."),
            ("2) 4× OPR2101 — 6-Pixel Centroid Redundant (FSS-4xOPR2101-3D-B):",
             "44×44×16.17 mm body, 1.44×5.60 mm slits over 4 cluster rows (1.00 mm pitch). FOV ±41.2°, 2× redundancy, 28-pin."),
            ("3) 4× VEML4031X00/40311X00 — 4-Sided Pyramid (45°, MSS):",
             "66×52×19.70 mm base, Ø11×2 mm Cerium ND 0.25 windows. FOV ±45°, dual I²C (0x29/0x10), 4× LCL, S = tan(θ)."),
            ("4) 1× Hamamatsu S5980 — 4-Quadrant PIN Photodiode (FSS):",
             "34×34×16.40 mm body, 2.50×2.50 mm pinhole at H_ap=2.00 mm. Linear FOV ±32.0°, 500–700 nm bandpass filter."),
            ("5) 1× FD-19KK (gr. A/B) — 4-Quadrant Hermetic TO-Can PIN (FSS):",
             "34×34×22.75 mm white body, 1.0×1.0 mm quads (0.05 gap), 1.0×1.0 pinhole at H=2.0 mm. FOV ±13.4° (~0.8″/LSB), T≤+60°C."),
            ("6) 1× Toshiba TCD1254GFG — N-Slit 2-Axis Linear CCD (FSS):",
             "2500 px (5.25 µm pitch, 13.125 mm), chrome N-slit at H_ap=4.50 mm (D0=3.20 mm). FOV ±31.4° (~12″), OPA350 + heater."),
            ("7) 4× ams OSRAM AS7331-AQF — Anti-Albedo UV 4-Sided Pyramid (MSS):",
             "45° pyramid, KU-1 UV fused silica (NO Ce!), UVC 240–280 nm (zero LEO Earth albedo). FOV ±45°, Single I²C 0x74..0x77."),
        ]
    )
    y_a = 422
    for t1, t2 in arch_notes:
        pdf.fill_rgb(1.0, 0.84, 0.0)
        pdf.text(34, y_a, t1, size=8.4)
        pdf.fill_rgb(0.92, 0.92, 0.92)
        y_line = y_a + 13
        for wln in pdf.wrap_text(t2, 518, size=7.8):
            pdf.text(42, y_line, wln, size=7.8)
            y_line += 11
        y_a += 56

    # -------------------------------------------------------------------------
    # PAGE 2 & PAGE 3: TECHNICAL SPECIFICATIONS TABLE FOR ALL 7 SUN SENSORS
    # -------------------------------------------------------------------------
    def draw_specs_table_page(page_num, sensor_indices):
        pdf.new_page()
        row_keys, all_specs = get_sensor_tech_specs(lang)
        subset = [all_specs[i] for i in sensor_indices]
        range_tag = f"{sensor_indices[0] + 1}–{sensor_indices[-1] + 1}"
        draw_page_header(
            f"ТЕХНИЧЕСКИЕ ХАРАКТЕРИСТИКИ СОЛНЕЧНЫХ ДАТЧИКОВ (МОДЕЛИ {range_tag})"
            if is_ru
            else f"SUN SENSOR TECHNICAL SPECIFICATIONS TABLE (SENSORS {range_tag})",
            page_num,
        )
        tx0, ty0, tw = 24.0, 74.0, 547.0
        param_w = 104.0
        val_w = (tw - param_w) / len(subset)
        hdr_h = 34.0
        row_h = 59.0

        # Header row
        pdf.fill_rgb(0.08, 0.08, 0.08)
        pdf.stroke_rgb(1.0, 0.84, 0.0)
        pdf.line_w(1.0)
        pdf.rect(tx0, ty0, tw, hdr_h, fill=True, stroke=True)
        pdf.fill_rgb(1.0, 0.84, 0.0)
        pdf.text(tx0 + 6, ty0 + 20, "Параметр" if is_ru else "Parameter", size=7.8)

        for ci, sp in enumerate(subset):
            cx = tx0 + param_w + ci * val_w
            if sp["idx"] == active_idx:
                pdf.fill_rgb(0.16, 0.12, 0.0)
                pdf.rect(cx + 0.5, ty0 + 0.5, val_w - 1.0, hdr_h - 1.0, fill=True, stroke=False)
            pdf.stroke_rgb(0.32, 0.32, 0.32)
            pdf.line_w(0.6)
            pdf.line(cx, ty0, cx, ty0 + hdr_h)
            pdf.fill_rgb(1.0, 0.84, 0.0) if sp["idx"] == active_idx else pdf.fill_rgb(1.0, 1.0, 1.0)
            s_lines = pdf.wrap_text(sp["short_name"], val_w - 10, size=7.2)
            pdf.text(cx + 5, ty0 + 14, s_lines[0], size=7.2)
            pdf.fill_rgb(0.72, 0.72, 0.72)
            pdf.text(cx + 5, ty0 + 26, sp["model_code"][:22], size=6.2)

        # Data rows
        for ri, (rk_id, rk_lbl) in enumerate(row_keys):
            ry = ty0 + hdr_h + ri * row_h
            bg_v = 0.03 if ri % 2 == 0 else 0.06
            pdf.fill_rgb(bg_v, bg_v, bg_v)
            pdf.rect(tx0, ry, tw, row_h, fill=True, stroke=False)

            pdf.fill_rgb(1.0, 0.84, 0.0)
            for li, ln in enumerate(pdf.wrap_text(rk_lbl, param_w - 10, size=6.9)[:3]):
                pdf.text(tx0 + 5, ry + 13 + li * 10.5, ln, size=6.9)

            for ci, sp in enumerate(subset):
                cx = tx0 + param_w + ci * val_w
                if sp["idx"] == active_idx:
                    pdf.fill_rgb(0.09, 0.07, 0.0) if ri % 2 == 0 else pdf.fill_rgb(0.12, 0.09, 0.0)
                    pdf.rect(cx, ry, val_w, row_h, fill=True, stroke=False)
                pdf.stroke_rgb(0.20, 0.20, 0.20)
                pdf.line_w(0.5)
                pdf.line(cx, ry, cx, ry + row_h)

                pdf.fill_rgb(1.0, 1.0, 1.0) if sp["idx"] == active_idx else pdf.fill_rgb(0.90, 0.90, 0.90)
                val_lines = pdf.wrap_text(sp["values"][rk_id], val_w - 10, size=6.5)
                for vi, vln in enumerate(val_lines[:5]):
                    pdf.text(cx + 5, ry + 12 + vi * 9.5, vln, size=6.5)

            pdf.stroke_rgb(0.24, 0.24, 0.24)
            pdf.line_w(0.5)
            pdf.line(tx0, ry + row_h, tx0 + tw, ry + row_h)

        # Outer gold frame
        pdf.stroke_rgb(1.0, 0.84, 0.0)
        pdf.line_w(1.0)
        pdf.rect(tx0, ty0, tw, hdr_h + len(row_keys) * row_h, fill=False, stroke=True)

    draw_specs_table_page(2, (0, 1, 2, 3))
    draw_specs_table_page(3, (4, 5, 6))

    # -------------------------------------------------------------------------
    # PAGE 4 & PAGE 5: VECTOR 3D MODELS OF ALL 7 SUN SENSORS (CLIPPED CLEANLY)
    # -------------------------------------------------------------------------
    draw_3d_quad_page(
        4,
        "3D МОДЕЛИ ДАТЧИКОВ (МОДЕЛИ 1–4) И ВЕКТОР СОЛНЕЧНЫХ ЛУЧЕЙ"
        if is_ru
        else "3D SENSOR GEOMETRIC MODELS (SENSORS 1–4) & SOLAR RAY VECTORS",
        [
            (0, 24,  76,  266, 358),
            (1, 305, 76,  266, 358),
            (2, 24,  450, 266, 358),
            (3, 305, 450, 266, 358),
        ],
    )
    draw_3d_quad_page(
        5,
        "3D МОДЕЛИ ДАТЧИКОВ (МОДЕЛИ 5–7) И ВЕКТОР СОЛНЕЧНЫХ ЛУЧЕЙ"
        if is_ru
        else "3D SENSOR GEOMETRIC MODELS (SENSORS 5–7) & SOLAR RAY VECTORS",
        [
            (4, 24,  76,  266, 358),
            (5, 305, 76,  266, 358),
            (6, 164, 450, 266, 358),
        ],
    )

    # -------------------------------------------------------------------------
    # PAGE 6 & PAGE 7: ELECTRICAL WIRING SCHEMATICS FOR ALL 7 SENSORS
    # -------------------------------------------------------------------------
    pdf.new_page()
    draw_page_header(
        "ЭЛЕКТРИЧЕСКИЕ СХЕМЫ ПОДКЛЮЧЕНИЯ (МОДЕЛИ 1–4)"
        if is_ru
        else "ELECTRICAL WIRING & INTERFACE SCHEMATICS (SENSORS 1–4)",
        6,
    )
    for k, s_i in enumerate((0, 1, 2, 3)):
        adapter = PdfDrawAdapter(pdf, 24, 74 + k * 186)
        draw_wiring_schematic(adapter, s_i, lang, 547, 180)

    pdf.new_page()
    draw_page_header(
        "ЭЛЕКТРИЧЕСКИЕ СХЕМЫ ПОДКЛЮЧЕНИЯ (МОДЕЛИ 5–7)"
        if is_ru
        else "ELECTRICAL WIRING & INTERFACE SCHEMATICS (SENSORS 5–7)",
        7,
    )
    for k, s_i in enumerate((4, 5, 6)):
        adapter = PdfDrawAdapter(pdf, 24, 78 + k * 244)
        draw_wiring_schematic(adapter, s_i, lang, 547, 232)

    # -------------------------------------------------------------------------
    # PAGE 8: FULL ELECTRICAL CIRCUIT SCHEMATIC (E3) FOR ACTIVE SENSOR & ADC
    # -------------------------------------------------------------------------
    pdf.new_page()
    sch_spec = get_circuit_schematic_spec(active_idx, adc_interface, lang)
    draw_page_header(
        f"ЭЛЕКТРИЧЕСКАЯ ПРИНЦИПИАЛЬНАЯ СХЕМА (Э3) — {sch_spec['adc_chip']}"
        if is_ru
        else f"ELECTRICAL CIRCUIT SCHEMATIC (E3) — {sch_spec['adc_chip']}",
        8,
    )
    e3_adapter = PdfDrawAdapter(pdf, 24, 74)
    draw_circuit_schematic(e3_adapter, active_idx, adc_interface, lang, 547, 348)

    pdf.fill_rgb(0.05, 0.05, 0.05)
    pdf.stroke_rgb(1.0, 0.84, 0.0)
    pdf.line_w(1.0)
    pdf.rect(24, 434, 547, 388, fill=True, stroke=True)
    pdf.fill_rgb(1.0, 0.84, 0.0)
    pdf.text(
        34, 452,
        "СПЕЦИФИКАЦИЯ КОМПОНЕНТОВ И ИНТЕРФЕЙСА (Э3)" if is_ru else "COMPONENT BOM & INTERFACE SPECIFICATION (E3)",
        size=10.0,
    )
    if active_idx == 6:
        bom_lines = (
            [
                "• Датчики: 4× ams OSRAM AS7331-AQF (OLGA-16, UVC 240–280 нм, адреса 0x74..0x77) + Pt1000 (0805)",
                "• Оптика: 4× синтетический УФ-кварц КУ-1 / JGS1 Ø13×2 мм (БЕЗ церия! T_UVC ≥ 92%)",
                "• Единая шина I²C: 400 кГц (без мультиплексора), изолятор ISO1540, 220 Ом, 2.2 кОм, REXT 3.3 МОм",
                "• АЦП Pt1000: TI ADS122C04 (TSSOP-16, 24-бит, I²C 0x40, IDAC1 = 250 мкА, R_REF = 2.49 кОм)",
                "• Защита SEL: 4× ключа LCL (10 мА, 200 мс) + BAV199 ESD + FB1 600 Ом + 8× 100 нФ",
            ]
            if is_ru
            else [
                "• Sensors: 4× ams OSRAM AS7331-AQF (OLGA-16, UVC 240–280 nm, 0x74..0x77) + Pt1000 (0805)",
                "• Optics: 4× Synthetic UV Fused Silica KU-1 / JGS1 Ø13×2 mm (NO Cerium! T_UVC >= 92%)",
                "• Single I²C Bus: 400 kHz (Zero-MUX), ISO1540 isolator, 220 Ω ESD, 2.2 kΩ pull-up, REXT 3.3 MΩ",
                "• Pt1000 ADC: TI ADS122C04 (TSSOP-16, 24-bit, I²C 0x40, IDAC1 = 250 µA, R_REF = 2.49 kΩ)",
                "• SEL Guard: 4× LCL switches (10 mA, 200 ms) + BAV199 ESD + FB1 600 Ω + 8× 100 nF",
            ]
        )
    elif sch_spec["is_digital"]:
        bom_lines = (
            [
                "• Датчики: 4× Vishay VEML4031X00 (0x29) / VEML40311X00 (0x10) + Pt1000 (0805)",
                "• Шины I²C: 2× изолированные I²C_X, I²C_Y (ISO1540 / TCA9517, 220 Ом, 2.2 кОм)",
                "• АЦП Pt1000: TI ADS122C04 (TSSOP-16, 24-бит, I²C 0x40, IDAC1 = 250 мкА, CRC-16)",
                "• Опорный резистор: R_REF = 2.49 кОм (0.05%, 5 ppm/°C) + ФНЧ 1.0 кОм / 47 нФ",
                "• Защита SEL: 4× ключа LCL (10 мА, 200 мс) + BAV199 ESD + FB1 600 Ом",
            ]
            if is_ru
            else [
                "• Sensors: 4× Vishay VEML4031X00 (0x29) / VEML40311X00 (0x10) + Pt1000 (0805)",
                "• Dual I²C Buses: Isolated I²C_X & I²C_Y (ISO1540 / TCA9517, 220 Ω, 2.2 kΩ)",
                "• Pt1000 ADC: TI ADS122C04 (TSSOP-16, 24-bit, I²C 0x40, IDAC1 = 250 µA, CRC-16)",
                "• Reference: R_REF = 2.49 kΩ (0.05%, 5 ppm/°C) + 1.0 kΩ / 47 nF LPF",
                "• SEL Guard: 4× LCL switches (10 mA, 200 ms) + BAV199 ESD + FB1 600 Ω",
            ]
        )
    elif active_idx == 5:
        bom_lines = (
            [
                "• Датчик: 1× Toshiba TCD1254GFG (16-pin GLCC, 2500 пикс., 5.25 мкм) + Pt1000 (0805)",
                "• Видео-тракт: буфер TI OPA350 (OS) + нормирующий каскад и активный ФНЧ на TI OPA388",
                "• Тактирование: 74HC04 (SH / ICG / fM = 2 МГц, 3.3 В КМОП) + демпферы 33 Ом",
                f"• АЦП: {sch_spec['adc_chip']} | {sch_spec['pga_hint']}",
                "• Термоконтроль: IDAC1 (250 мкА) -> R13 2.49 кОм -> Pt1000 + подогреватель 1206 (22 Ом)",
                "• Защита / Питание: BAV199 ESD, LCL (30 мА / 200 мс), FB1 600 Ом, +3.3 В",
            ]
            if is_ru
            else [
                "• Sensor: 1× Toshiba TCD1254GFG (16-pin GLCC, 2500 px, 5.25 µm) + Pt1000 (0805)",
                "• Video Front-End: TI OPA350 buffer (OS) + TI OPA388 conditioning & Active LPF",
                "• Clock Driver: 74HC04 (SH / ICG / fM = 2 MHz, 3.3 V CMOS) + 33 Ω series damping",
                f"• ADC: {sch_spec['adc_chip']} | {sch_spec['pga_hint']}",
                "• Thermal Loop: IDAC1 (250 µA) -> R13 2.49 kΩ -> Pt1000 + 1206 22 Ω shadow heater",
                "• Protection / Power: BAV199 ESD, LCL (30 mA / 200 ms), FB1 600 Ω, +3.3 V",
            ]
        )
    else:
        bom_lines = (
            [
                f"• Датчик: {TEXTS[lang]['sensors'][active_idx]} + Pt1000 (0805)",
                "• ТИУ и ФНЧ: TI OPA388 / OPA4388 (Zero-Drift): Rf=1.00 кОм 0.1%, Cf=10 нФ; ФНЧ 1.0 кОм/47 нФ",
                "• Опора VMID: TI OPA388 (U2, SOT-23-5) + R9/R10 10.0 кОм 0.1% -> VMID = +1.650 В (VR=0 В)",
                f"• АЦП: {sch_spec['adc_chip']} | {sch_spec['pga_hint']}",
                "• Канал Pt1000: IDAC1 (250 мкА) -> R13 2.49 кОм (0.05%, 5 ppm) -> Pt1000 -> VMID",
                "• Защита / Питание: 5× BAV199 ESD, LCL (30 мА/200 мс), FB1 BLM18PG601SN1D, +3.3 В",
            ]
            if is_ru
            else [
                f"• Sensor: {TEXTS[lang]['sensors'][active_idx]} + Pt1000 (0805)",
                "• TIA & Active LPF: TI OPA388 / OPA4388 (Zero-Drift): Rf=1.00 kΩ 0.1%, Cf=10 nF; LPF 1.0 kΩ/47 nF",
                "• VMID Reference: TI OPA388 (U2, SOT-23-5) + R9/R10 10.0 kΩ 0.1% -> VMID = +1.650 V (VR=0 V)",
                f"• ADC: {sch_spec['adc_chip']} | {sch_spec['pga_hint']}",
                "• Pt1000 Channel: IDAC1 (250 µA) -> R13 2.49 kΩ (0.05%, 5 ppm) -> Pt1000 -> VMID",
                "• Protection / Power: 5× BAV199 ESD, LCL (30 mA/200 ms), FB1 BLM18PG601SN1D, +3.3 V",
            ]
        )

    yb = 472
    for ln_b in bom_lines:
        pdf.fill_rgb(0.95, 0.95, 0.95)
        for wln in pdf.wrap_text(ln_b, 520, size=8.2):
            pdf.text(36, yb, wln, size=8.2)
            yb += 13
        yb += 4

    pdf.fill_rgb(1.0, 0.84, 0.0)
    pdf.text(34, yb + 8, "ПРИМЕЧАНИЯ:" if is_ru else "DESIGN NOTES:", size=9.0)
    yn = yb + 24
    for n_ln in sch_spec["notes"]:
        pdf.fill_rgb(0.85, 0.85, 0.85)
        for wln in pdf.wrap_text(n_ln, 520, size=7.8):
            if yn <= 812:
                pdf.text(36, yn, wln, size=7.8)
            yn += 11.5
        yn += 3.5

    # -------------------------------------------------------------------------
    # PAGE 7+: COMPLETE SOURCE CODE LISTINGS FOR ALL 7 SENSORS (NO TRUNCATION)
    # -------------------------------------------------------------------------
    def start_code_page(pnum, cont=False):
        pdf.new_page()
        if is_ru:
            t_str = (
                "МАТЕМАТИЧЕСКИЕ МОДЕЛИ И КОД ВЫЧИСЛЕНИЯ УГЛОВ СОЛНЦА (ПРОДОЛЖЕНИЕ)"
                if cont
                else "МАТЕМАТИЧЕСКИЕ МОДЕЛИ И КОД ВЫЧИСЛЕНИЯ УГЛОВ СОЛНЦА (ВСЕ 7 МОДЕЛЕЙ)"
            )
        else:
            t_str = (
                "MATHEMATICAL MODELS & SUN ANGLE CALCULATION SOURCE CODE (CONT.)"
                if cont
                else "MATHEMATICAL MODELS & SUN ANGLE CALCULATION SOURCE CODE (ALL 7 SENSORS)"
            )
        draw_page_header(t_str, pnum)
        return 76.0

    code_page = 9
    y_code = start_code_page(code_page, cont=False)
    code_fs = 7.0
    code_lh = 8.6
    max_code_w = 530.0

    def wrap_code_line(raw_ln):
        if pdf.measure_text(raw_ln, code_fs) <= max_code_w:
            return [raw_ln]
        indent = "    "
        chunks = []
        rem = raw_ln
        while rem:
            if pdf.measure_text(rem, code_fs) <= max_code_w:
                chunks.append(rem)
                break
            cut = min(len(rem), 92)
            while cut > 20 and pdf.measure_text(rem[:cut], code_fs) > max_code_w:
                cut -= 1
            sp = rem.rfind(" ", 20, cut)
            if sp > 20:
                cut = sp
            chunks.append(rem[:cut])
            rem = indent + rem[cut:].lstrip()
        return chunks

    for s_i in range(7):
        wrapped_rows = []
        for raw_ln in CODE_LISTINGS[s_i].strip().splitlines():
            if not raw_ln.strip():
                wrapped_rows.append(("", False))
                continue
            is_comment = raw_ln.strip().startswith(("//", "#"))
            for part in wrap_code_line(raw_ln):
                wrapped_rows.append((part, is_comment))

        # Split across pages seamlessly if a single listing exceeds remaining page height
        idx_r = 0
        while idx_r < len(wrapped_rows):
            avail_h = 820.0 - y_code
            max_rows = int((avail_h - 14.0) // code_lh)
            if max_rows < 6:
                code_page += 1
                y_code = start_code_page(code_page, cont=True)
                avail_h = 820.0 - y_code
                max_rows = int((avail_h - 14.0) // code_lh)

            chunk = wrapped_rows[idx_r : idx_r + max_rows]
            box_h = len(chunk) * code_lh + 12.0
            pdf.fill_rgb(0.04, 0.04, 0.04)
            pdf.stroke_rgb(0.8, 0.07, 0.07)
            pdf.line_w(0.8)
            pdf.rect(24, y_code, 547, box_h, fill=True, stroke=True)

            yy = y_code + 10.0
            for txt_ln, is_comment in chunk:
                if txt_ln:
                    if is_comment:
                        pdf.fill_rgb(1.0, 0.84, 0.0)
                    else:
                        pdf.fill_rgb(0.95, 0.95, 0.95)
                    pdf.text(32, yy, txt_ln, size=code_fs)
                yy += code_lh

            y_code += box_h + 8.0
            idx_r += len(chunk)

    pdf.save(pdf_path)


# =============================================================================
# MAIN WINDOWS TKINTER GUI APPLICATION
# =============================================================================
class SunSensorSimulatorApp:
    def __init__(self, root):
        self.root = root
        self.lang = "RU"
        self.theme = "dark"
        self.sensor_idx = 0
        self.adc_interface = "SPI"
        self.show_lid = True
        self.sweeping = False
        self.sweep_phase = 0.0
        self._sch_dlg = None
        self._sch_canvas = None
        self._sch_btn_spi = None
        self._sch_btn_i2c = None
        self._sch_lbl_dig = None
        self._slider_rows = []
        self._preset_btns = []

        # 3D Camera orbit state
        self.cam_yaw = 35.0
        self.cam_pitch = 26.0
        self.cam_zoom = 5.2
        self._drag_last = None

        # Configure standard non-resizable Windows window at (10, 10)
        self.root.overrideredirect(False)
        self.root.resizable(False, False)
        self.root.geometry(f"{WIN_W}x{WIN_H}+{WIN_X}+{WIN_Y}")
        self.root.configure(bg=THEMES[self.theme]["bg_main"])
        self.root.title(TEXTS[self.lang]["win_title"])

        # Tkinter variables
        self.var_tx = tk.DoubleVar(value=12.0)
        self.var_ty = tk.DoubleVar(value=-8.0)
        self.var_flux = tk.DoubleVar(value=1361.0)
        self.var_temp = tk.DoubleVar(value=20.0)

        self._setup_ttk_styles()
        self._build_ui()
        self._apply_language()
        self._apply_theme()

        # Guarantee exact (10, 10) window placement after layout
        self.root.update_idletasks()
        self.root.geometry(f"{WIN_W}x{WIN_H}+{WIN_X}+{WIN_Y}")

    def _p(self):
        return THEMES[self.theme]

    def _setup_ttk_styles(self):
        """
        Configure ttk 'clam' theme styles for both Dark and Light high-contrast UI themes.
        Explicitly maps `readonly`, `active`, and `focus` states on Black.TCombobox
        so the sensor selector font renders in red across Tk 8.6 and 9.0.
        """
        p = self._p()
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except Exception:
            pass

        style.configure(
            "Black.TCombobox",
            fieldbackground=p["bg_input"],
            background=p["bg_card"],
            foreground=p["fg_red"],
            arrowcolor=p["fg_yellow"],
            bordercolor=p["border_yellow"],
            lightcolor=p["border_yellow"],
            darkcolor=p["border_yellow"],
            selectbackground=p["bg_input"],
            selectforeground=p["fg_red"],
        )
        style.map(
            "Black.TCombobox",
            fieldbackground=[("readonly", p["bg_input"]), ("disabled", p["bg_card"])],
            foreground=[("readonly", p["fg_red"]), ("active", p["fg_red"]), ("focus", p["fg_red"])],
            selectbackground=[("readonly", p["bg_input"])],
            selectforeground=[("readonly", p["fg_red"])],
        )
        self.root.option_add("*TCombobox*Listbox.background", p["bg_card"])
        self.root.option_add("*TCombobox*Listbox.foreground", p["fg_red"])
        self.root.option_add("*TCombobox*Listbox.selectBackground", p["bg_red_btn"])
        self.root.option_add("*TCombobox*Listbox.selectForeground", p["fg_red_btn"])

        style.configure("Black.TNotebook", background=p["bg_main"], borderwidth=1, bordercolor=p["border_yellow"])
        style.configure(
            "Black.TNotebook.Tab",
            background=p["bg_card"],
            foreground=p["fg_primary"],
            padding=[12, 5],
            font=("Segoe UI", 9, "bold"),
            bordercolor=p["border_red"],
        )
        style.map(
            "Black.TNotebook.Tab",
            background=[("selected", p["bg_red_btn"]), ("active", p["tab_hover"])],
            foreground=[("selected", p["fg_red_btn"]), ("active", p["fg_yellow"])],
        )

    def _make_btn(self, parent, text, cmd, fg=None, bg=None, border=None, width=None):
        p = self._p()
        fg = p["fg_yellow"] if fg is None else fg
        bg = p["bg_card"] if bg is None else bg
        border = p["border_yellow"] if border is None else border
        btn = tk.Button(
            parent,
            text=text,
            command=cmd,
            fg=fg,
            bg=bg,
            activeforeground=p["btn_active_fg"],
            activebackground=p["btn_active_bg"],
            relief=tk.FLAT,
            bd=0,
            highlightthickness=1,
            highlightbackground=border,
            highlightcolor=p["fg_red"],
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
            padx=10,
            pady=4,
        )
        if width is not None:
            btn.configure(width=width)
        return btn

    def _build_ui(self):
        p = self._p()
        # ---------------------------------------------------------------------
        # TOP HEADER & TOOLBAR (About, Language, Theme, PDF, Exit)
        # ---------------------------------------------------------------------
        self._top_bar = tk.Frame(self.root, bg=p["bg_panel"], highlightbackground=p["border_yellow"], highlightthickness=1)
        self._top_bar.pack(side=tk.TOP, fill=tk.X, padx=6, pady=(6, 4))

        self.lbl_header = tk.Label(
            self._top_bar,
            text="",
            bg=p["bg_panel"],
            fg=p["fg_yellow"],
            font=("Segoe UI", 11, "bold"),
        )
        self.lbl_header.pack(side=tk.LEFT, padx=10, pady=6)

        self._btn_box = tk.Frame(self._top_bar, bg=p["bg_panel"])
        self._btn_box.pack(side=tk.RIGHT, padx=8, pady=4)

        self.btn_exit = self._make_btn(self._btn_box, "", self._on_exit, fg=p["fg_red_close"], bg=p["bg_red_btn"], border=p["fg_red"])
        self.btn_exit.pack(side=tk.RIGHT, padx=(6, 0))

        self.btn_pdf = self._make_btn(self._btn_box, "", self._on_export_pdf, fg=p["fg_yellow"], bg=p["bg_accent"], border=p["border_yellow"])
        self.btn_pdf.pack(side=tk.RIGHT, padx=4)

        self.btn_theme = self._make_btn(self._btn_box, "", self._on_toggle_theme, fg=p["fg_yellow"], bg=p["bg_card"], border=p["border_white"])
        self.btn_theme.pack(side=tk.RIGHT, padx=4)

        self.btn_lang = self._make_btn(self._btn_box, "", self._on_toggle_lang, fg=p["fg_primary"], bg=p["bg_card"], border=p["border_white"])
        self.btn_lang.pack(side=tk.RIGHT, padx=4)

        self.btn_about = self._make_btn(self._btn_box, "", self._on_about, fg=p["fg_yellow"], bg=p["bg_card"], border=p["border_yellow"])
        self.btn_about.pack(side=tk.RIGHT, padx=4)

        # Sensor Selection Sub-bar
        self._sel_bar = tk.Frame(self.root, bg=p["bg_main"])
        self._sel_bar.pack(side=tk.TOP, fill=tk.X, padx=6, pady=(0, 4))

        self.lbl_sensor = tk.Label(self._sel_bar, text="", bg=p["bg_main"], fg=p["fg_primary"], font=("Segoe UI", 10, "bold"))
        self.lbl_sensor.pack(side=tk.LEFT, padx=(4, 8))

        self.cmb_sensor = ttk.Combobox(
            self._sel_bar,
            state="readonly",
            width=52,
            style="Black.TCombobox",
            foreground=p["fg_red"],
            font=("Segoe UI", 10, "bold"),
        )
        self.cmb_sensor.pack(side=tk.LEFT, padx=2)
        self.cmb_sensor.bind("<<ComboboxSelected>>", self._on_sensor_changed)

        # ADC interface switch (SPI: ADS124S08 / I2C: 2x ADS122C04) + Generate E3 Schematic button
        self.lbl_adc = tk.Label(self._sel_bar, text="", bg=p["bg_main"], fg=p["fg_dim"], font=("Segoe UI", 9, "bold"))
        self.lbl_adc.pack(side=tk.LEFT, padx=(12, 4))

        self.btn_adc_spi = self._make_btn(self._sel_bar, "", lambda: self._set_adc_interface("SPI"), fg=p["adc_spi_fg"], bg=p["adc_spi_bg"], border=p["border_yellow"])
        self.btn_adc_spi.pack(side=tk.LEFT, padx=2)

        self.btn_adc_i2c = self._make_btn(self._sel_bar, "", lambda: self._set_adc_interface("I2C"), fg=p["fg_primary"], bg=p["bg_card"], border=p["fg_cyan"])
        self.btn_adc_i2c.pack(side=tk.LEFT, padx=2)

        self.lbl_adc_digital = tk.Label(self._sel_bar, text="", bg=p["adc_dig_bg"], fg=p["adc_dig_fg"], font=("Consolas", 9, "bold"), padx=6, pady=3)

        self.btn_specs = self._make_btn(self._sel_bar, "", self._on_open_specs, fg=p["fg_primary"], bg=p["bg_card"], border=p["border_yellow"])
        self.btn_specs.pack(side=tk.RIGHT, padx=(4, 4))

        self.btn_schematic = self._make_btn(self._sel_bar, "", self._on_open_schematic, fg=p["fg_yellow"], bg=p["bg_accent"], border=p["border_yellow"])
        self.btn_schematic.pack(side=tk.RIGHT, padx=(8, 4))

        # ---------------------------------------------------------------------
        # MAIN 3-COLUMN WORKSPACE
        # ---------------------------------------------------------------------
        self._workspace = tk.Frame(self.root, bg=p["bg_main"])
        self._workspace.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=6, pady=2)

        # === COLUMN 1 (LEFT): 3D Sensor & Sun Viewport + Sun Controls ===
        self._col_left = tk.Frame(self._workspace, bg=p["bg_main"], width=500)
        self._col_left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 5))
        self._col_left.pack_propagate(False)

        self.frm_3d = tk.LabelFrame(
            self._col_left, text="", bg=p["bg_panel"], fg=p["fg_yellow"], font=("Segoe UI", 9, "bold"),
            bd=1, relief=tk.SOLID, highlightbackground=p["border_yellow"], highlightthickness=1
        )
        self.frm_3d.pack(side=tk.TOP, fill=tk.X, pady=(0, 5))

        self.cv_3d = tk.Canvas(self.frm_3d, width=486, height=405, bg=p["bg_canvas"], highlightthickness=0)
        self.cv_3d.pack(padx=4, pady=(4, 2))
        self.cv_3d.bind("<ButtonPress-1>", self._on_3d_press)
        self.cv_3d.bind("<B1-Motion>", self._on_3d_drag)
        self.cv_3d.bind("<MouseWheel>", self._on_3d_wheel)

        self._cam_bar = tk.Frame(self.frm_3d, bg=p["bg_panel"])
        self._cam_bar.pack(fill=tk.X, padx=4, pady=(2, 4))

        self.btn_cam_iso = self._make_btn(self._cam_bar, "ISO", lambda: self._set_cam(35.0, 26.0, 5.2), width=6)
        self.btn_cam_iso.pack(side=tk.LEFT, padx=2)
        self.btn_cam_top = self._make_btn(self._cam_bar, "TOP", lambda: self._set_cam(0.0, 89.0, 5.5), width=7)
        self.btn_cam_top.pack(side=tk.LEFT, padx=2)
        self.btn_cam_side = self._make_btn(self._cam_bar, "SIDE", lambda: self._set_cam(0.0, 4.0, 5.2), width=7)
        self.btn_cam_side.pack(side=tk.LEFT, padx=2)
        self.btn_cam_lid = self._make_btn(self._cam_bar, "", self._toggle_lid, fg=p["fg_primary"], border=p["fg_red"])
        self.btn_cam_lid.pack(side=tk.LEFT, padx=2)
        self.btn_cam_rst = self._make_btn(self._cam_bar, "", lambda: self._set_cam(35.0, 26.0, 5.2), fg=p["fg_yellow"])
        self.btn_cam_rst.pack(side=tk.RIGHT, padx=2)

        # Sun Position & Environment Controls Frame
        self.frm_sun = tk.LabelFrame(
            self._col_left, text="", bg=p["bg_panel"], fg=p["fg_red"], font=("Segoe UI", 9, "bold"),
            bd=1, relief=tk.SOLID, highlightbackground=p["border_red"], highlightthickness=1
        )
        self.frm_sun.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        self.lbl_tx = self._add_slider_row(self.frm_sun, self.var_tx, -60.0, 60.0, 0.5, "fg_yellow")
        self.lbl_ty = self._add_slider_row(self.frm_sun, self.var_ty, -60.0, 60.0, 0.5, "fg_yellow")
        self.lbl_flux = self._add_slider_row(self.frm_sun, self.var_flux, 200.0, 1450.0, 10.0, "fg_primary")
        self.lbl_temp = self._add_slider_row(self.frm_sun, self.var_temp, -60.0, 115.0, 1.0, "fg_primary")

        self._preset_bar = tk.Frame(self.frm_sun, bg=p["bg_panel"])
        self._preset_bar.pack(fill=tk.X, padx=6, pady=(4, 4))

        self._preset_btns = []
        for p_lbl, px, py in [("0°, 0°", 0.0, 0.0), ("+15°, -10°", 15.0, -10.0), ("-25°, +20°", -25.0, 20.0), ("+40°, -35°", 40.0, -35.0)]:
            b = self._make_btn(self._preset_bar, p_lbl, lambda x=px, y=py: self._set_sun_angles(x, y), fg=p["fg_primary"], border=p["border_white"])
            b.pack(side=tk.LEFT, padx=2)
            self._preset_btns.append(b)

        self.btn_sweep = self._make_btn(self._preset_bar, "", self._toggle_sweep, fg=p["fg_red_btn"], bg=p["bg_red_btn"], border=p["fg_red"])
        self.btn_sweep.pack(side=tk.RIGHT, padx=2)

        # === COLUMN 2 (CENTER): Computed Angles & Live Sensor Telemetry ===
        self._col_mid = tk.Frame(self._workspace, bg=p["bg_main"], width=350)
        self._col_mid.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 5))
        self._col_mid.pack_propagate(False)

        self.frm_calc = tk.LabelFrame(
            self._col_mid, text="", bg=p["bg_panel"], fg=p["fg_yellow"], font=("Segoe UI", 9, "bold"),
            bd=1, relief=tk.SOLID, highlightbackground=p["border_yellow"], highlightthickness=1
        )
        self.frm_calc.pack(side=tk.TOP, fill=tk.X, pady=(0, 5))

        self._grid_c = tk.Frame(self.frm_calc, bg=p["bg_panel"])
        self._grid_c.pack(fill=tk.X, padx=8, pady=6)

        self.lbl_calc_x_t = tk.Label(self._grid_c, text="", bg=p["bg_panel"], fg=p["fg_primary"], font=("Segoe UI", 9, "bold"))
        self.lbl_calc_x_t.grid(row=0, column=0, sticky="w", pady=2)
        self.lbl_calc_x_v = tk.Label(self._grid_c, text="+0.000°", bg=p["bg_panel"], fg=p["fg_yellow"], font=("Consolas", 14, "bold"))
        self.lbl_calc_x_v.grid(row=0, column=1, sticky="e", padx=6)

        self.lbl_calc_y_t = tk.Label(self._grid_c, text="", bg=p["bg_panel"], fg=p["fg_primary"], font=("Segoe UI", 9, "bold"))
        self.lbl_calc_y_t.grid(row=1, column=0, sticky="w", pady=2)
        self.lbl_calc_y_v = tk.Label(self._grid_c, text="+0.000°", bg=p["bg_panel"], fg=p["fg_yellow"], font=("Consolas", 14, "bold"))
        self.lbl_calc_y_v.grid(row=1, column=1, sticky="e", padx=6)

        self.lbl_err_t = tk.Label(self._grid_c, text="", bg=p["bg_panel"], fg=p["fg_dim"], font=("Segoe UI", 9))
        self.lbl_err_t.grid(row=2, column=0, sticky="w", pady=2)
        self.lbl_err_v = tk.Label(self._grid_c, text="0.000°, 0.000°", bg=p["bg_panel"], fg=p["fg_primary"], font=("Consolas", 9, "bold"))
        self.lbl_err_v.grid(row=2, column=1, sticky="e", padx=6)

        self.lbl_norm_t = tk.Label(self._grid_c, text="", bg=p["bg_panel"], fg=p["fg_dim"], font=("Segoe UI", 9))
        self.lbl_norm_t.grid(row=3, column=0, sticky="w", pady=2)
        self.lbl_norm_v = tk.Label(self._grid_c, text="+0.000, +0.000", bg=p["bg_panel"], fg=p["fg_yellow"], font=("Consolas", 9, "bold"))
        self.lbl_norm_v.grid(row=3, column=1, sticky="e", padx=6)

        self.lbl_fov_t = tk.Label(self._grid_c, text="", bg=p["bg_panel"], fg=p["fg_dim"], font=("Segoe UI", 9))
        self.lbl_fov_t.grid(row=4, column=0, sticky="w", pady=(4, 2))
        self.lbl_fov_v = tk.Label(self._grid_c, text="", bg=p["bg_card"], fg=p["fg_yellow"], font=("Segoe UI", 9, "bold"), padx=6, pady=2)
        self.lbl_fov_v.grid(row=4, column=1, sticky="e", padx=6, pady=(4, 2))
        self._grid_c.columnconfigure(1, weight=1)

        self.frm_telem = tk.LabelFrame(
            self._col_mid, text="", bg=p["bg_panel"], fg=p["fg_yellow"], font=("Segoe UI", 9, "bold"),
            bd=1, relief=tk.SOLID, highlightbackground=p["border_red"], highlightthickness=1
        )
        self.frm_telem.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        self.cv_telem = tk.Canvas(self.frm_telem, width=336, height=480, bg=p["bg_main"], highlightthickness=0)
        self.cv_telem.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)

        # === COLUMN 3 (RIGHT): Notebook (Wiring Schematic + Angle Calculation Code) ===
        self._col_right = tk.Frame(self._workspace, bg=p["bg_main"])
        self._col_right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.nb = ttk.Notebook(self._col_right, style="Black.TNotebook")
        self.nb.pack(fill=tk.BOTH, expand=True)

        self.tab_wire_frm = tk.Frame(self.nb, bg=p["bg_main"])
        self.nb.add(self.tab_wire_frm, text="")

        self.cv_wire = tk.Canvas(self.tab_wire_frm, width=482, height=665, bg=p["bg_main"], highlightthickness=0)
        self.cv_wire.pack(fill=tk.BOTH, expand=True, padx=3, pady=3)

        self.tab_code_frm = tk.Frame(self.nb, bg=p["bg_main"])
        self.nb.add(self.tab_code_frm, text="")

        self._code_top = tk.Frame(self.tab_code_frm, bg=p["bg_panel"])
        self._code_top.pack(fill=tk.X, padx=4, pady=(4, 2))
        self.btn_copy_code = self._make_btn(self._code_top, "", self._copy_code, fg=p["fg_yellow"], border=p["border_yellow"])
        self.btn_copy_code.pack(side=tk.RIGHT, padx=4, pady=2)

        self.txt_code = tk.Text(
            self.tab_code_frm,
            bg=p["bg_main"],
            fg=p["fg_primary"],
            insertbackground=p["fg_yellow"],
            selectbackground=p["bg_red_btn"],
            selectforeground=p["fg_red_btn"],
            font=("Consolas", 9),
            wrap=tk.NONE,
            bd=1,
            relief=tk.SOLID,
            highlightbackground=p["border_yellow"],
            highlightthickness=1,
        )
        self.txt_code.pack(fill=tk.BOTH, expand=True, padx=4, pady=(0, 4))
        self._configure_code_tags()

        # ---------------------------------------------------------------------
        # BOTTOM STATUS BAR
        # ---------------------------------------------------------------------
        self.lbl_status = tk.Label(
            self.root,
            text="",
            bg=p["bg_panel"],
            fg=p["fg_primary"],
            anchor="w",
            font=("Segoe UI", 8),
            padx=10,
            pady=3,
            highlightbackground=p["border_red"],
            highlightthickness=1,
        )
        self.lbl_status.pack(side=tk.BOTTOM, fill=tk.X, padx=6, pady=(2, 6))

    def _add_slider_row(self, parent, var, vmin, vmax, res, val_color_key):
        p = self._p()
        row = tk.Frame(parent, bg=p["bg_panel"])
        row.pack(fill=tk.X, padx=6, pady=2)

        lbl = tk.Label(row, text="", width=20, anchor="w", bg=p["bg_panel"], fg=p["fg_primary"], font=("Segoe UI", 9, "bold"))
        lbl.pack(side=tk.LEFT)

        val_lbl = tk.Label(row, textvariable=var, width=7, anchor="e", bg=p["bg_input"], fg=p[val_color_key], font=("Consolas", 9, "bold"))
        val_lbl.pack(side=tk.RIGHT, padx=(4, 0))

        scl = tk.Scale(
            row,
            variable=var,
            from_=vmin,
            to=vmax,
            resolution=res,
            orient=tk.HORIZONTAL,
            showvalue=False,
            bg=p["bg_panel"],
            fg=p["fg_yellow"],
            troughcolor=p["bg_input"],
            activebackground=p["fg_red"],
            highlightthickness=0,
            bd=0,
            sliderlength=16,
            command=lambda _v: self._update_simulation(),
        )
        scl.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=4)
        self._slider_rows.append((row, lbl, val_lbl, scl, val_color_key))
        return lbl

    def _configure_code_tags(self):
        p = self._p()
        self.txt_code.tag_configure("comment", foreground=p["fg_yellow"])
        self.txt_code.tag_configure("keyword", foreground=p["fg_red"], font=("Consolas", 9, "bold"))
        self.txt_code.tag_configure("normal", foreground=p["fg_primary"])

    def _populate_code_viewer(self):
        code = CODE_LISTINGS[self.sensor_idx]
        self.txt_code.configure(state=tk.NORMAL)
        self.txt_code.delete("1.0", tk.END)
        keywords = {"def", "return", "if", "else", "for", "in", "import", "float", "int", "void", "typedef", "struct", "#include", "#define"}
        for line in code.splitlines():
            stripped = line.strip()
            if stripped.startswith(("//", "#")) and not stripped.startswith(("#include", "#define")):
                self.txt_code.insert(tk.END, line + "\n", "comment")
            else:
                tokens = line.split(" ")
                for idx_t, tok in enumerate(tokens):
                    tag = "keyword" if tok.strip("():*,") in keywords else "normal"
                    self.txt_code.insert(tk.END, tok + (" " if idx_t < len(tokens) - 1 else ""), tag)
                self.txt_code.insert(tk.END, "\n")
        self.txt_code.configure(state=tk.DISABLED)

    # -------------------------------------------------------------------------
    # LANGUAGE, THEME & UI REFRESH
    # -------------------------------------------------------------------------
    def _apply_language(self):
        t = TEXTS[self.lang]
        self.root.title(t["win_title"])
        self.lbl_header.configure(text=t["header_title"])
        self.lbl_sensor.configure(text=t["sensor_lbl"])
        self.btn_about.configure(text=t["btn_about"])
        self.btn_lang.configure(text=t["btn_lang"])
        self.btn_theme.configure(text=t["btn_theme_dark"] if self.theme == "dark" else t["btn_theme_light"])
        self.btn_pdf.configure(text=t["btn_pdf"])
        self.btn_exit.configure(text=t["btn_exit"])
        self.lbl_adc.configure(text=t["adc_lbl"])
        self.btn_adc_spi.configure(text=t["adc_spi"])
        self.btn_adc_i2c.configure(text=t["adc_i2c"])
        self.lbl_adc_digital.configure(text=t["adc_digital_as7331"] if self.sensor_idx == 6 else t["adc_digital"])
        self.btn_schematic.configure(text=t["btn_schematic"])
        self.btn_specs.configure(text=t["btn_specs"])

        self.cmb_sensor["values"] = t["sensors"]
        self.cmb_sensor.current(self.sensor_idx)
        self._refresh_adc_controls()

        self.frm_3d.configure(text=t["grp_3d"])
        self.btn_cam_iso.configure(text=t["cam_iso"])
        self.btn_cam_top.configure(text=t["cam_top"])
        self.btn_cam_side.configure(text=t["cam_side"])
        self.btn_cam_lid.configure(text=t["cam_lid"] if self.show_lid else t["cam_lid_off"])
        self.btn_cam_rst.configure(text=t["cam_reset"])

        self.frm_sun.configure(text=t["grp_sun"])
        self.lbl_tx.configure(text=t["lbl_tx"])
        self.lbl_ty.configure(text=t["lbl_ty"])
        self.lbl_flux.configure(text=t["lbl_flux"])
        self.lbl_temp.configure(text=t["lbl_temp"])
        self.btn_sweep.configure(text=t["btn_sweep_stop"] if self.sweeping else t["btn_sweep"])

        self.frm_calc.configure(text=t["grp_calc"])
        self.lbl_calc_x_t.configure(text=t["lbl_calc_x"])
        self.lbl_calc_y_t.configure(text=t["lbl_calc_y"])
        self.lbl_err_t.configure(text=t["lbl_err"])
        self.lbl_norm_t.configure(text=t["lbl_norm"])
        self.lbl_fov_t.configure(text=t["lbl_fov_status"])

        self.frm_telem.configure(text=t["grp_telem"])
        self.nb.tab(0, text=t["tab_wire"])
        self.nb.tab(1, text=t["tab_code"])
        self.btn_copy_code.configure(text=t["btn_copy_code"])
        self.lbl_status.configure(text=t["status_ready"])

        self._populate_code_viewer()
        self._redraw_wiring()
        self._update_simulation()

    def _style_btn(self, btn, fg, bg, border):
        p = self._p()
        btn.configure(
            fg=fg,
            bg=bg,
            activeforeground=p["btn_active_fg"],
            activebackground=p["btn_active_bg"],
            highlightbackground=border,
            highlightcolor=p["fg_red"],
        )

    def _apply_theme(self):
        """Re-apply Dark or Light theme palette across all Tkinter widgets, ttk styles, and canvases."""
        p = self._p()
        t = TEXTS[self.lang]
        self._setup_ttk_styles()
        self.root.configure(bg=p["bg_main"])

        self._top_bar.configure(bg=p["bg_panel"], highlightbackground=p["border_yellow"])
        self.lbl_header.configure(bg=p["bg_panel"], fg=p["fg_yellow"])
        self._btn_box.configure(bg=p["bg_panel"])
        self._style_btn(self.btn_exit, p["fg_red_close"], p["bg_red_btn"], p["fg_red"])
        self._style_btn(self.btn_pdf, p["fg_yellow"], p["bg_accent"], p["border_yellow"])
        self._style_btn(self.btn_theme, p["fg_yellow"], p["bg_card"], p["border_white"])
        self.btn_theme.configure(text=t["btn_theme_dark"] if self.theme == "dark" else t["btn_theme_light"])
        self._style_btn(self.btn_lang, p["fg_primary"], p["bg_card"], p["border_white"])
        self._style_btn(self.btn_about, p["fg_yellow"], p["bg_card"], p["border_yellow"])

        self._sel_bar.configure(bg=p["bg_main"])
        self.lbl_sensor.configure(bg=p["bg_main"], fg=p["fg_primary"])
        self.cmb_sensor.configure(foreground=p["fg_red"])
        self.lbl_adc.configure(bg=p["bg_main"], fg=p["fg_dim"])
        self.lbl_adc_digital.configure(bg=p["adc_dig_bg"], fg=p["adc_dig_fg"])
        self._style_btn(self.btn_specs, p["fg_primary"], p["bg_card"], p["border_yellow"])
        self._style_btn(self.btn_schematic, p["fg_yellow"], p["bg_accent"], p["border_yellow"])

        self._workspace.configure(bg=p["bg_main"])
        self._col_left.configure(bg=p["bg_main"])
        self._col_mid.configure(bg=p["bg_main"])
        self._col_right.configure(bg=p["bg_main"])

        self.frm_3d.configure(bg=p["bg_panel"], fg=p["fg_yellow"], highlightbackground=p["border_yellow"])
        self.cv_3d.configure(bg=p["bg_canvas"])
        self._cam_bar.configure(bg=p["bg_panel"])
        self._style_btn(self.btn_cam_iso, p["fg_yellow"], p["bg_card"], p["border_yellow"])
        self._style_btn(self.btn_cam_top, p["fg_yellow"], p["bg_card"], p["border_yellow"])
        self._style_btn(self.btn_cam_side, p["fg_yellow"], p["bg_card"], p["border_yellow"])
        self._style_btn(self.btn_cam_lid, p["fg_primary"], p["bg_card"], p["fg_red"])
        self._style_btn(self.btn_cam_rst, p["fg_yellow"], p["bg_card"], p["border_white"])

        self.frm_sun.configure(bg=p["bg_panel"], fg=p["fg_red"], highlightbackground=p["border_red"])
        for row, lbl, val_lbl, scl, val_key in self._slider_rows:
            row.configure(bg=p["bg_panel"])
            lbl.configure(bg=p["bg_panel"], fg=p["fg_primary"])
            val_lbl.configure(bg=p["bg_input"], fg=p[val_key])
            scl.configure(bg=p["bg_panel"], fg=p["fg_yellow"], troughcolor=p["bg_input"], activebackground=p["fg_red"])
        self._preset_bar.configure(bg=p["bg_panel"])
        for b in self._preset_btns:
            self._style_btn(b, p["fg_primary"], p["bg_card"], p["border_white"])
        self._style_btn(self.btn_sweep, p["fg_red_btn"], p["bg_red_btn"], p["fg_red"])

        self.frm_calc.configure(bg=p["bg_panel"], fg=p["fg_yellow"], highlightbackground=p["border_yellow"])
        self._grid_c.configure(bg=p["bg_panel"])
        self.lbl_calc_x_t.configure(bg=p["bg_panel"], fg=p["fg_primary"])
        self.lbl_calc_x_v.configure(bg=p["bg_panel"], fg=p["fg_yellow"])
        self.lbl_calc_y_t.configure(bg=p["bg_panel"], fg=p["fg_primary"])
        self.lbl_calc_y_v.configure(bg=p["bg_panel"], fg=p["fg_yellow"])
        self.lbl_err_t.configure(bg=p["bg_panel"], fg=p["fg_dim"])
        self.lbl_err_v.configure(bg=p["bg_panel"], fg=p["fg_primary"])
        self.lbl_norm_t.configure(bg=p["bg_panel"], fg=p["fg_dim"])
        self.lbl_norm_v.configure(bg=p["bg_panel"], fg=p["fg_yellow"])
        self.lbl_fov_t.configure(bg=p["bg_panel"], fg=p["fg_dim"])

        self.frm_telem.configure(bg=p["bg_panel"], fg=p["fg_yellow"], highlightbackground=p["border_red"])
        self.cv_telem.configure(bg=p["bg_main"])

        self.tab_wire_frm.configure(bg=p["bg_main"])
        self.cv_wire.configure(bg=p["bg_main"])
        self.tab_code_frm.configure(bg=p["bg_main"])
        self._code_top.configure(bg=p["bg_panel"])
        self._style_btn(self.btn_copy_code, p["fg_yellow"], p["bg_card"], p["border_yellow"])
        self.txt_code.configure(
            bg=p["bg_main"],
            fg=p["fg_primary"],
            insertbackground=p["fg_yellow"],
            selectbackground=p["bg_red_btn"],
            selectforeground=p["fg_red_btn"],
            highlightbackground=p["border_yellow"],
        )
        self._configure_code_tags()
        self.lbl_status.configure(bg=p["bg_panel"], fg=p["fg_primary"], highlightbackground=p["border_red"])

        self._refresh_adc_controls()
        self._redraw_wiring()
        self._update_simulation()

    # -------------------------------------------------------------------------
    # SIMULATION UPDATE, 3D VIEWPORT & TELEMETRY BARS
    # -------------------------------------------------------------------------
    def _update_simulation(self):
        tx = float(self.var_tx.get())
        ty = float(self.var_ty.get())
        flux = float(self.var_flux.get())
        temp = float(self.var_temp.get())

        res = simulate_sensor(self.sensor_idx, tx, ty, flux, temp)
        t = TEXTS[self.lang]
        p = self._p()

        self.lbl_calc_x_v.configure(text=f"{res['tx_calc']:+7.3f}°")
        self.lbl_calc_y_v.configure(text=f"{res['ty_calc']:+7.3f}°")
        err_x = res["tx_calc"] - tx
        err_y = res["ty_calc"] - ty
        self.lbl_err_v.configure(text=f"{err_x:+.3f}°, {err_y:+.3f}°")
        self.lbl_norm_v.configure(text=f"{res['sx']:+.4f}, {res['sy']:+.4f}")

        if res["status"] == "OK":
            self.lbl_fov_v.configure(text=t["fov_ok"], fg=p["fov_ok_fg"], bg=p["fov_ok_bg"])
        elif res["status"] == "EDGE":
            self.lbl_fov_v.configure(text=t["fov_edge"], fg=p["fov_edge_fg"], bg=p["fov_edge_bg"])
        else:
            self.lbl_fov_v.configure(text=t["fov_out"], fg=p["fov_out_fg"], bg=p["fov_out_bg"])

        self._draw_telemetry_bars(res["channels"])
        self._draw_3d_viewport(tx, ty)

    def _draw_telemetry_bars(self, channels):
        p = self._p()
        cv = self.cv_telem
        cv.delete("all")
        w = int(cv.winfo_reqwidth())
        h = int(cv.winfo_reqheight())
        n = len(channels)
        step = max(56, (h - 16) // n)

        for idx, (name, val_txt, adc_cnt, frac) in enumerate(channels):
            y0 = 10 + idx * step
            cv.create_rectangle(4, y0, w - 6, y0 + step - 8, fill=p["telem_card"], outline=p["telem_border"], width=1)
            cv.create_text(12, y0 + 13, text=name, fill=p["fg_primary"], anchor="w", font=("Consolas", 9, "bold"))
            cv.create_text(w - 14, y0 + 13, text=val_txt, fill=p["fg_yellow"], anchor="e", font=("Consolas", 9, "bold"))

            bx0, bx1 = 12, w - 95
            by0, by1 = y0 + 26, y0 + 40
            cv.create_rectangle(bx0, by0, bx1, by1, fill=p["telem_track"], outline=p["telem_track_bdr"], width=1)
            f_clamped = max(0.0, min(1.0, frac))
            bar_col = p["fg_red"] if f_clamped > 0.95 else p["fg_yellow"]
            if f_clamped > 0.005:
                cv.create_rectangle(bx0 + 1, by0 + 1, bx0 + 1 + (bx1 - bx0 - 2) * f_clamped, by1 - 1, fill=bar_col, outline="")

            cv.create_text(w - 14, (by0 + by1) // 2, text=f"ADC:{adc_cnt:5d}", fill=p["fg_dim"], anchor="e", font=("Consolas", 8))

    def _draw_3d_viewport(self, tx_deg, ty_deg):
        """Render the 3D sensor housing, internal photodiodes, and AM0 Sun vector using layered backface-culled sorting."""
        p = self._p()
        is_light = (self.theme == "light")
        cv = self.cv_3d
        cv.delete("all")
        w = int(cv.winfo_reqwidth())
        h = int(cv.winfo_reqheight())
        cx2, cy2 = w * 0.50, h * 0.70

        # Subtle background optical crosshair guides
        cv.create_line(12, cy2, w - 12, cy2, fill=p["crosshair"], dash=(3, 4))
        cv.create_line(cx2, 12, cx2, h - 12, fill=p["crosshair"], dash=(3, 4))

        prims = build_3d_scene_primitives(self.sensor_idx, tx_deg, ty_deg, show_lid=self.show_lid)
        render_list = prepare_3d_render_list(
            prims, self.cam_yaw, self.cam_pitch, self.cam_zoom, cx2, cy2, min_sun_r=8.0
        )

        for it in render_list:
            if it[1] == "poly":
                _, _, pts2, fcol, ecol, lw = it
                flat = [coord for xy in pts2 for coord in xy]
                eff_ecol = _adapt_light_stroke(ecol) if is_light else ecol
                cv.create_polygon(*flat, fill=fcol, outline=eff_ecol, width=lw)
            elif it[1] == "line":
                _, _, q1, q2, lcol, lw = it
                eff_lcol = _adapt_light_stroke(lcol) if is_light else lcol
                cv.create_line(q1[0], q1[1], q2[0], q2[1], fill=eff_lcol, width=lw)
            elif it[1] == "sun":
                _, _, qs, r2 = it
                cv.create_oval(qs[0] - r2 * 1.45, qs[1] - r2 * 1.45, qs[0] + r2 * 1.45, qs[1] + r2 * 1.45, outline=p["fg_red"], width=1.5, dash=(3, 2))
                cv.create_oval(qs[0] - r2, qs[1] - r2, qs[0] + r2, qs[1] + r2, fill=p["sun_fill"], outline=p["sun_outline"], width=1.5)
                cv.create_text(qs[0], qs[1] - r2 - 11, text="SUN (AM0)", fill=p["fg_yellow"], font=("Consolas", 8, "bold"))

        t = TEXTS[self.lang]
        axis_legend = "X:RED  Y:AMB  Z:BLK" if is_light else "X:RED  Y:YEL  Z:WHT"
        cv.create_text(10, 12, text=f"YAW: {self.cam_yaw:5.1f}°  PITCH: {self.cam_pitch:4.1f}°  ZOOM: {self.cam_zoom:.1f}x", fill=p["fg_dim"], anchor="w", font=("Consolas", 8))
        cv.create_text(10, h - 12, text=t["hud_hint"], fill=p["fg_dim"], anchor="w", font=("Segoe UI", 8))
        cv.create_text(w - 10, 12, text=axis_legend, fill=p["fg_primary"], anchor="e", font=("Consolas", 8, "bold"))

    def _redraw_wiring(self):
        adapter = TkCanvasDrawAdapter(self.cv_wire)
        draw_wiring_schematic(adapter, self.sensor_idx, self.lang, 482, 665, theme=self.theme)

    # -------------------------------------------------------------------------
    # USER INTERACTION CALLBACKS
    # -------------------------------------------------------------------------
    def _on_sensor_changed(self, _event=None):
        self.sensor_idx = max(0, self.cmb_sensor.current())
        self.cmb_sensor.selection_clear()
        self._refresh_adc_controls()
        self._populate_code_viewer()
        self._redraw_wiring()
        self._redraw_circuit_dialog()
        self._update_simulation()

    def _set_adc_interface(self, iface):
        self.adc_interface = "I2C" if iface == "I2C" else "SPI"
        self._refresh_adc_controls()
        self._redraw_circuit_dialog()

    def _refresh_adc_controls(self):
        t = TEXTS[self.lang]
        p = self._p()
        is_dig = (self.sensor_idx in (2, 6))
        dig_txt = t["adc_digital_as7331"] if self.sensor_idx == 6 else t["adc_digital"]
        if is_dig:
            self.btn_adc_spi.pack_forget()
            self.btn_adc_i2c.pack_forget()
            self.lbl_adc_digital.configure(text=dig_txt, bg=p["adc_dig_bg"], fg=p["adc_dig_fg"])
            if not self.lbl_adc_digital.winfo_ismapped():
                self.lbl_adc_digital.pack(side=tk.LEFT, padx=2)
        else:
            self.lbl_adc_digital.pack_forget()
            if not self.btn_adc_spi.winfo_ismapped():
                self.btn_adc_spi.pack(side=tk.LEFT, padx=2)
            if not self.btn_adc_i2c.winfo_ismapped():
                self.btn_adc_i2c.pack(side=tk.LEFT, padx=2)
            if self.adc_interface == "SPI":
                self._style_btn(self.btn_adc_spi, p["adc_spi_fg"], p["adc_spi_bg"], p["border_yellow"])
                self._style_btn(self.btn_adc_i2c, p["fg_primary"], p["bg_card"], p["fg_cyan"])
            else:
                self._style_btn(self.btn_adc_spi, p["fg_primary"], p["bg_card"], p["border_yellow"])
                self._style_btn(self.btn_adc_i2c, p["adc_i2c_fg"], p["adc_i2c_bg"], p["fg_cyan"])

        if self._sch_dlg is not None and self._sch_dlg.winfo_exists():
            self._sch_dlg.title(t["sch_win_title"])
            if is_dig:
                self._sch_btn_spi.pack_forget()
                self._sch_btn_i2c.pack_forget()
                self._sch_lbl_dig.configure(text=dig_txt, bg=p["adc_dig_bg"], fg=p["adc_dig_fg"])
                if not self._sch_lbl_dig.winfo_ismapped():
                    self._sch_lbl_dig.pack(side=tk.LEFT, padx=4)
            else:
                self._sch_lbl_dig.pack_forget()
                self._sch_btn_spi.configure(text=t["adc_spi"])
                self._sch_btn_i2c.configure(text=t["adc_i2c"])
                if not self._sch_btn_spi.winfo_ismapped():
                    self._sch_btn_spi.pack(side=tk.LEFT, padx=3)
                if not self._sch_btn_i2c.winfo_ismapped():
                    self._sch_btn_i2c.pack(side=tk.LEFT, padx=3)
                if self.adc_interface == "SPI":
                    self._style_btn(self._sch_btn_spi, p["adc_spi_fg"], p["adc_spi_bg"], p["border_yellow"])
                    self._style_btn(self._sch_btn_i2c, p["fg_primary"], p["bg_card"], p["fg_cyan"])
                else:
                    self._style_btn(self._sch_btn_spi, p["fg_primary"], p["bg_card"], p["border_yellow"])
                    self._style_btn(self._sch_btn_i2c, p["adc_i2c_fg"], p["adc_i2c_bg"], p["fg_cyan"])

    def _redraw_circuit_dialog(self):
        if self._sch_dlg is not None and self._sch_dlg.winfo_exists() and self._sch_canvas is not None:
            adapter = TkCanvasDrawAdapter(self._sch_canvas)
            draw_circuit_schematic(adapter, self.sensor_idx, self.adc_interface, self.lang, 1140, 722)

    def _on_open_schematic(self):
        """Open (or focus) the full-resolution Electrical Circuit Schematic (E3) viewer window."""
        if self._sch_dlg is not None and self._sch_dlg.winfo_exists():
            self._sch_dlg.lift()
            self._refresh_adc_controls()
            self._redraw_circuit_dialog()
            return
        t = TEXTS[self.lang]
        p = self._p()
        dlg = tk.Toplevel(self.root)
        dlg.title(t["sch_win_title"])
        dlg.configure(bg=p["bg_main"])
        dlg.geometry(f"1170x785+{WIN_X + 60}+{WIN_Y + 20}")
        self._sch_dlg = dlg

        bar = tk.Frame(dlg, bg=p["bg_panel"], highlightbackground=p["border_yellow"], highlightthickness=1)
        bar.pack(side=tk.TOP, fill=tk.X, padx=8, pady=(8, 4))
        tk.Label(bar, text=t["adc_lbl"], bg=p["bg_panel"], fg=p["fg_dim"], font=("Segoe UI", 9, "bold")).pack(side=tk.LEFT, padx=(8, 4))
        self._sch_btn_spi = self._make_btn(bar, t["adc_spi"], lambda: self._set_adc_interface("SPI"), fg=p["adc_spi_fg"], bg=p["adc_spi_bg"], border=p["border_yellow"])
        self._sch_btn_i2c = self._make_btn(bar, t["adc_i2c"], lambda: self._set_adc_interface("I2C"), fg=p["fg_primary"], bg=p["bg_card"], border=p["fg_cyan"])
        self._sch_lbl_dig = tk.Label(bar, text=t["adc_digital_as7331"] if self.sensor_idx == 6 else t["adc_digital"], bg=p["adc_dig_bg"], fg=p["adc_dig_fg"], font=("Consolas", 9, "bold"), padx=6, pady=3)

        self._make_btn(bar, t["btn_close"], dlg.destroy, fg=p["fg_red_close"], bg=p["bg_red_btn"], border=p["fg_red"]).pack(side=tk.RIGHT, padx=6, pady=4)
        self._make_btn(bar, t["btn_pdf"], self._on_export_pdf, fg=p["fg_yellow"], bg=p["bg_accent"], border=p["border_yellow"]).pack(side=tk.RIGHT, padx=4, pady=4)

        self._sch_canvas = tk.Canvas(dlg, width=1140, height=722, bg=BG_BLACK, highlightthickness=1, highlightbackground=p["border_yellow"])
        self._sch_canvas.pack(fill=tk.BOTH, expand=True, padx=8, pady=(0, 8))
        self._refresh_adc_controls()
        self._redraw_circuit_dialog()

    def _on_3d_press(self, event):
        self._drag_last = (event.x, event.y)

    def _on_3d_drag(self, event):
        if self._drag_last is not None:
            dx = event.x - self._drag_last[0]
            dy = event.y - self._drag_last[1]
            self.cam_yaw = (self.cam_yaw + dx * 0.6) % 360.0
            self.cam_pitch = max(-89.0, min(89.0, self.cam_pitch + dy * 0.5))
            self._drag_last = (event.x, event.y)
            self._draw_3d_viewport(float(self.var_tx.get()), float(self.var_ty.get()))

    def _on_3d_wheel(self, event):
        step = 0.35 if event.delta > 0 else -0.35
        self.cam_zoom = max(2.2, min(11.0, self.cam_zoom + step))
        self._draw_3d_viewport(float(self.var_tx.get()), float(self.var_ty.get()))

    def _set_cam(self, yaw, pitch, zoom):
        self.cam_yaw = yaw
        self.cam_pitch = pitch
        self.cam_zoom = zoom
        self._draw_3d_viewport(float(self.var_tx.get()), float(self.var_ty.get()))

    def _toggle_lid(self):
        self.show_lid = not self.show_lid
        t = TEXTS[self.lang]
        self.btn_cam_lid.configure(text=t["cam_lid"] if self.show_lid else t["cam_lid_off"])
        self._draw_3d_viewport(float(self.var_tx.get()), float(self.var_ty.get()))

    def _set_sun_angles(self, tx, ty):
        self.var_tx.set(tx)
        self.var_ty.set(ty)
        self._update_simulation()

    def _toggle_sweep(self):
        self.sweeping = not self.sweeping
        t = TEXTS[self.lang]
        self.btn_sweep.configure(text=t["btn_sweep_stop"] if self.sweeping else t["btn_sweep"])
        if self.sweeping:
            self._run_sweep_step()

    def _run_sweep_step(self):
        if not self.sweeping:
            return
        self.sweep_phase += 0.08
        tx = round(38.0 * math.sin(self.sweep_phase), 1)
        ty = round(28.0 * math.sin(self.sweep_phase * 0.65), 1)
        self.var_tx.set(tx)
        self.var_ty.set(ty)
        self._update_simulation()
        self.root.after(45, self._run_sweep_step)

    def _copy_code(self):
        self.root.clipboard_clear()
        self.root.clipboard_append(CODE_LISTINGS[self.sensor_idx])
        self.lbl_status.configure(text=TEXTS[self.lang]["copied_msg"], fg=self._p()["fg_yellow"])

    def _on_toggle_lang(self):
        self.lang = "EN" if self.lang == "RU" else "RU"
        self._apply_language()

    def _on_toggle_theme(self):
        self.theme = "light" if self.theme == "dark" else "dark"
        self._apply_theme()

    def _on_about(self):
        """Open the modal About dialog displaying author metadata, version, and copyable emails."""
        t = TEXTS[self.lang]
        p = self._p()
        dlg = tk.Toplevel(self.root)
        dlg.title(t["about_title"])
        dlg.resizable(False, False)
        dlg.configure(bg=p["bg_main"])
        dlg.transient(self.root)
        dlg.grab_set()

        # Position dialog centered relative to the main 1360x790 simulator window
        dw, dh = 470, 290
        dlg.geometry(f"{dw}x{dh}+{WIN_X + 440}+{WIN_Y + 220}")

        frame = tk.Frame(dlg, bg=p["bg_panel"], highlightbackground=p["border_yellow"], highlightthickness=2)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        tk.Label(frame, text=t["about_prog"], bg=p["bg_panel"], fg=p["fg_yellow"], font=("Segoe UI", 11, "bold")).pack(pady=(12, 6))
        tk.Frame(frame, bg=p["fg_red"], height=2).pack(fill=tk.X, padx=16, pady=4)

        info_f = tk.Frame(frame, bg=p["bg_panel"])
        info_f.pack(fill=tk.X, padx=20, pady=6)

        rows = [
            (t["about_author_lbl"], APP_AUTHOR, p["fg_primary"]),
            (t["about_email_lbl"], f"{APP_EMAIL_1}  |  {APP_EMAIL_2}", p["fg_yellow"]),
            (t["about_ver_lbl"], APP_VERSION, p["fg_red"]),
        ]
        for r_i, (k_txt, v_txt, v_col) in enumerate(rows):
            tk.Label(info_f, text=k_txt, bg=p["bg_panel"], fg=p["fg_dim"], font=("Segoe UI", 9, "bold")).grid(row=r_i, column=0, sticky="w", pady=3)
            tk.Label(info_f, text=v_txt, bg=p["bg_panel"], fg=v_col, font=("Consolas", 9, "bold")).grid(row=r_i, column=1, sticky="w", padx=10, pady=3)

        # Use an integer font size (9) required by Tcl/Tk in Python 3.13+
        tk.Label(frame, text=t["about_desc"], bg=p["bg_panel"], fg=p["fg_primary"], font=("Segoe UI", 9), justify=tk.CENTER).pack(pady=(6, 10))

        btns = tk.Frame(frame, bg=p["bg_panel"])
        btns.pack(pady=(2, 10))

        def copy_mail():
            self.root.clipboard_clear()
            self.root.clipboard_append(f"{APP_EMAIL_1}, {APP_EMAIL_2}")

        self._make_btn(btns, t["btn_copy_mail"], copy_mail, fg=p["fg_yellow"], border=p["border_yellow"]).pack(side=tk.LEFT, padx=6)
        self._make_btn(btns, t["btn_close"], dlg.destroy, fg=p["fg_red_close"], bg=p["bg_red_btn"], border=p["fg_red"]).pack(side=tk.LEFT, padx=6)

    def _on_open_specs(self):
        """Open the modal Technical Specifications table dialog (active sensor + all-7 comparison)."""
        t = TEXTS[self.lang]
        p = self._p()
        row_keys, all_specs = get_sensor_tech_specs(self.lang)
        active_spec = all_specs[self.sensor_idx]

        dlg = tk.Toplevel(self.root)
        dlg.title(t["specs_win_title"])
        dlg.configure(bg=p["bg_main"])
        dlg.geometry(f"1180x680+{WIN_X + 90}+{WIN_Y + 55}")
        dlg.transient(self.root)

        hdr = tk.Frame(dlg, bg=p["bg_panel"], highlightbackground=p["border_yellow"], highlightthickness=1)
        hdr.pack(side=tk.TOP, fill=tk.X, padx=8, pady=(8, 4))
        tk.Label(hdr, text=t["specs_win_title"], bg=p["bg_panel"], fg=p["fg_yellow"], font=("Segoe UI", 10, "bold")).pack(
            side=tk.LEFT, padx=10, pady=6
        )

        body = tk.Frame(dlg, bg=p["bg_main"], highlightbackground=p["border_yellow"], highlightthickness=1)
        body.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=8, pady=(0, 8))

        mode = {"value": "active"}

        def render_table():
            for child in body.winfo_children():
                child.destroy()

            canvas = tk.Canvas(body, bg=p["tbl_bg"], highlightthickness=0)
            vbar = tk.Scrollbar(body, orient=tk.VERTICAL, command=canvas.yview)
            hbar = tk.Scrollbar(body, orient=tk.HORIZONTAL, command=canvas.xview)
            inner = tk.Frame(canvas, bg=p["tbl_bg"])
            inner.bind("<Configure>", lambda _e: canvas.configure(scrollregion=canvas.bbox("all")))
            canvas.create_window((0, 0), window=inner, anchor="nw")
            canvas.configure(yscrollcommand=vbar.set, xscrollcommand=hbar.set)

            vbar.pack(side=tk.RIGHT, fill=tk.Y)
            hbar.pack(side=tk.BOTTOM, fill=tk.X)
            canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

            if mode["value"] == "active":
                btn_act.configure(bg=p["adc_spi_bg"], fg=p["adc_spi_fg"])
                btn_all.configure(bg=p["bg_card"], fg=p["fg_primary"])
                top_lbl = tk.Frame(inner, bg=p["tbl_bg"])
                top_lbl.grid(row=0, column=0, columnspan=2, sticky="ew", padx=8, pady=(8, 6))
                tk.Label(top_lbl, text=active_spec["full_name"], bg=p["tbl_bg"], fg=p["fg_primary"], font=("Segoe UI", 10, "bold")).pack(side=tk.LEFT)
                tk.Label(top_lbl, text=active_spec["model_code"], bg=p["tbl_bg"], fg=p["fg_yellow"], font=("Consolas", 9, "bold")).pack(side=tk.RIGHT)

                tk.Label(inner, text=t["specs_col_param"], bg=p["tbl_hdr"], fg=p["fg_yellow"], font=("Segoe UI", 9, "bold"), anchor="w", padx=10, pady=6, width=32, relief=tk.SOLID, bd=1).grid(row=1, column=0, sticky="nsew")
                tk.Label(inner, text=t["specs_col_value"], bg=p["tbl_hdr"], fg=p["fg_yellow"], font=("Segoe UI", 9, "bold"), anchor="w", padx=10, pady=6, width=92, relief=tk.SOLID, bd=1).grid(row=1, column=1, sticky="nsew")

                for r_i, (rk_id, rk_lbl) in enumerate(row_keys):
                    bg_r = p["tbl_row0"] if r_i % 2 == 0 else p["tbl_row1"]
                    tk.Label(inner, text=rk_lbl, bg=bg_r, fg=p["fg_dim"], font=("Segoe UI", 9, "bold"), anchor="nw", justify=tk.LEFT, padx=10, pady=6, wraplength=240, relief=tk.SOLID, bd=1).grid(row=r_i + 2, column=0, sticky="nsew")
                    tk.Label(inner, text=active_spec["values"][rk_id], bg=bg_r, fg=p["fg_primary"], font=("Consolas", 9), anchor="nw", justify=tk.LEFT, padx=10, pady=6, wraplength=760, relief=tk.SOLID, bd=1).grid(row=r_i + 2, column=1, sticky="nsew")
            else:
                btn_act.configure(bg=p["bg_card"], fg=p["fg_primary"])
                btn_all.configure(bg=p["adc_spi_bg"], fg=p["adc_spi_fg"])
                tk.Label(inner, text=t["specs_col_param"], bg=p["tbl_hdr"], fg=p["fg_yellow"], font=("Segoe UI", 8, "bold"), anchor="w", padx=6, pady=6, width=22, relief=tk.SOLID, bd=1).grid(row=0, column=0, sticky="nsew")
                for c_i, sp in enumerate(all_specs):
                    is_cur = (sp["idx"] == self.sensor_idx)
                    tk.Label(
                        inner,
                        text=f"{sp['short_name']}\n{sp['model_code']}",
                        bg=p["tbl_cur_hdr"] if is_cur else p["tbl_hdr"],
                        fg=p["fg_yellow"] if is_cur else p["fg_primary"],
                        font=("Segoe UI", 8, "bold"),
                        anchor="nw",
                        justify=tk.LEFT,
                        padx=6,
                        pady=5,
                        wraplength=155,
                        relief=tk.SOLID,
                        bd=1,
                    ).grid(row=0, column=c_i + 1, sticky="nsew")

                for r_i, (rk_id, rk_lbl) in enumerate(row_keys):
                    bg_r = p["tbl_row0"] if r_i % 2 == 0 else p["tbl_row1"]
                    tk.Label(inner, text=rk_lbl, bg=p["tbl_key_bg"], fg=p["fg_yellow"], font=("Segoe UI", 8, "bold"), anchor="nw", justify=tk.LEFT, padx=6, pady=5, wraplength=155, relief=tk.SOLID, bd=1).grid(row=r_i + 1, column=0, sticky="nsew")
                    for c_i, sp in enumerate(all_specs):
                        is_cur = (sp["idx"] == self.sensor_idx)
                        cell_bg = (p["tbl_cur_row0"] if r_i % 2 == 0 else p["tbl_cur_row1"]) if is_cur else bg_r
                        tk.Label(
                            inner,
                            text=sp["values"][rk_id],
                            bg=cell_bg,
                            fg=p["fg_primary"] if is_cur else p["tbl_cell_fg"],
                            font=("Consolas", 8),
                            anchor="nw",
                            justify=tk.LEFT,
                            padx=6,
                            pady=5,
                            wraplength=155,
                            relief=tk.SOLID,
                            bd=1,
                        ).grid(row=r_i + 1, column=c_i + 1, sticky="nsew")

        def set_mode(new_mode):
            mode["value"] = new_mode
            render_table()

        self._make_btn(hdr, t["btn_close"], dlg.destroy, fg=p["fg_red_close"], bg=p["bg_red_btn"], border=p["fg_red"]).pack(side=tk.RIGHT, padx=(4, 8), pady=4)
        self._make_btn(hdr, t["btn_pdf"], self._on_export_pdf, fg=p["fg_yellow"], bg=p["bg_accent"], border=p["border_yellow"]).pack(side=tk.RIGHT, padx=4, pady=4)
        btn_all = self._make_btn(hdr, t["specs_tab_all"], lambda: set_mode("all"), fg=p["fg_primary"], bg=p["bg_card"], border=p["border_yellow"])
        btn_all.pack(side=tk.RIGHT, padx=3, pady=4)
        btn_act = self._make_btn(hdr, t["specs_tab_active"], lambda: set_mode("active"), fg=p["adc_spi_fg"], bg=p["adc_spi_bg"], border=p["border_yellow"])
        btn_act.pack(side=tk.RIGHT, padx=3, pady=4)

        render_table()

    def _on_export_pdf(self):
        t = TEXTS[self.lang]
        default_name = f"VRXFILE_SunSensor_Report_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        out_path = filedialog.asksaveasfilename(
            parent=self.root,
            title=t["pdf_title"],
            defaultextension=".pdf",
            initialfile=default_name,
            filetypes=[("PDF Documents", "*.pdf")],
        )
        if not out_path:
            return
        try:
            export_full_pdf_report(
                out_path,
                self.sensor_idx,
                float(self.var_tx.get()),
                float(self.var_ty.get()),
                float(self.var_flux.get()),
                float(self.var_temp.get()),
                self.lang,
                self.adc_interface,
            )
            self.lbl_status.configure(text=f"PDF: {out_path}", fg=self._p()["fg_yellow"])
            messagebox.showinfo(t["pdf_title"], t["pdf_ok"] + out_path, parent=self.root)
        except Exception as exc:
            messagebox.showerror(t["pdf_title"], t["pdf_err"] + str(exc), parent=self.root)

    def _on_exit(self):
        self.sweeping = False
        self.root.destroy()


def main():
    root = tk.Tk()
    SunSensorSimulatorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
