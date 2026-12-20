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
calculation code explorer, and vector PDF report exporter for 9 spacecraft sun
sensor architectures (LEO <= 800 km, 5-year active lifetime):
  1. 4x OPR2101 — 4-Slit Differential Knife-Edge (Cross Layout, FSS-4xOPR2101-3D-A)
  2. 4x OPR2101 — 6-Pixel Centroid Redundant (Cross Layout, FSS-4xOPR2101-3D-B)
  3. 4x VEML4031X00/40311X00 — 4-Sided 45-deg Pyramid (MSS_4xVEML4031_Pyramid)
  4. 1x Hamamatsu S5980 — 4-Quadrant PIN Photodiode (FSS_2Axis_QuadPIN)
  5. 1x FD-19KK (gr. A/B) — 4-Quadrant Hermetic TO-Can PIN (FSS_FD19KK_Showcase)
  6. 1x Toshiba TCD1254GFG — N-Slit 2-Axis Linear CCD (FSS-TCD1254GFG-3D)
  7. 4x ams OSRAM AS7331-AQF — Anti-Albedo UV 4-Sided Pyramid (MSS-4xAS7331-3D)
  8. 4x Vishay VEMD5510FX01 — 4-Slit Differential Knife-Edge (FSS-4xVEMD5510-3D)
  9. 1x onsemi NOIP1SN2000A-QTI (PYTHON 2000) — Digital 2D CMOS (DSS-NOIP1SN2000A-3D)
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

THEME_ORDER = ["dark", "light", "gta", "fallout", "metro", "umbrella"]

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
        "axes_legend": "X:RED  Y:YEL  Z:WHT",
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
        "axes_legend": "X:RED  Y:AMB  Z:BLK",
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
    "gta": {
        "bg_main": "#0D061A",
        "bg_panel": "#160A2B",
        "bg_card": "#241245",
        "bg_input": "#28144A",
        "bg_canvas": "#0B0518",
        "bg_accent": "#3A1142",
        "bg_red_btn": "#C2186A",
        "fg_primary": "#FFF0FA",
        "fg_dim": "#C6A4DF",
        "fg_yellow": "#FF4DB8",
        "fg_red": "#00F0FF",
        "fg_red_btn": "#FFF0FA",
        "fg_red_close": "#FFF0FA",
        "fg_cyan": "#00F0FF",
        "fg_violet": "#FFB84D",
        "border_yellow": "#FF4DB8",
        "border_red": "#00D4E6",
        "border_white": "#6B3EA8",
        "tab_hover": "#321A5E",
        "fov_ok_bg": "#0B2D3B",
        "fov_ok_fg": "#00F0FF",
        "fov_edge_bg": "#C2186A",
        "fov_edge_fg": "#FFF0FA",
        "fov_out_bg": "#450B2D",
        "fov_out_fg": "#FF6EC7",
        "telem_card": "#200F3D",
        "telem_border": "#492878",
        "telem_track": "#2B164D",
        "telem_track_bdr": "#63389E",
        "crosshair": "#321A5C",
        "sun_fill": "#FF9E3D",
        "sun_outline": "#FFF0FA",
        "axes_legend": "X:CYN  Y:PNK  Z:WHT",
        "adc_spi_bg": "#FF4DB8",
        "adc_spi_fg": "#0D061A",
        "adc_i2c_bg": "#00F0FF",
        "adc_i2c_fg": "#0D061A",
        "adc_dig_bg": "#3A1142",
        "adc_dig_fg": "#FF4DB8",
        "btn_active_bg": "#FF4DB8",
        "btn_active_fg": "#0D061A",
        "tbl_bg": "#120824",
        "tbl_hdr": "#231142",
        "tbl_row0": "#160A2B",
        "tbl_row1": "#1E0F38",
        "tbl_cur_hdr": "#47144D",
        "tbl_cur_row0": "#2F1140",
        "tbl_cur_row1": "#38154C",
        "tbl_key_bg": "#231142",
        "tbl_cell_fg": "#F0D7F7",
    },
    "fallout": {
        "bg_main": "#030D06",
        "bg_panel": "#071A0C",
        "bg_card": "#0A2411",
        "bg_input": "#0E3017",
        "bg_canvas": "#020A04",
        "bg_accent": "#10381A",
        "bg_red_btn": "#145224",
        "fg_primary": "#75FF96",
        "fg_dim": "#3EA859",
        "fg_yellow": "#33FF66",
        "fg_red": "#FFB000",
        "fg_red_btn": "#B8FFCB",
        "fg_red_close": "#D6FFE0",
        "fg_cyan": "#7CFF9B",
        "fg_violet": "#C8FF4D",
        "border_yellow": "#33FF66",
        "border_red": "#229942",
        "border_white": "#237D3A",
        "tab_hover": "#123D1D",
        "fov_ok_bg": "#0D3317",
        "fov_ok_fg": "#33FF66",
        "fov_edge_bg": "#664400",
        "fov_edge_fg": "#FFE08A",
        "fov_out_bg": "#3B2600",
        "fov_out_fg": "#FFB000",
        "telem_card": "#0B2612",
        "telem_border": "#175928",
        "telem_track": "#0D2E16",
        "telem_track_bdr": "#237D3A",
        "crosshair": "#0F3D1B",
        "sun_fill": "#33FF66",
        "sun_outline": "#C8FFD4",
        "axes_legend": "X:AMB  Y:GRN  Z:CRT",
        "adc_spi_bg": "#33FF66",
        "adc_spi_fg": "#030D06",
        "adc_i2c_bg": "#7CFF9B",
        "adc_i2c_fg": "#030D06",
        "adc_dig_bg": "#10381A",
        "adc_dig_fg": "#33FF66",
        "btn_active_bg": "#33FF66",
        "btn_active_fg": "#030D06",
        "tbl_bg": "#051409",
        "tbl_hdr": "#0D2E16",
        "tbl_row0": "#06170B",
        "tbl_row1": "#0A2211",
        "tbl_cur_hdr": "#154722",
        "tbl_cur_row0": "#0F3619",
        "tbl_cur_row1": "#134220",
        "tbl_key_bg": "#0D2E16",
        "tbl_cell_fg": "#5CE67D",
    },
    "metro": {
        "bg_main": "#0E0D0B",
        "bg_panel": "#181612",
        "bg_card": "#24201A",
        "bg_input": "#2B271F",
        "bg_canvas": "#0B0A08",
        "bg_accent": "#362210",
        "bg_red_btn": "#7C2D12",
        "fg_primary": "#EFE5D1",
        "fg_dim": "#A89C86",
        "fg_yellow": "#FF9124",
        "fg_red": "#E0532F",
        "fg_red_btn": "#FFDFB8",
        "fg_red_close": "#FFF7ED",
        "fg_cyan": "#8CB85C",
        "fg_violet": "#D9A760",
        "border_yellow": "#D97718",
        "border_red": "#B54224",
        "border_white": "#574D3D",
        "tab_hover": "#332D24",
        "fov_ok_bg": "#243018",
        "fov_ok_fg": "#A3D171",
        "fov_edge_bg": "#7C2D12",
        "fov_edge_fg": "#FFEDD5",
        "fov_out_bg": "#3B170E",
        "fov_out_fg": "#FF7A57",
        "telem_card": "#221F19",
        "telem_border": "#3D362B",
        "telem_track": "#2B261E",
        "telem_track_bdr": "#574D3D",
        "crosshair": "#2D271E",
        "sun_fill": "#FF9124",
        "sun_outline": "#F2E7D3",
        "axes_legend": "X:RST  Y:NIX  Z:MAP",
        "adc_spi_bg": "#FF9124",
        "adc_spi_fg": "#0E0D0B",
        "adc_i2c_bg": "#8CB85C",
        "adc_i2c_fg": "#0E0D0B",
        "adc_dig_bg": "#362210",
        "adc_dig_fg": "#FF9124",
        "btn_active_bg": "#FF9124",
        "btn_active_fg": "#0E0D0B",
        "tbl_bg": "#13110E",
        "tbl_hdr": "#24201A",
        "tbl_row0": "#171511",
        "tbl_row1": "#1F1C17",
        "tbl_cur_hdr": "#3D2611",
        "tbl_cur_row0": "#2B1D0F",
        "tbl_cur_row1": "#332212",
        "tbl_key_bg": "#24201A",
        "tbl_cell_fg": "#DBD0BA",
    },
    "umbrella": {
        "bg_main": "#090B0E",
        "bg_panel": "#12151B",
        "bg_card": "#181D26",
        "bg_input": "#202733",
        "bg_canvas": "#07090C",
        "bg_accent": "#2E0D14",
        "bg_red_btn": "#B81424",
        "fg_primary": "#F1F5F9",
        "fg_dim": "#94A3B8",
        "fg_yellow": "#FF2A3C",
        "fg_red": "#FF4757",
        "fg_red_btn": "#FFFFFF",
        "fg_red_close": "#FFFFFF",
        "fg_cyan": "#38BDF8",
        "fg_violet": "#F8FAFC",
        "border_yellow": "#E6192E",
        "border_red": "#CBD5E1",
        "border_white": "#475569",
        "tab_hover": "#232B38",
        "fov_ok_bg": "#112636",
        "fov_ok_fg": "#7DD3FC",
        "fov_edge_bg": "#B81424",
        "fov_edge_fg": "#FFFFFF",
        "fov_out_bg": "#360B12",
        "fov_out_fg": "#FF5C6C",
        "telem_card": "#1A2029",
        "telem_border": "#2C3545",
        "telem_track": "#232B38",
        "telem_track_bdr": "#475569",
        "crosshair": "#1E2633",
        "sun_fill": "#F8FAFC",
        "sun_outline": "#E6192E",
        "axes_legend": "X:RED  Y:BIO  Z:LAB",
        "adc_spi_bg": "#E6192E",
        "adc_spi_fg": "#FFFFFF",
        "adc_i2c_bg": "#38BDF8",
        "adc_i2c_fg": "#090B0E",
        "adc_dig_bg": "#2E0D14",
        "adc_dig_fg": "#FF3B4E",
        "btn_active_bg": "#E6192E",
        "btn_active_fg": "#FFFFFF",
        "tbl_bg": "#0D1015",
        "tbl_hdr": "#181E28",
        "tbl_row0": "#11151B",
        "tbl_row1": "#161B24",
        "tbl_cur_hdr": "#3B0F18",
        "tbl_cur_row0": "#240D13",
        "tbl_cur_row1": "#2C1017",
        "tbl_key_bg": "#181E28",
        "tbl_cell_fg": "#CBD5E1",
    },
}

WIRING_THEMES = {
    "dark": {
        "outer": "#080808", "block": "#111111", "box": "#161616", "box_red": "#2B0000",
        "box_neu": "#1A1A1A", "box_amb": "#2A2200", "pin_bg": "#000000", "av_bg": "#181818",
        "av_red": "#2A0000", "txt": "#FFFFFF", "dim": "#B8B8B8", "gold": "#FFD700",
        "red": "#FF2E2E", "red_ln": "#CC1111", "wire_w": "#FFFFFF", "violet": "#D699FF",
    },
    "light": {
        "outer": "#F8FAFC", "block": "#FFFFFF", "box": "#F8FAFC", "box_red": "#FEF2F2",
        "box_neu": "#F1F5F9", "box_amb": "#FFFBEB", "pin_bg": "#FFFBEB", "av_bg": "#F8FAFC",
        "av_red": "#FEF2F2", "txt": "#0F172A", "dim": "#475569", "gold": "#9A5B00",
        "red": "#B91C1C", "red_ln": "#DC2626", "wire_w": "#334155", "violet": "#7E22CE",
    },
    "gta": {
        "outer": "#120824", "block": "#1B0D34", "box": "#241245", "box_red": "#3D0F3B",
        "box_neu": "#1F143B", "box_amb": "#361A3E", "pin_bg": "#0E061C", "av_bg": "#20103E",
        "av_red": "#3A1138", "txt": "#FFF0FA", "dim": "#C6A4DF", "gold": "#FF4DB8",
        "red": "#00F0FF", "red_ln": "#00D4E6", "wire_w": "#FCE7F6", "violet": "#FFB84D",
    },
    "fallout": {
        "outer": "#041208", "block": "#071D0E", "box": "#0B2914", "box_red": "#1C2908",
        "box_neu": "#092211", "box_amb": "#143316", "pin_bg": "#020B05", "av_bg": "#0A2512",
        "av_red": "#1C2908", "txt": "#75FF96", "dim": "#3EA859", "gold": "#33FF66",
        "red": "#FFB000", "red_ln": "#22AA44", "wire_w": "#86FFA4", "violet": "#C8FF4D",
    },
    "metro": {
        "outer": "#13110E", "block": "#1C1914", "box": "#25211B", "box_red": "#331A14",
        "box_neu": "#211E19", "box_amb": "#332414", "pin_bg": "#0E0C0A", "av_bg": "#231F19",
        "av_red": "#331A14", "txt": "#EFE5D1", "dim": "#A89C86", "gold": "#FF9124",
        "red": "#E0532F", "red_ln": "#B54224", "wire_w": "#DFD2BC", "violet": "#D9A760",
    },
    "umbrella": {
        "outer": "#0D1015", "block": "#141820", "box": "#1B212C", "box_red": "#2E0F16",
        "box_neu": "#171C26", "box_amb": "#26141A", "pin_bg": "#090B0F", "av_bg": "#191F29",
        "av_red": "#2E0F16", "txt": "#F8FAFC", "dim": "#94A3B8", "gold": "#E6192E",
        "red": "#FF4757", "red_ln": "#C81426", "wire_w": "#E2E8F0", "violet": "#F8FAFC",
    },
}


def _adapt_theme_stroke(color, theme="dark"):
    """Adapt 3D viewport stroke/line colors for the active UI theme."""
    if not color or theme == "dark":
        return color
    up = color.upper()
    if theme == "light":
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
    if theme == "gta":
        if up == "#FFD700":
            return "#FF4DB8"
        if up in ("#FFF2A6", "#FFEE88"):
            return "#FFB84D"
        if up == "#FF2E2E":
            return "#00F0FF"
        if up in ("#FFFFFF", "#FFF"):
            return "#FDE7F7"
        return color
    if theme == "fallout":
        if up in ("#FFFFFF", "#FFF"):
            return "#6BFF8E"
        if up in ("#FFD700", "#FFF2A6", "#FFEE88"):
            return "#33FF66"
        if up == "#FF2E2E":
            return "#FFB000"
        if up == "#66D9EF":
            return "#7CFF9B"
        if up in ("#D699FF", "#C880FF"):
            return "#B4FF4D"
        return "#26B84D"
    if theme == "metro":
        if up == "#FFD700":
            return "#FF9124"
        if up in ("#FFF2A6", "#FFEE88"):
            return "#FFC168"
        if up == "#FF2E2E":
            return "#E0532F"
        if up in ("#FFFFFF", "#FFF"):
            return "#E8DEC8"
        if up == "#66D9EF":
            return "#8CB85C"
        return color
    if theme == "umbrella":
        if up == "#FFD700":
            return "#E6192E"
        if up in ("#FFF2A6", "#FFEE88"):
            return "#FF5A6B"
        if up == "#FF2E2E":
            return "#FF2A3C"
        if up in ("#FFFFFF", "#FFF"):
            return "#F8FAFC"
        if up == "#66D9EF":
            return "#38BDF8"
        return color
    return color


def _adapt_theme_fill(fill, theme="dark"):
    """Adapt 3D polygon fills when a monochromatic phosphor theme (Fallout) is active."""
    if not fill or theme != "fallout":
        return fill
    up = fill.upper()
    if up in ("#000000", "#0A0A0A", "#0B0B0B", "#111111"):
        return "#041208"
    if up in ("#141414", "#181818", "#1A1A1A", "#202020"):
        return "#082110"
    if up in ("#282828", "#303030", "#383838"):
        return "#0D3017"
    if up in ("#FFD700", "#FFEE88", "#FFF2A6"):
        return "#33FF66"
    if up in ("#FF2E2E", "#CC1111", "#8B0000"):
        return "#C48A00"
    if up in ("#1B4D2E", "#1E5631", "#0E3B1E"):
        return "#114220"
    return fill


def _remap_schematic_color(color, theme="dark"):
    """Remap E3 circuit schematic hex colors to match the selected UI theme palette."""
    if not color or theme == "dark":
        return color
    p = THEMES.get(theme, THEMES["dark"])
    w = WIRING_THEMES.get(theme, WIRING_THEMES["dark"])
    violet_tints = {
        "light": "#F3E8FF",
        "gta": "#28144A",
        "fallout": "#10331A",
        "metro": "#2B2318",
        "umbrella": "#1A2029",
    }
    up = color.upper()
    if up in ("#000000", "#050505"):
        return p["bg_main"]
    if up in ("#080808", "#0B0B0B", "#0C0F14", "#0D0D0D"):
        return w["outer"]
    if up in ("#0E0E0E", "#10141A", "#111111", "#121212"):
        return w["block"]
    if up in ("#141414", "#161616"):
        return w["box"]
    if up in ("#181400", "#1A1400", "#1C1600", "#1E1800", "#241B00"):
        return w["box_amb"]
    if up in ("#1A0808", "#200808", "#2B0000"):
        return w["box_red"]
    if up in ("#141020", "#1E142B"):
        return violet_tints.get(theme, w["box"])
    if up == "#FFD700":
        return p["fg_yellow"]
    if up == "#FF2E2E":
        return p["fg_red"]
    if up == "#CC1111":
        return p["border_red"]
    if up == "#66D9EF":
        return p["fg_cyan"]
    if up == "#D699FF":
        return p["fg_violet"]
    if up in ("#FFFFFF", "#E8E8E8", "#E5E5E5"):
        return p["fg_primary"]
    if up in ("#D4D4D4", "#B8B8B8"):
        return p["fg_dim"]
    if up == "#666666":
        return p["border_white"]
    return color


def _adapt_light_stroke(color):
    """Backward-compatible wrapper mapping dark strokes to light canvas strokes."""
    return _adapt_theme_stroke(color, "light")


# =============================================================================
# MULTILINGUAL DICTIONARY (RU / EN / DE / FR / IT / ES / HE / PL / ZH / AR / FA)
# =============================================================================
LANG_ORDER = ["RU", "EN", "DE", "FR", "IT", "ES", "HE", "PL", "ZH", "AR", "FA"]
LANG_NATIVE_LABELS = {
    "RU": "RU · Русский",
    "EN": "EN · English",
    "DE": "DE · Deutsch",
    "FR": "FR · Français",
    "IT": "IT · Italiano",
    "ES": "ES · Español",
    "HE": "HE · עברית",
    "PL": "PL · Polski",
    "ZH": "ZH · 简体中文",
    "AR": "AR · العربية",
    "FA": "FA · فارسی",
}

TEXTS = {
    "RU": {
        "win_title": f"Симулятор солнечных датчиков КА — {APP_AUTHOR} (v{APP_VERSION})",
        "header_title": "СИМУЛЯТОР СОЛНЕЧНЫХ ДАТЧИКОВ КА (НОО ≤ 800 км, САС 5 ЛЕТ)",
        "sensor_lbl": "Модель датчика:",
        "btn_about": "Об авторе",
        "btn_lang": "Язык: RU",
        "lang_lbl": "Язык:",
        "theme_lbl": "Тема:",
        "themes": {
            "dark": "Тёмная",
            "light": "Светлая",
            "gta": "GTA (Майами)",
            "fallout": "Fallout (Пип-Бой)",
            "metro": "Метро 2033",
            "umbrella": "Umbrella Corporation",
        },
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
        "specs_tab_all": "Сравнение всех 9",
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
            "7. 4× AS7331-AQF — Антиальбедная УФ-пирамида (45°, ГСД)",
            "8. 4× VEMD5510FX01 — 4-щелевой дифференциальный V(λ) (ТСД)",
            "9. 1× NOIP1SN2000A-QTI — Цифровой 2D КМОП 5×5 (ТСД)",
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
        "about_desc": "Интерактивный инженерный симулятор 3D-геометрии, оптического тракта,\nэлектрических схем подключения и алгоритмов расчёта углов Солнца\nдля 7 архитектур солнечных датчиков на НОО (до 800 км, САС 5 лет).",
        "btn_copy_mail": "Копировать E-mail",
        "btn_close": "Закрыть",
        "pdf_title": "Сохранить отчёт в PDF",
        "pdf_ok": "PDF-отчёт со схемами, расчётами и 3D-моделями успешно сохранён:\n",
        "pdf_err": "Ошибка при экспорте PDF:\n",
        "status_ready": f"Готово | Автор: {APP_AUTHOR} | {APP_EMAIL_1} | Версия {APP_VERSION}",
        "adc_digital_noip": "LVDS 720Mbps + SPI (NOIP1SN2000A + ADS122C04)",
    },
    "EN": {
        "win_title": f"Spacecraft Sun Sensor Simulator — {APP_AUTHOR} (v{APP_VERSION})",
        "header_title": "SPACECRAFT SUN SENSOR SIMULATOR (LEO ≤ 800 km, 5-YEAR LIFETIME)",
        "sensor_lbl": "Sensor Architecture:",
        "btn_about": "About",
        "btn_lang": "Language: EN",
        "lang_lbl": "Language:",
        "theme_lbl": "Theme:",
        "themes": {
            "dark": "Dark",
            "light": "Light",
            "gta": "GTA (Miami)",
            "fallout": "Fallout (Pip-Boy)",
            "metro": "Metro 2033",
            "umbrella": "Umbrella Corporation",
        },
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
        "specs_tab_all": "Compare All 9",
        "specs_col_param": "Technical Parameter",
        "specs_col_value": "Specification / Value",
        "btn_exit": "Exit",
        "sensors": [
            "1. 4× OPR2101 — 4-Slit Differential Knife-Edge (Cross)",
            "2. 4× OPR2101 — 6-Pixel Centroid Redundant (Cross)",
            "3. 4× VEML4031 — 4-Sided Pyramid (45° Tilt, MSS)",
            "4. 1× Hamamatsu S5980 — 4-Quadrant PIN Photodiode (FSS)",
            "5. 1× FD-19KK — 4-Quadrant Hermetic TO-Can PIN (FSS)",
            "6. 1× TCD1254GFG — N-Slit Linear CCD (2500 px, FSS)",
            "7. 4× AS7331-AQF — Anti-Albedo UV Pyramid (45°, MSS)",
            "8. 4× VEMD5510FX01 — 4-Slit Differential V(λ) (FSS)",
            "9. 1× NOIP1SN2000A-QTI — Digital 2D CMOS 5×5 (DSS)",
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
        "about_desc": "Interactive engineering simulator of 3D mechanical geometry, optical\napertures, electrical wiring schematics, and Sun angle algorithms for\n7 spacecraft sun sensor architectures (LEO <= 800 km, 5-year mission).",
        "btn_copy_mail": "Copy E-mail",
        "btn_close": "Close",
        "pdf_title": "Export Engineering Report to PDF",
        "pdf_ok": "PDF report with schematics, calculations and 3D models saved:\n",
        "pdf_err": "PDF export error:\n",
        "status_ready": f"Ready | Author: {APP_AUTHOR} | {APP_EMAIL_1} | Version {APP_VERSION}",
        "adc_digital_noip": "LVDS 720Mbps + SPI (NOIP1SN2000A + ADS122C04)",
    },
    "DE": {
        "win_title": f"Raumfahrzeug-Sonnensensor-Simulator — {APP_AUTHOR} (v{APP_VERSION})",
        "header_title": "SONNENSENSOR-SIMULATOR FÜR RAUMFAHRZEUGE (LEO ≤ 800 km, 5 JAHRE)",
        "sensor_lbl": "Sensormodell:",
        "btn_about": "Über",
        "btn_lang": "Sprache: DE",
        "lang_lbl": "Sprache:",
        "theme_lbl": "Design:",
        "themes": {
            "dark": "Dunkel",
            "light": "Hell",
            "gta": "GTA (Miami)",
            "fallout": "Fallout (Pip-Boy)",
            "metro": "Metro 2033",
            "umbrella": "Umbrella Corporation",
        },
        "btn_theme_dark": "Design: Dunkel",
        "btn_theme_light": "Design: Hell",
        "btn_pdf": "PDF-Export",
        "btn_schematic": "Schaltplan (E3)",
        "btn_specs": "Spezifikationen",
        "adc_lbl": "ADC:",
        "adc_spi": "SPI (ADS124S08)",
        "adc_i2c": "I²C (2× ADS122C04)",
        "adc_digital": "I²C (VEML4031 + ADS122C04)",
        "adc_digital_as7331": "I²C (AS7331-AQF 0x74..0x77 + ADS122C04)",
        "sch_win_title": "Generator für elektrische Schaltpläne (E3)",
        "specs_win_title": "Technische Daten der Sonnensensoren (LEO ≤ 800 km)",
        "specs_tab_active": "Aktiver Sensor",
        "specs_tab_all": "Alle 9 vergleichen",
        "specs_col_param": "Technischer Parameter",
        "specs_col_value": "Wert / Spezifikation",
        "btn_exit": "Beenden",
        "sensors": [
            "1. 4× OPR2101 — 4-Spalt-Differenzial (Kreuz)",
            "2. 4× OPR2101 — 6-Pixel-Schwerpunkt redundant (Kreuz)",
            "3. 4× VEML4031 — 4-seitige Pyramide (45°, MSS)",
            "4. 1× Hamamatsu S5980 — 4-Quadranten-PIN-Fotodiode (FSS)",
            "5. 1× FD-19KK — Hermetische 4-Quadranten-TO-PIN (FSS)",
            "6. 1× TCD1254GFG — N-Spalt-Linear-CCD (2500 Px, FSS)",
            "7. 4× AS7331-AQF — Anti-Albedo-UV-Pyramide (45°, MSS)",
            "8. 4× VEMD5510FX01 — 4-Spalt-Differenzial V(λ) (FSS)",
            "9. 1× NOIP1SN2000A-QTI — Digitaler 2D-CMOS 5×5 (DSS)",
        ],
        "grp_3d": " 3D-SENSORMODELL & SONNENVEKTOR ",
        "cam_iso": "ISO",
        "cam_top": "OBEN",
        "cam_side": "SEITE",
        "cam_lid": "BLENDE: EIN",
        "cam_lid_off": "BLENDE: AUS",
        "cam_reset": "ANSICHT RESET",
        "hud_hint": "LMT ziehen: 3D drehen | Mausrad: Zoom",
        "grp_sun": " SONNENPOSITION & ORBITALUMGEBUNG ",
        "lbl_tx": "Sonnenwinkel θX (°):",
        "lbl_ty": "Sonnenwinkel θY (°):",
        "lbl_flux": "Solarfluss E (W/m²):",
        "lbl_temp": "Basistemperatur T (°C):",
        "btn_sweep": "ORBIT-SWEEP",
        "btn_sweep_stop": "SWEEP STOPP",
        "grp_calc": " BERECHNETE WINKEL & GENAUIGKEIT ",
        "lbl_calc_x": "Berechnetes θX:",
        "lbl_calc_y": "Berechnetes θY:",
        "lbl_err": "Winkelfehler (ΔX, ΔY):",
        "lbl_norm": "Norm. Signal (SX, SY):",
        "lbl_fov_status": "Sichtfeldbereich (FOV):",
        "fov_ok": "IM LINEAREN FOV",
        "fov_edge": "RAND / NICHTLINEAR",
        "fov_out": "AUSSERHALB FOV",
        "grp_telem": " LIVE-SENSORWERTE (TELEMETRIE) ",
        "tab_wire": "Anschluss- & Schnittstellenschema",
        "tab_code": "Winkelberechnungscode",
        "btn_copy_code": "Code kopieren",
        "copied_msg": "Winkelberechnungscode in die Zwischenablage kopiert.",
        "about_title": "Über den Autor",
        "about_prog": "3D- & Telemetrie-Simulator für Sonnensensoren",
        "about_author_lbl": "Autor:",
        "about_email_lbl": "E-Mail:",
        "about_ver_lbl": "Softwareversion:",
        "about_desc": "Interaktiver Ingenieur-Simulator für 3D-Geometrie, optische Blenden,\nelektrische Schaltpläne und Sonnenwinkel-Algorithmen für 7\nSonnensensor-Architekturen im LEO (≤ 800 km, 5 Jahre Mission).",
        "btn_copy_mail": "E-Mail kopieren",
        "btn_close": "Schließen",
        "pdf_title": "Ingenieurbericht als PDF speichern",
        "pdf_ok": "PDF-Bericht mit Schaltplänen, Berechnungen und 3D-Modellen gespeichert:\n",
        "pdf_err": "PDF-Exportfehler:\n",
        "status_ready": f"Bereit | Autor: {APP_AUTHOR} | {APP_EMAIL_1} | Version {APP_VERSION}",
        "adc_digital_noip": "LVDS 720Mbps + SPI (NOIP1SN2000A + ADS122C04)",
    },
    "FR": {
        "win_title": f"Simulateur de capteurs solaires spatiaux — {APP_AUTHOR} (v{APP_VERSION})",
        "header_title": "SIMULATEUR DE CAPTEURS SOLAIRES SPATIAUX (LEO ≤ 800 km, 5 ANS)",
        "sensor_lbl": "Modèle de capteur :",
        "btn_about": "À propos",
        "btn_lang": "Langue : FR",
        "lang_lbl": "Langue :",
        "theme_lbl": "Thème :",
        "themes": {
            "dark": "Sombre",
            "light": "Clair",
            "gta": "GTA (Miami)",
            "fallout": "Fallout (Pip-Boy)",
            "metro": "Metro 2033",
            "umbrella": "Umbrella Corporation",
        },
        "btn_theme_dark": "Thème : Sombre",
        "btn_theme_light": "Thème : Clair",
        "btn_pdf": "Export PDF",
        "btn_schematic": "Schéma électrique (E3)",
        "btn_specs": "Spécifications",
        "adc_lbl": "CAN :",
        "adc_spi": "SPI (ADS124S08)",
        "adc_i2c": "I²C (2× ADS122C04)",
        "adc_digital": "I²C (VEML4031 + ADS122C04)",
        "adc_digital_as7331": "I²C (AS7331-AQF 0x74..0x77 + ADS122C04)",
        "sch_win_title": "Générateur de schéma électrique (E3)",
        "specs_win_title": "Caractéristiques techniques des capteurs solaires (LEO ≤ 800 km)",
        "specs_tab_active": "Capteur actif",
        "specs_tab_all": "Comparer les 9",
        "specs_col_param": "Paramètre technique",
        "specs_col_value": "Valeur / caractéristique",
        "btn_exit": "Quitter",
        "sensors": [
            "1. 4× OPR2101 — 4 fentes différentielles (Croix)",
            "2. 4× OPR2101 — Centroïde 6 pixels redondant (Croix)",
            "3. 4× VEML4031 — Pyramide 4 faces (45°, MSS)",
            "4. 1× Hamamatsu S5980 — Photodiode PIN 4 quadrants (FSS)",
            "5. 1× FD-19KK — PIN 4 quadrants boîtier TO hermétique (FSS)",
            "6. 1× TCD1254GFG — CCD linéaire fente en N (2500 px, FSS)",
            "7. 4× AS7331-AQF — Pyramide UV anti-albédo (45°, MSS)",
            "8. 4× VEMD5510FX01 — 4 fentes différentielles V(λ) (FSS)",
            "9. 1× NOIP1SN2000A-QTI — CMOS 2D numérique 5×5 (DSS)",
        ],
        "grp_3d": " MODÈLE 3D DU CAPTEUR & VECTEUR SOLAIRE ",
        "cam_iso": "ISO",
        "cam_top": "DESSUS",
        "cam_side": "CÔTÉ",
        "cam_lid": "CAPOT : OUI",
        "cam_lid_off": "CAPOT : CACHÉ",
        "cam_reset": "RÉINIT. VUE",
        "hud_hint": "Clic gauche : orbite 3D | Molette : zoom",
        "grp_sun": " POSITION DU SOLEIL & ENVIRONNEMENT ORBITAL ",
        "lbl_tx": "Angle solaire θX (°) :",
        "lbl_ty": "Angle solaire θY (°) :",
        "lbl_flux": "Flux solaire E (W/m²) :",
        "lbl_temp": "Température T (°C) :",
        "btn_sweep": "BALAYAGE ORB.",
        "btn_sweep_stop": "STOP BALAYAGE",
        "grp_calc": " ANGLES CALCULÉS & PRÉCISION ",
        "lbl_calc_x": "θX calculé :",
        "lbl_calc_y": "θY calculé :",
        "lbl_err": "Erreur angulaire (ΔX, ΔY) :",
        "lbl_norm": "Réponse norm. (SX, SY) :",
        "lbl_fov_status": "Zone de champ (FOV) :",
        "fov_ok": "ZONE LINÉAIRE FOV",
        "fov_edge": "BORD / NON LINÉAIRE",
        "fov_out": "HORS CHAMP (FOV)",
        "grp_telem": " MESURES CAPTEUR EN DIRECT (TÉLÉMÉTRIE) ",
        "tab_wire": "Schéma de câblage et interface",
        "tab_code": "Code de calcul d'angles",
        "btn_copy_code": "Copier le code",
        "copied_msg": "Code de calcul d'angles copié dans le presse-papiers.",
        "about_title": "À propos de l'auteur",
        "about_prog": "Simulateur 3D et télémétrie de capteurs solaires spatiaux",
        "about_author_lbl": "Auteur :",
        "about_email_lbl": "E-mail :",
        "about_ver_lbl": "Version du logiciel :",
        "about_desc": "Simulateur d'ingénierie interactif de géométrie 3D, d'ouvertures optiques,\nde schémas électriques et d'algorithmes d'angle solaire pour 7\narchitectures de capteurs solaires en orbite LEO (≤ 800 km, 5 ans).",
        "btn_copy_mail": "Copier l'e-mail",
        "btn_close": "Fermer",
        "pdf_title": "Exporter le rapport technique en PDF",
        "pdf_ok": "Rapport PDF avec schémas, calculs et modèles 3D enregistré :\n",
        "pdf_err": "Erreur d'export PDF :\n",
        "status_ready": f"Prêt | Auteur : {APP_AUTHOR} | {APP_EMAIL_1} | Version {APP_VERSION}",
        "adc_digital_noip": "LVDS 720Mbps + SPI (NOIP1SN2000A + ADS122C04)",
    },
    "IT": {
        "win_title": f"Simulatore di sensori solari spaziali — {APP_AUTHOR} (v{APP_VERSION})",
        "header_title": "SIMULATORE DI SENSORI SOLARI SPAZIALI (LEO ≤ 800 km, 5 ANNI)",
        "sensor_lbl": "Modello sensore:",
        "btn_about": "Info",
        "btn_lang": "Lingua: IT",
        "lang_lbl": "Lingua:",
        "theme_lbl": "Tema:",
        "themes": {
            "dark": "Scuro",
            "light": "Chiaro",
            "gta": "GTA (Miami)",
            "fallout": "Fallout (Pip-Boy)",
            "metro": "Metro 2033",
            "umbrella": "Umbrella Corporation",
        },
        "btn_theme_dark": "Tema: Scuro",
        "btn_theme_light": "Tema: Chiaro",
        "btn_pdf": "Esporta PDF",
        "btn_schematic": "Schema elettrico (E3)",
        "btn_specs": "Specifiche",
        "adc_lbl": "ADC:",
        "adc_spi": "SPI (ADS124S08)",
        "adc_i2c": "I²C (2× ADS122C04)",
        "adc_digital": "I²C (VEML4031 + ADS122C04)",
        "adc_digital_as7331": "I²C (AS7331-AQF 0x74..0x77 + ADS122C04)",
        "sch_win_title": "Generatore di schema elettrico (E3)",
        "specs_win_title": "Specifiche tecniche dei sensori solari (LEO ≤ 800 km)",
        "specs_tab_active": "Sensore attivo",
        "specs_tab_all": "Confronta tutti i 9",
        "specs_col_param": "Parametro tecnico",
        "specs_col_value": "Valore / specifica",
        "btn_exit": "Esci",
        "sensors": [
            "1. 4× OPR2101 — 4 fenditure differenziali (Croce)",
            "2. 4× OPR2101 — Centroide 6 pixel ridondante (Croce)",
            "3. 4× VEML4031 — Piramide 4 facce (45°, MSS)",
            "4. 1× Hamamatsu S5980 — Fotodiodo PIN 4 quadranti (FSS)",
            "5. 1× FD-19KK — PIN 4 quadranti TO ermetico (FSS)",
            "6. 1× TCD1254GFG — CCD lineare fenditura a N (2500 px, FSS)",
            "7. 4× AS7331-AQF — Piramide UV anti-albedo (45°, MSS)",
            "8. 4× VEMD5510FX01 — 4 fenditure differenziali V(λ) (FSS)",
            "9. 1× NOIP1SN2000A-QTI — CMOS 2D digitale 5×5 (DSS)",
        ],
        "grp_3d": " MODELLO 3D SENSORE & VETTORE SOLARE ",
        "cam_iso": "ISO",
        "cam_top": "ALTO",
        "cam_side": "LATO",
        "cam_lid": "COPERCHIO: ON",
        "cam_lid_off": "COPERCHIO: OFF",
        "cam_reset": "RESET VISTA",
        "hud_hint": "Trascina SX: orbita 3D | Rotella: zoom",
        "grp_sun": " POSIZIONE SOLARE & AMBIENTE ORBITALE ",
        "lbl_tx": "Angolo solare θX (°):",
        "lbl_ty": "Angolo solare θY (°):",
        "lbl_flux": "Flusso solare E (W/m²):",
        "lbl_temp": "Temperatura T (°C):",
        "btn_sweep": "SCANSIONE ORB.",
        "btn_sweep_stop": "STOP SCANSIONE",
        "grp_calc": " ANGOLI CALCOLATI & PRECISIONE ",
        "lbl_calc_x": "θX calcolato:",
        "lbl_calc_y": "θY calcolato:",
        "lbl_err": "Errore angolare (ΔX, ΔY):",
        "lbl_norm": "Risposta norm. (SX, SY):",
        "lbl_fov_status": "Zona campo visivo (FOV):",
        "fov_ok": "IN ZONA LINEARE",
        "fov_edge": "BORDO / NON LINEARE",
        "fov_out": "FUORI CAMPO (FOV)",
        "grp_telem": " LETTURE SENSORE LIVE (TELEMETRIA) ",
        "tab_wire": "Schema cablaggio e interfaccia",
        "tab_code": "Codice calcolo angoli",
        "btn_copy_code": "Copia codice",
        "copied_msg": "Codice di calcolo angoli copiato negli appunti.",
        "about_title": "Informazioni sull'autore",
        "about_prog": "Simulatore 3D e telemetria di sensori solari spaziali",
        "about_author_lbl": "Autore:",
        "about_email_lbl": "E-mail:",
        "about_ver_lbl": "Versione software:",
        "about_desc": "Simulatore ingegneristico interattivo di geometria 3D, aperture ottiche,\nschemi elettrici e algoritmi per l'angolo solare dedicati a 7\narchitetture di sensori solari in orbita LEO (≤ 800 km, 5 anni).",
        "btn_copy_mail": "Copia e-mail",
        "btn_close": "Chiudi",
        "pdf_title": "Esporta rapporto tecnico in PDF",
        "pdf_ok": "Rapporto PDF con schemi, calcoli e modelli 3D salvato:\n",
        "pdf_err": "Errore di esportazione PDF:\n",
        "status_ready": f"Pronto | Autore: {APP_AUTHOR} | {APP_EMAIL_1} | Versione {APP_VERSION}",
        "adc_digital_noip": "LVDS 720Mbps + SPI (NOIP1SN2000A + ADS122C04)",
    },
    "ES": {
        "win_title": f"Simulador de sensores solares espaciales — {APP_AUTHOR} (v{APP_VERSION})",
        "header_title": "SIMULADOR DE SENSORES SOLARES ESPACIALES (LEO ≤ 800 km, 5 AÑOS)",
        "sensor_lbl": "Modelo de sensor:",
        "btn_about": "Acerca de",
        "btn_lang": "Idioma: ES",
        "lang_lbl": "Idioma:",
        "theme_lbl": "Tema:",
        "themes": {
            "dark": "Oscuro",
            "light": "Claro",
            "gta": "GTA (Miami)",
            "fallout": "Fallout (Pip-Boy)",
            "metro": "Metro 2033",
            "umbrella": "Umbrella Corporation",
        },
        "btn_theme_dark": "Tema: Oscuro",
        "btn_theme_light": "Tema: Claro",
        "btn_pdf": "Exportar PDF",
        "btn_schematic": "Esquema eléctrico (E3)",
        "btn_specs": "Especificaciones",
        "adc_lbl": "ADC:",
        "adc_spi": "SPI (ADS124S08)",
        "adc_i2c": "I²C (2× ADS122C04)",
        "adc_digital": "I²C (VEML4031 + ADS122C04)",
        "adc_digital_as7331": "I²C (AS7331-AQF 0x74..0x77 + ADS122C04)",
        "sch_win_title": "Generador de esquema eléctrico (E3)",
        "specs_win_title": "Especificaciones técnicas de sensores solares (LEO ≤ 800 km)",
        "specs_tab_active": "Sensor activo",
        "specs_tab_all": "Comparar los 9",
        "specs_col_param": "Parámetro técnico",
        "specs_col_value": "Valor / especificación",
        "btn_exit": "Salir",
        "sensors": [
            "1. 4× OPR2101 — 4 rendijas diferenciales (Cruz)",
            "2. 4× OPR2101 — Centroide 6 píxeles redundante (Cruz)",
            "3. 4× VEML4031 — Pirámide 4 caras (45°, MSS)",
            "4. 1× Hamamatsu S5980 — Fotodiodo PIN 4 cuadrantes (FSS)",
            "5. 1× FD-19KK — PIN 4 cuadrantes TO hermético (FSS)",
            "6. 1× TCD1254GFG — CCD lineal rendija en N (2500 px, FSS)",
            "7. 4× AS7331-AQF — Pirámide UV antialbedo (45°, MSS)",
            "8. 4× VEMD5510FX01 — 4 rendijas diferenciales V(λ) (FSS)",
            "9. 1× NOIP1SN2000A-QTI — CMOS 2D digital 5×5 (DSS)",
        ],
        "grp_3d": " MODELO 3D DEL SENSOR & VECTOR SOLAR ",
        "cam_iso": "ISO",
        "cam_top": "SUPERIOR",
        "cam_side": "LATERAL",
        "cam_lid": "TAPA: ON",
        "cam_lid_off": "TAPA: OCULTA",
        "cam_reset": "REINIC. VISTA",
        "hud_hint": "Arrastrar izq.: rotar 3D | Rueda: zoom",
        "grp_sun": " POSICIÓN SOLAR & ENTORNO ORBITAL ",
        "lbl_tx": "Ángulo solar θX (°):",
        "lbl_ty": "Ángulo solar θY (°):",
        "lbl_flux": "Flujo solar E (W/m²):",
        "lbl_temp": "Temperatura T (°C):",
        "btn_sweep": "BARRIDO ORB.",
        "btn_sweep_stop": "PARAR BARRIDO",
        "grp_calc": " ÁNGULOS CALCULADOS & PRECISIÓN ",
        "lbl_calc_x": "θX calculado:",
        "lbl_calc_y": "θY calculado:",
        "lbl_err": "Error angular (ΔX, ΔY):",
        "lbl_norm": "Resp. norm. (SX, SY):",
        "lbl_fov_status": "Zona campo visual (FOV):",
        "fov_ok": "EN ZONA LINEAL",
        "fov_edge": "BORDE / NO LINEAL",
        "fov_out": "FUERA DE FOV",
        "grp_telem": " LECTURAS EN VIVO (TELEMETRÍA) ",
        "tab_wire": "Esquema de cableado e interfaz",
        "tab_code": "Código de cálculo angular",
        "btn_copy_code": "Copiar código",
        "copied_msg": "Código de cálculo angular copiado al portapapeles.",
        "about_title": "Acerca del autor",
        "about_prog": "Simulador 3D y telemetría de sensores solares espaciales",
        "about_author_lbl": "Autor:",
        "about_email_lbl": "Correo:",
        "about_ver_lbl": "Versión del software:",
        "about_desc": "Simulador interactivo de ingeniería para geometría 3D, aperturas ópticas,\nesquemas eléctricos y algoritmos de ángulo solar para 7 arquitecturas\nde sensores solares en órbita LEO (≤ 800 km, misión de 5 años).",
        "btn_copy_mail": "Copiar correo",
        "btn_close": "Cerrar",
        "pdf_title": "Exportar informe técnico a PDF",
        "pdf_ok": "Informe PDF con esquemas, cálculos y modelos 3D guardado:\n",
        "pdf_err": "Error al exportar PDF:\n",
        "status_ready": f"Listo | Autor: {APP_AUTHOR} | {APP_EMAIL_1} | Versión {APP_VERSION}",
        "adc_digital_noip": "LVDS 720Mbps + SPI (NOIP1SN2000A + ADS122C04)",
    },
    "HE": {
        "win_title": f"סימולטור חיישני שמש ללוויינים — {APP_AUTHOR} (v{APP_VERSION})",
        "header_title": "סימולטור חיישני שמש ללוויינים (LEO ≤ 800 ק״מ, 5 שנים)",
        "sensor_lbl": "דגם חיישן:",
        "btn_about": "אודות",
        "btn_lang": "שפה: HE",
        "lang_lbl": "שפה:",
        "theme_lbl": "ערכת נושא:",
        "themes": {
            "dark": "כהה",
            "light": "בהיר",
            "gta": "GTA (מיאמי)",
            "fallout": "Fallout (פיפ-בוי)",
            "metro": "מטרו 2033",
            "umbrella": "Umbrella Corporation",
        },
        "btn_theme_dark": "ערכת נושא: כהה",
        "btn_theme_light": "ערכת נושא: בהיר",
        "btn_pdf": "ייצוא PDF",
        "btn_schematic": "סכמה חשמלית (E3)",
        "btn_specs": "מפרט טכני",
        "adc_lbl": "ADC:",
        "adc_spi": "SPI (ADS124S08)",
        "adc_i2c": "I²C (2× ADS122C04)",
        "adc_digital": "I²C (VEML4031 + ADS122C04)",
        "adc_digital_as7331": "I²C (AS7331-AQF 0x74..0x77 + ADS122C04)",
        "sch_win_title": "מחולל סכמה חשמלית עקרונית (E3)",
        "specs_win_title": "מפרט טכני של חיישני שמש (LEO ≤ 800 ק״מ)",
        "specs_tab_active": "חיישן פעיל",
        "specs_tab_all": "השוואת כל 9 הדגמים",
        "specs_col_param": "פרמטר טכני",
        "specs_col_value": "ערך / מפרט",
        "btn_exit": "יציאה",
        "sensors": [
            "1. 4× OPR2101 — 4 חריצים דיפרנציאלי (צלב)",
            "2. 4× OPR2101 — צנטרואיד 6 פיקסלים עם יתירות (צלב)",
            "3. 4× VEML4031 — פירמידה 4 פאות (45°, MSS)",
            "4. 1× Hamamatsu S5980 — פוטודיודה 4 רביעים PIN (FSS)",
            "5. 1× FD-19KK — חיישן 4 רביעים הרמטי TO-Can (FSS)",
            "6. 1× TCD1254GFG — CCD לינארי חריץ N (2500 px, FSS)",
            "7. 4× AS7331-AQF — פירמידת UV אנטי-אלבדו (45°, MSS)",
            "8. 4× VEMD5510FX01 — 4 חריצים דיפרנציאלי V(λ) (FSS)",
            "9. 1× NOIP1SN2000A-QTI — CMOS 2D דיגיטלי 5×5 (DSS)",
        ],
        "grp_3d": " מודל תלת-ממדי של החיישן ווקטור שמש ",
        "cam_iso": "איזומטרי",
        "cam_top": "מלמעלה",
        "cam_side": "מהצד",
        "cam_lid": "מכסה: פעיל",
        "cam_lid_off": "מכסה: מוסתר",
        "cam_reset": "איפוס מבט",
        "hud_hint": "גרירה שמאלית: סיבוב 3D | גלגלת: זום",
        "grp_sun": " מיקום השמש וסביבה מסלולית ",
        "lbl_tx": "זווית שמש θX (°):",
        "lbl_ty": "זווית שמש θY (°):",
        "lbl_flux": "שטף שמש E (W/m²):",
        "lbl_temp": "טמפרטורה T (°C):",
        "btn_sweep": "סריקת מסלול",
        "btn_sweep_stop": "עצור סריקה",
        "grp_calc": " זוויות מחושבות ודיוק ",
        "lbl_calc_x": "θX מחושב:",
        "lbl_calc_y": "θY מחושב:",
        "lbl_err": "שגיאה זוויתית (ΔX, ΔY):",
        "lbl_norm": "תגובה מנורמלת (SX, SY):",
        "lbl_fov_status": "מצב שדה ראייה (FOV):",
        "fov_ok": "באזור הליניארי",
        "fov_edge": "קצה / לא ליניארי",
        "fov_out": "מחוץ ל-FOV",
        "grp_telem": " קריאות חיישן חיות (טלמטריה) ",
        "tab_wire": "סכמת חיווט וממשק",
        "tab_code": "קוד חישוב זוויות",
        "btn_copy_code": "העתק קוד",
        "copied_msg": "קוד חישוב הזוויות הועתק ללוח.",
        "about_title": "אודות המחבר",
        "about_prog": "סימולטור 3D וטלמטריה של חיישני שמש ללוויינים",
        "about_author_lbl": "מחבר:",
        "about_email_lbl": "דוא״ל:",
        "about_ver_lbl": "גרסת תוכנה:",
        "about_desc": "סימולטור הנדסי אינטראקטיבי לגאומטריה תלת-ממדית, צמצמים אופטיים,\nסכמות חשמליות ואלגוריתמי זווית שמש עבור 7 ארכיטקטורות\nחיישני שמש במסלול LEO (≤ 800 ק״מ, משימת 5 שנים).",
        "btn_copy_mail": "העתק דוא״ל",
        "btn_close": "סגור",
        "pdf_title": "ייצוא דוח הנדסי ל-PDF",
        "pdf_ok": "דוח PDF עם סכמות, חישובים ומודלים תלת-ממדיים נשמר:\n",
        "pdf_err": "שגיאה בייצוא PDF:\n",
        "status_ready": f"מוכן | מחבר: {APP_AUTHOR} | {APP_EMAIL_1} | גרסה {APP_VERSION}",
        "adc_digital_noip": "LVDS 720Mbps + SPI (NOIP1SN2000A + ADS122C04)",
    },
    "PL": {
        "win_title": f"Symulator Czujników Słońca KA — {APP_AUTHOR} (v{APP_VERSION})",
        "header_title": "SYMULATOR CZUJNIKÓW SŁOŃCA KA (LEO ≤ 800 km, 5 LAT)",
        "sensor_lbl": "Model czujnika:",
        "btn_about": "O autorze",
        "btn_lang": "Język: PL",
        "lang_lbl": "Język:",
        "theme_lbl": "Motyw:",
        "themes": {
            "dark": "Ciemny",
            "light": "Jasny",
            "gta": "GTA (Miami)",
            "fallout": "Fallout (Pip-Boy)",
            "metro": "Metro 2033",
            "umbrella": "Umbrella Corporation",
        },
        "btn_theme_dark": "Motyw: Ciemny",
        "btn_theme_light": "Motyw: Jasny",
        "btn_pdf": "Eksport PDF",
        "btn_schematic": "Schemat elektr. (E3)",
        "btn_specs": "Specyfikacja",
        "adc_lbl": "ADC:",
        "adc_spi": "SPI (ADS124S08)",
        "adc_i2c": "I²C (2× ADS122C04)",
        "adc_digital": "I²C (VEML4031 + ADS122C04)",
        "adc_digital_as7331": "I²C (AS7331-AQF 0x74..0x77 + ADS122C04)",
        "sch_win_title": "Generator schematu elektrycznego (E3)",
        "specs_win_title": "Specyfikacja techniczna czujników Słońca (LEO ≤ 800 km)",
        "specs_tab_active": "Aktywny czujnik",
        "specs_tab_all": "Porównaj wszystkie 9",
        "specs_col_param": "Parametr techniczny",
        "specs_col_value": "Wartość / specyfikacja",
        "btn_exit": "Wyjście",
        "sensors": [
            "1. 4× OPR2101 — 4-szczelinowy różnicowy (Krzyż)",
            "2. 4× OPR2101 — Centroidowy 6-pikselowy redundantny (Krzyż)",
            "3. 4× VEML4031 — Piramida 4-ścienna (45°, MSS)",
            "4. 1× Hamamatsu S5980 — Fotodioda 4-kwadrantowa PIN (FSS)",
            "5. 1× FD-19KK — Hermetyczna 4-kwadrantowa TO-Can (FSS)",
            "6. 1× TCD1254GFG — Liniowy CCD ze szczeliną N (2500 px, FSS)",
            "7. 4× AS7331-AQF — Piramida UV antyalbedo (45°, MSS)",
            "8. 4× VEMD5510FX01 — 4-szczelinowy różnicowy V(λ) (FSS)",
            "9. 1× NOIP1SN2000A-QTI — Cyfrowy 2D CMOS 5×5 (DSS)",
        ],
        "grp_3d": " MODEL 3D CZUJNIKA I WEKTOR SŁOŃCA ",
        "cam_iso": "ISO",
        "cam_top": "GÓRA",
        "cam_side": "BOK",
        "cam_lid": "POKRYWA: WŁ",
        "cam_lid_off": "POKRYWA: UKR",
        "cam_reset": "RESET WIDOKU",
        "hud_hint": "Lewy przycisk: obrót 3D | Rolka: zoom",
        "grp_sun": " POŁOŻENIE SŁOŃCA I ŚRODOWISKO ORBITALNE ",
        "lbl_tx": "Kąt Słońca θX (°):",
        "lbl_ty": "Kąt Słońca θY (°):",
        "lbl_flux": "Strumień E (W/m²):",
        "lbl_temp": "Temperatura T (°C):",
        "btn_sweep": "SKAN ORBIT.",
        "btn_sweep_stop": "STOP SKANU",
        "grp_calc": " OBLICZONE KĄTY I DOKŁADNOŚĆ ",
        "lbl_calc_x": "Obliczone θX:",
        "lbl_calc_y": "Obliczone θY:",
        "lbl_err": "Błąd kątowy (ΔX, ΔY):",
        "lbl_norm": "Odp. znorm. (SX, SY):",
        "lbl_fov_status": "Strefa widzenia (FOV):",
        "fov_ok": "W STREFIE LINIOWEJ",
        "fov_edge": "KRAWĘDŹ / NIELIN.",
        "fov_out": "POZA FOV",
        "grp_telem": " ODCZYTY NA ŻYWO (TELEMETRIA) ",
        "tab_wire": "Schemat połączeń i interfejs",
        "tab_code": "Kod obliczania kątów",
        "btn_copy_code": "Kopiuj kod",
        "copied_msg": "Kod obliczania kątów skopiowano do schowka.",
        "about_title": "O autorze",
        "about_prog": "Symulator 3D i telemetrii czujników Słońca KA",
        "about_author_lbl": "Autor:",
        "about_email_lbl": "E-mail:",
        "about_ver_lbl": "Wersja programu:",
        "about_desc": "Interaktywny symulator inżynierski geometrii 3D, przysłon optycznych,\nschematów elektrycznych i algorytmów kąta Słońca dla 7 architektur\nczujników satelitarnych na orbicie LEO (≤ 800 km, misja 5 lat).",
        "btn_copy_mail": "Kopiuj e-mail",
        "btn_close": "Zamknij",
        "pdf_title": "Eksport raportu technicznego do PDF",
        "pdf_ok": "Raport PDF ze schematami, obliczeniami i modelami 3D zapisany:\n",
        "pdf_err": "Błąd eksportu PDF:\n",
        "status_ready": f"Gotowy | Autor: {APP_AUTHOR} | {APP_EMAIL_1} | Wersja {APP_VERSION}",
        "adc_digital_noip": "LVDS 720Mbps + SPI (NOIP1SN2000A + ADS122C04)",
    },
    "ZH": {
        "win_title": f"航天器太阳敏感器仿真器 — {APP_AUTHOR} (v{APP_VERSION})",
        "header_title": "航天器太阳敏感器仿真器（LEO ≤ 800 km，5年寿命）",
        "sensor_lbl": "敏感器型号:",
        "btn_about": "关于",
        "btn_lang": "语言: ZH",
        "lang_lbl": "语言:",
        "theme_lbl": "主题:",
        "themes": {
            "dark": "深色",
            "light": "浅色",
            "gta": "GTA (迈阿密)",
            "fallout": "辐射 (哔哔小子)",
            "metro": "地铁 2033",
            "umbrella": "保护伞公司",
        },
        "btn_theme_dark": "主题: 深色",
        "btn_theme_light": "主题: 浅色",
        "btn_pdf": "导出 PDF",
        "btn_schematic": "原理图 (E3)",
        "btn_specs": "技术参数",
        "adc_lbl": "ADC:",
        "adc_spi": "SPI (ADS124S08)",
        "adc_i2c": "I²C (2× ADS122C04)",
        "adc_digital": "I²C (VEML4031 + ADS122C04)",
        "adc_digital_as7331": "I²C (AS7331-AQF 0x74..0x77 + ADS122C04)",
        "sch_win_title": "电气原理图生成器 (E3)",
        "specs_win_title": "太阳敏感器技术参数表（LEO ≤ 800 km）",
        "specs_tab_active": "当前型号",
        "specs_tab_all": "对比全部 9 种",
        "specs_col_param": "技术参数",
        "specs_col_value": "指标 / 规格",
        "btn_exit": "退出",
        "sensors": [
            "1. 4× OPR2101 — 四狭缝差分式 (十字布局)",
            "2. 4× OPR2101 — 6像素质心冗余式 (十字布局)",
            "3. 4× VEML4031 — 四面体金字塔 (45°, MSS)",
            "4. 1× Hamamatsu S5980 — 四象限 PIN 光电二极管 (FSS)",
            "5. 1× FD-19KK — 气密 TO 封装四象限 PIN (FSS)",
            "6. 1× TCD1254GFG — N形狭缝线阵 CCD (2500像素, FSS)",
            "7. 4× AS7331-AQF — 抗反照紫外金字塔 (45°, MSS)",
            "8. 4× VEMD5510FX01 — 四狭缝差分式 V(λ) (FSS)",
            "9. 1× NOIP1SN2000A-QTI — 数字 2D CMOS 5×5 (DSS)",
        ],
        "grp_3d": " 敏感器 3D 模型与太阳矢量 ",
        "cam_iso": "等轴测",
        "cam_top": "俯视",
        "cam_side": "侧视",
        "cam_lid": "盖板: 开",
        "cam_lid_off": "盖板: 隐",
        "cam_reset": "重置视角",
        "hud_hint": "左键拖动：旋转 3D | 滚轮：缩放",
        "grp_sun": " 太阳姿态与轨道环境 ",
        "lbl_tx": "太阳角 θX (°):",
        "lbl_ty": "太阳角 θY (°):",
        "lbl_flux": "太阳辐照度 E (W/m²):",
        "lbl_temp": "温度 T (°C):",
        "btn_sweep": "轨道扫描",
        "btn_sweep_stop": "停止扫描",
        "grp_calc": " 解算角度与精度 ",
        "lbl_calc_x": "解算 θX:",
        "lbl_calc_y": "解算 θY:",
        "lbl_err": "角度误差 (ΔX, ΔY):",
        "lbl_norm": "归一化响应 (SX, SY):",
        "lbl_fov_status": "视场状态 (FOV):",
        "fov_ok": "线性视场内",
        "fov_edge": "边缘 / 非线性",
        "fov_out": "超出视场",
        "grp_telem": " 实时通道遥测读数 ",
        "tab_wire": "接线与接口示意图",
        "tab_code": "角度解算代码",
        "btn_copy_code": "复制代码",
        "copied_msg": "太阳角解算代码已复制到剪贴板。",
        "about_title": "关于作者",
        "about_prog": "航天器太阳敏感器 3D 与遥测仿真器",
        "about_author_lbl": "作者:",
        "about_email_lbl": "邮箱:",
        "about_ver_lbl": "软件版本:",
        "about_desc": "面向低地球轨道（LEO ≤ 800 km，5 年寿命）7 种航天器太阳敏感器架构的\n交互式工程仿真软件，集成 3D 几何模型、光学光阑、电气原理图与\n实时太阳角解算算法。",
        "btn_copy_mail": "复制邮箱",
        "btn_close": "关闭",
        "pdf_title": "导出工程技术报告为 PDF",
        "pdf_ok": "包含原理图、计算与 3D 模型的 PDF 报告已保存：\n",
        "pdf_err": "PDF 导出失败：\n",
        "status_ready": f"就绪 | 作者: {APP_AUTHOR} | {APP_EMAIL_1} | 版本 {APP_VERSION}",
        "adc_digital_noip": "LVDS 720Mbps + SPI (NOIP1SN2000A + ADS122C04)",
    },
    "AR": {
        "win_title": f"محاكي مستشعرات الشمس للأقمار الصناعية — {APP_AUTHOR} (v{APP_VERSION})",
        "header_title": "محاكي مستشعرات الشمس للأقمار الصناعية (LEO ≤ 800 كم، 5 سنوات)",
        "sensor_lbl": "طراز المستشعر:",
        "btn_about": "حول",
        "btn_lang": "اللغة: AR",
        "lang_lbl": "اللغة:",
        "theme_lbl": "السمة:",
        "themes": {
            "dark": "داكن",
            "light": "فاتح",
            "gta": "GTA (ميامي)",
            "fallout": "Fallout (بيب-بوي)",
            "metro": "مترو 2033",
            "umbrella": "Umbrella Corporation",
        },
        "btn_theme_dark": "السمة: داكن",
        "btn_theme_light": "السمة: فاتح",
        "btn_pdf": "تصدير PDF",
        "btn_schematic": "مخطط كهربائي (E3)",
        "btn_specs": "المواصفات",
        "adc_lbl": "ADC:",
        "adc_spi": "SPI (ADS124S08)",
        "adc_i2c": "I²C (2× ADS122C04)",
        "adc_digital": "I²C (VEML4031 + ADS122C04)",
        "adc_digital_as7331": "I²C (AS7331-AQF 0x74..0x77 + ADS122C04)",
        "sch_win_title": "مولد المخطط الكهربائي التفصيلي (E3)",
        "specs_win_title": "المواصفات الفنية لمستشعرات الشمس (LEO ≤ 800 كم)",
        "specs_tab_active": "المستشعر النشط",
        "specs_tab_all": "مقارنة الكل (9)",
        "specs_col_param": "المعامل الفني",
        "specs_col_value": "القيمة / المواصفة",
        "btn_exit": "خروج",
        "sensors": [
            "1. 4× OPR2101 — تفاضلي بـ 4 شقوق (صليبي)",
            "2. 4× OPR2101 — مركزي 6 بكسل احتياطي (صليبي)",
            "3. 4× VEML4031 — هرم رباعي الأوجه (45°، MSS)",
            "4. 1× Hamamatsu S5980 — ثنائي ضوئي رباعي الأرباع PIN (FSS)",
            "5. 1× FD-19KK — رباعي الأرباع محكم TO-Can PIN (FSS)",
            "6. 1× TCD1254GFG — CCD خطي بشق N (2500 بكسل، FSS)",
            "7. 4× AS7331-AQF — هرم فوق بنفسجي مضاد للبياض (45°، MSS)",
            "8. 4× VEMD5510FX01 — تفاضلي بـ 4 شقوق V(λ) (FSS)",
            "9. 1× NOIP1SN2000A-QTI — CMOS رقمي 2D 5×5 (DSS)",
        ],
        "grp_3d": " نموذج 3D للمستشعر ومتجه الشمس ",
        "cam_iso": "أيزومتري",
        "cam_top": "علوي",
        "cam_side": "جانبي",
        "cam_lid": "الغطاء: ظاهر",
        "cam_lid_off": "الغطاء: مخفي",
        "cam_reset": "إعادة ضبط",
        "hud_hint": "سحب أيسر: تدوير 3D | عجلة: تكبير",
        "grp_sun": " موضع الشمس والبيئة المدارية ",
        "lbl_tx": "زاوية الشمس θX (°):",
        "lbl_ty": "زاوية الشمس θY (°):",
        "lbl_flux": "التدفق الشمسي E (W/m²):",
        "lbl_temp": "الحرارة T (°C):",
        "btn_sweep": "مسح مداري",
        "btn_sweep_stop": "إيقاف المسح",
        "grp_calc": " الزوايا المحسوبة والدقة ",
        "lbl_calc_x": "θX المحسوبة:",
        "lbl_calc_y": "θY المحسوبة:",
        "lbl_err": "الخطأ الزاوي (ΔX, ΔY):",
        "lbl_norm": "الاستجابة المعيارية (SX, SY):",
        "lbl_fov_status": "حالة مجال الرؤية (FOV):",
        "fov_ok": "ضمن المنطقة الخطية",
        "fov_edge": "حافة / غير خطي",
        "fov_out": "خارج FOV",
        "grp_telem": " قراءات القنوات الحية (القياس عن بعد) ",
        "tab_wire": "مخطط التوصيل والواجهة",
        "tab_code": "شيفرة حساب الزوايا",
        "btn_copy_code": "نسخ الشيفرة",
        "copied_msg": "تم نسخ شيفرة حساب زوايا الشمس إلى الحافظة.",
        "about_title": "حول المؤلف",
        "about_prog": "محاكي 3D وقياس عن بعد لمستشعرات الشمس الفضائية",
        "about_author_lbl": "المؤلف:",
        "about_email_lbl": "البريد:",
        "about_ver_lbl": "إصدار البرنامج:",
        "about_desc": "محاكي هندسي تفاعلي للهندسة ثلاثية الأبعاد، الفتحات البصرية،\nالمخططات الكهربائية وخوارزميات زوايا الشمس لـ 7 معماريات\nفي مدار LEO (≤ 800 كم، مهمة 5 سنوات).",
        "btn_copy_mail": "نسخ البريد",
        "btn_close": "إغلاق",
        "pdf_title": "تصدير التقرير الهندسي إلى PDF",
        "pdf_ok": "تم حفظ تقرير PDF مع المخططات والحسابات ونماذج 3D:\n",
        "pdf_err": "خطأ في تصدير PDF:\n",
        "status_ready": f"جاهز | المؤلف: {APP_AUTHOR} | {APP_EMAIL_1} | الإصدار {APP_VERSION}",
        "adc_digital_noip": "LVDS 720Mbps + SPI (NOIP1SN2000A + ADS122C04)",
    },
    "FA": {
        "win_title": f"شبیه‌ساز حسگر خورشیدی ماهواره — {APP_AUTHOR} (v{APP_VERSION})",
        "header_title": "شبیه‌ساز حسگر خورشیدی ماهواره (LEO ≤ 800 کیلومتر، ۵ سال)",
        "sensor_lbl": "مدل حسگر:",
        "btn_about": "درباره",
        "btn_lang": "زبان: FA",
        "lang_lbl": "زبان:",
        "theme_lbl": "پوسته:",
        "themes": {
            "dark": "تیره",
            "light": "روشن",
            "gta": "GTA (میامی)",
            "fallout": "Fallout (پیپ‌بوی)",
            "metro": "مترو 2033",
            "umbrella": "Umbrella Corporation",
        },
        "btn_theme_dark": "پوسته: تیره",
        "btn_theme_light": "پوسته: روشن",
        "btn_pdf": "خروجی PDF",
        "btn_schematic": "شماتیک الکتریکی (E3)",
        "btn_specs": "مشخصات فنی",
        "adc_lbl": "ADC:",
        "adc_spi": "SPI (ADS124S08)",
        "adc_i2c": "I²C (2× ADS122C04)",
        "adc_digital": "I²C (VEML4031 + ADS122C04)",
        "adc_digital_as7331": "I²C (AS7331-AQF 0x74..0x77 + ADS122C04)",
        "sch_win_title": "تولیدکننده شماتیک مدار الکتریکی (E3)",
        "specs_win_title": "مشخصات فنی حسگرهای خورشیدی (LEO ≤ 800 کیلومتر)",
        "specs_tab_active": "حسگر فعال",
        "specs_tab_all": "مقایسه هر ۹ مدل",
        "specs_col_param": "پارامتر فنی",
        "specs_col_value": "مقدار / مشخصات",
        "btn_exit": "خروج",
        "sensors": [
            "1. 4× OPR2101 — تفاضلی ۴ شکاف (صلیبی)",
            "2. 4× OPR2101 — مرکزثقل ۶ پیکسلی افزونه (صلیبی)",
            "3. 4× VEML4031 — هرم ۴ وجهی (45°، MSS)",
            "4. 1× Hamamatsu S5980 — فتودیود ۴ ربعی PIN (FSS)",
            "5. 1× FD-19KK — ۴ ربعی هرمتیک TO-Can PIN (FSS)",
            "6. 1× TCD1254GFG — CCD خطی شکاف N (2500 px، FSS)",
            "7. 4× AS7331-AQF — هرم UV ضدآلبدو (45°، MSS)",
            "8. 4× VEMD5510FX01 — تفاضلی ۴ شکاف V(λ) (FSS)",
            "9. 1× NOIP1SN2000A-QTI — CMOS دیجیتال 2D 5×5 (DSS)",
        ],
        "grp_3d": " مدل سه‌بعدی حسگر و بردار خورشید ",
        "cam_iso": "ایزومتریک",
        "cam_top": "بالا",
        "cam_side": "جانبی",
        "cam_lid": "درپوش: روشن",
        "cam_lid_off": "درپوش: پنهان",
        "cam_reset": "بازنشانی نما",
        "hud_hint": "کشیدن چپ: چرخش 3D | اسکرول: بزرگنمایی",
        "grp_sun": " موقعیت خورشید و محیط مداری ",
        "lbl_tx": "زاویه خورشید θX (°):",
        "lbl_ty": "زاویه خورشید θY (°):",
        "lbl_flux": "شار خورشیدی E (W/m²):",
        "lbl_temp": "دما T (°C):",
        "btn_sweep": "پویش مداری",
        "btn_sweep_stop": "توقف پویش",
        "grp_calc": " زوایای محاسبه‌شده و دقت ",
        "lbl_calc_x": "θX محاسبه‌شده:",
        "lbl_calc_y": "θY محاسبه‌شده:",
        "lbl_err": "خطای زاویه‌ای (ΔX, ΔY):",
        "lbl_norm": "پاسخ نرمال‌شده (SX, SY):",
        "lbl_fov_status": "وضعیت میدان دید (FOV):",
        "fov_ok": "در ناحیه خطی",
        "fov_edge": "لبه / غیرخطی",
        "fov_out": "خارج از FOV",
        "grp_telem": " قرائت زنده کانال‌ها (تله‌متری) ",
        "tab_wire": "شماتیک سیم‌کشی و رابط",
        "tab_code": "کد محاسبه زاویه",
        "btn_copy_code": "کپی کد",
        "copied_msg": "کد محاسبه زوایای خورشید در کلیپ‌بورد کپی شد.",
        "about_title": "درباره نویسنده",
        "about_prog": "شبیه‌ساز سه‌بعدی و تله‌متری حسگرهای خورشیدی فضایی",
        "about_author_lbl": "نویسنده:",
        "about_email_lbl": "ایمیل:",
        "about_ver_lbl": "نسخه نرم‌افزار:",
        "about_desc": "شبیه‌ساز مهندسی تعاملی برای هندسه سه‌بعدی، روزنه‌های نوری،\nشماتیک‌های الکتریکی و الگوریتم‌های زاویه خورشید برای ۷ معماری\nدر مدار LEO (≤ 800 کیلومتر، مأموریت ۵ ساله).",
        "btn_copy_mail": "کپی ایمیل",
        "btn_close": "بستن",
        "pdf_title": "خروجی گزارش مهندسی به PDF",
        "pdf_ok": "گزارش PDF شامل شماتیک‌ها، محاسبات و مدل‌های سه‌بعدی ذخیره شد:\n",
        "pdf_err": "خطا در خروجی PDF:\n",
        "status_ready": f"آماده | نویسنده: {APP_AUTHOR} | {APP_EMAIL_1} | نسخه {APP_VERSION}",
        "adc_digital_noip": "LVDS 720Mbps + SPI (NOIP1SN2000A + ADS122C04)",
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
    if sensor_idx == 6:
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

    # -------------------------------------------------------------------------
    # 7: 4x Vishay VEMD5510FX01 — 4-Slit Differential Knife-Edge FSS (FSS-4xVEMD5510-3D)
    # -------------------------------------------------------------------------
    if sensor_idx == 7:
        H_ap = 1.9
        W_clean = 1.8
        H_clean = 3.0
        knife_x0 = -0.6
        slit_w = 2.0
        slit_l = 4.8
        penumbra_half = 0.0088
        fov_lin = math.degrees(math.atan((W_clean / 2.0 - penumbra_half) / H_ap))

        I_clean_full = 0.56 * (flux_wm2 / 1361.0) * (1.0 + 0.0008 * (temp_c - 20.0))
        J_vemd = I_clean_full / (W_clean * H_clean)

        dx = H_ap * math.tan(math.radians(tx_deg))
        dy = H_ap * math.tan(math.radians(ty_deg))

        def vemd_active_area(x0, x1, y0, y1):
            area = overlap_1d(-1.5, 0.3, x0, x1) * overlap_1d(-1.8, 1.2, y0, y1)
            kx0 = max(0.3, x0)
            kx1 = min(1.5, x1)
            if kx1 > kx0:
                steps = 12
                step_x = (kx1 - kx0) / steps
                for k in range(steps):
                    xm = kx0 + (k + 0.5) * step_x
                    area += step_x * overlap_1d(-1.8, 1.5 - xm, y0, y1)
            return area

        I_xp = J_vemd * vemd_active_area(knife_x0 + dx - slit_w, knife_x0 + dx, -0.3 + dy - slit_l / 2, -0.3 + dy + slit_l / 2)
        I_xm = J_vemd * vemd_active_area(knife_x0 - dx - slit_w, knife_x0 - dx, -0.3 - dy - slit_l / 2, -0.3 - dy + slit_l / 2)
        I_yp = J_vemd * vemd_active_area(knife_x0 + dy - slit_w, knife_x0 + dy, -0.3 - dx - slit_l / 2, -0.3 - dx + slit_l / 2)
        I_ym = J_vemd * vemd_active_area(knife_x0 - dy - slit_w, knife_x0 - dy, -0.3 + dx - slit_l / 2, -0.3 + dx + slit_l / 2)

        sx = (I_xp - I_xm) / (I_xp + I_xm) if (I_xp + I_xm) > 1e-6 else 0.0
        sy = (I_yp - I_ym) / (I_yp + I_ym) if (I_yp + I_ym) > 1e-6 else 0.0

        dx_calc = sx * (W_clean / 2.0)
        dy_calc = sy * (W_clean / 2.0)
        tx_calc = math.degrees(math.atan(dx_calc / H_ap))
        ty_calc = math.degrees(math.atan(dy_calc / H_ap))

        max_ang = max(abs(tx_deg), abs(ty_deg))
        if (I_xp + I_xm) < 1e-4 or (I_yp + I_ym) < 1e-4:
            status = "OUT"
        elif max_ang <= fov_lin:
            status = "OK"
        else:
            status = "EDGE"

        adc_scale = 65535.0 / 0.65
        channels = [
            ("I_X+ (VEMD1)", f"{I_xp:.4f} mA", int(min(65535, I_xp * adc_scale)), I_xp / 0.65),
            ("I_X- (VEMD2)", f"{I_xm:.4f} mA", int(min(65535, I_xm * adc_scale)), I_xm / 0.65),
            ("I_Y+ (VEMD3)", f"{I_yp:.4f} mA", int(min(65535, I_yp * adc_scale)), I_yp / 0.65),
            ("I_Y- (VEMD4)", f"{I_ym:.4f} mA", int(min(65535, I_ym * adc_scale)), I_ym / 0.65),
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
    # 8: 1x onsemi NOIP1SN2000A-QTI (PYTHON 2000) — Digital 2D Coded-Mask FSS
    # -------------------------------------------------------------------------
    H_ap = 4.0
    pix_pitch = 0.0048
    x_holes = (-1.45, -0.75, 0.0, 0.65, 1.4)
    y_holes = (-1.15, -0.55, 0.0, 0.65, 1.2)
    x_bound = 4.608 - 0.12
    y_bound = 2.88 - 0.12

    dx = H_ap * math.tan(math.radians(tx_deg))
    dy = H_ap * math.tan(math.radians(ty_deg))

    n_vis = 0
    sum_dx = 0.0
    sum_dy = 0.0
    for hx in x_holes:
        for hy in y_holes:
            sx_spot = hx + dx
            sy_spot = hy + dy
            if abs(sx_spot) <= x_bound and abs(sy_spot) <= y_bound:
                n_vis += 1
                sum_dx += sx_spot - hx
                sum_dy += sy_spot - hy

    dx_calc = (sum_dx / n_vis) if n_vis > 0 else 0.0
    dy_calc = (sum_dy / n_vis) if n_vis > 0 else 0.0
    tx_calc = math.degrees(math.atan(dx_calc / H_ap)) if n_vis > 0 else 0.0
    ty_calc = math.degrees(math.atan(dy_calc / H_ap)) if n_vis > 0 else 0.0

    status = "OUT" if n_vis == 0 else ("OK" if n_vis == 25 else "EDGE")
    sx = max(-1.0, min(1.0, dx_calc / 3.05))
    sy = max(-1.0, min(1.0, dy_calc / 1.56))

    fid_px_x = max(0.0, min(1920.0, 960.0 + dx / pix_pitch))
    fid_px_y = max(0.0, min(1200.0, 600.0 + dy / pix_pitch))

    cos_inc = 1.0 / math.sqrt(1.0 + math.tan(math.radians(tx_deg)) ** 2 + math.tan(math.radians(ty_deg)) ** 2)
    peak_dn = (
        min(1023, max(8, round(614.0 * (flux_wm2 / 1361.0) * (cos_inc ** 1.8) * (1.0 - 0.0002 * (temp_c - 20.0)))))
        if n_vis > 0
        else 8
    )
    t_die_c = temp_c + 4.5

    channels = [
        ("Fiducial X (px)", f"{fid_px_x:.1f} px ({dx:+.2f} mm)", int(min(65535, (fid_px_x / 1920.0) * 65535)), fid_px_x / 1920.0),
        ("Fiducial Y (px)", f"{fid_px_y:.1f} px ({dy:+.2f} mm)", int(min(65535, (fid_px_y / 1200.0) * 65535)), fid_px_y / 1200.0),
        ("Coded Spots (5×5)", f"{n_vis} / 25 spots", int((n_vis / 25.0) * 65535), n_vis / 25.0),
        ("Peak DN (10-bit)", f"{peak_dn} / 1023 DN", int((peak_dn / 1023.0) * 65535), peak_dn / 1023.0),
        ("Pt1000 / T_die", f"{r_pt1:.1f} Ω ({t_die_c:.1f}°C)", int(min(65535, (r_pt1 / 1600.0) * 65535)), (temp_c + 60.0) / 175.0),
    ]
    return {
        "tx_calc": tx_calc,
        "ty_calc": ty_calc,
        "sx": sx,
        "sy": sy,
        "status": status,
        "fov_limit": 36.0,
        "channels": channels,
        "spot_dx": dx,
        "spot_dy": dy,
        "extra": {"n_vis": n_vis, "peak_dn": peak_dn, "t_die_c": t_die_c, "r_pt1": r_pt1},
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
    7: """// =========================================================================
// 8. 4x Vishay VEMD5510FX01 — 4-Slit Differential Knife-Edge FSS
//    Built-in V(lambda) filter (420-620 nm, 540 nm peak) -> 2-glass stack
//    Chamfer-free active strip W_clean = 1.80 mm (x_loc in [-1.50, +0.30])
//    Slits 2.00 x 4.80 mm at H_ap = 1.90 mm -> clean linear FOV +-25.13 deg
// =========================================================================
#include <math.h>

#define H_AP_MM       1.90f   // Distance from Si die to chrome 4-slit mask
#define W_CLEAN_HALF  0.90f   // Half of chamfer-free 1.80 mm linear span
#define RAD_TO_DEG    57.2957795f

typedef struct {
    float theta_x_deg;
    float theta_y_deg;
    int   valid;
} VemdAngles_t;

VemdAngles_t ComputeSunAngles_4xVEMD5510(float I_xp, float I_xm,
                                         float I_yp, float I_ym)
{
    VemdAngles_t out = {0.0f, 0.0f, 0};
    float sum_x = I_xp + I_xm;
    float sum_y = I_yp + I_ym;

    if (sum_x < 1e-4f || sum_y < 1e-4f) {
        return out; // Eclipse or outside FOV
    }

    // Ratiometric differential response cancels AM0 drift & V(lambda) aging
    float S_x = (I_xp - I_xm) / sum_x;
    float S_y = (I_yp - I_ym) / sum_y;

    // Exact linear knife-edge inverse inside chamfer-free zone (+-25.13 deg)
    out.theta_x_deg = atanf((S_x * W_CLEAN_HALF) / H_AP_MM) * RAD_TO_DEG;
    out.theta_y_deg = atanf((S_y * W_CLEAN_HALF) / H_AP_MM) * RAD_TO_DEG;
    out.valid = 1;
    return out;
}
""",
    8: """// =========================================================================
// 9. 1x onsemi NOIP1SN2000A-QTI (PYTHON 2000) — Digital 2D Coded-Mask FSS
//    1920 x 1200 monochrome global-shutter CMOS (4.8 um pitch, 10-bit ADC)
//    5x5 non-uniform coded aperture mask at H_ap = 4.00 mm (ND 3.0 + Ce)
//    Full 25-spot FOV: +-36.0 deg (X) x +-19.7 deg (Y), 25-spot RMS ~2.48"
// =========================================================================
#include <math.h>

#define H_AP_MM      4.00f     // Focal height from Si die to 5x5 chrome mask
#define PIX_PITCH_MM 0.0048f   // 4.8 um pixel pitch (9.216 x 5.760 mm AA)
#define CX_PX        960.0f    // Optical center X pixel (LCC-84 offset comp.)
#define CY_PX        600.0f    // Optical center Y pixel
#define RAD_TO_DEG   57.2957795f

typedef struct {
    float x_px;     // Sub-pixel centroid X (0..1919)
    float y_px;     // Sub-pixel centroid Y (0..1199)
    float hole_x;   // Matched coded pinhole X (mm)
    float hole_y;   // Matched coded pinhole Y (mm)
} CodedSpot_t;

// Average displacement over all N matched coded pinholes (up to 25 spots)
int ComputeSunAngles_NOIP1SN2000A(const CodedSpot_t *spots, int n_spots,
                                  float *theta_x_deg, float *theta_y_deg)
{
    if (n_spots <= 0) {
        *theta_x_deg = 0.0f;
        *theta_y_deg = 0.0f;
        return 0;
    }

    float sum_dx = 0.0f, sum_dy = 0.0f;
    for (int i = 0; i < n_spots; i++) {
        float x_mm = (spots[i].x_px - CX_PX) * PIX_PITCH_MM;
        float y_mm = (spots[i].y_px - CY_PX) * PIX_PITCH_MM;
        sum_dx += (x_mm - spots[i].hole_x);
        sum_dy += (y_mm - spots[i].hole_y);
    }

    // 25-spot averaging reduces centroid noise by sqrt(25) = 5x (~2.48 arcsec)
    float dx_mm = sum_dx / (float)n_spots;
    float dy_mm = sum_dy / (float)n_spots;
    *theta_x_deg = atanf(dx_mm / H_AP_MM) * RAD_TO_DEG;
    *theta_y_deg = atanf(dy_mm / H_AP_MM) * RAD_TO_DEG;
    return n_spots;
}
""",
}


# =============================================================================
# BUILT-IN ZERO-DEPENDENCY VECTOR PDF GENERATOR (WITH TRUETYPE UNICODE FONT)
# =============================================================================
def _find_system_ttf(lang="RU"):
    """Search Windows/Linux paths for a Unicode TrueType font covering the active language script."""
    script_candidates = []
    if lang == "ZH":
        script_candidates = [
            r"C:\Windows\Fonts\simhei.ttf",
            r"C:\Windows\Fonts\msyh.ttf",
            "/usr/share/fonts/truetype/noto/NotoSansSC-Regular.ttf",
            "/usr/share/fonts/truetype/arphic/uming.ttf",
            "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttf",
        ]
    elif lang == "HE":
        script_candidates = [
            r"C:\Windows\Fonts\arial.ttf",
            "/usr/share/fonts/truetype/noto/NotoSansHebrew-Regular.ttf",
            "/usr/share/fonts/truetype/noto/NotoSerifHebrew-Regular.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]
    elif lang in ("AR", "FA"):
        script_candidates = [
            r"C:\Windows\Fonts\arial.ttf",
            r"C:\Windows\Fonts\tahoma.ttf",
            "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf",
            "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]
    candidates = script_candidates + [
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

    def __init__(self, ttf_path, page_w=595.28, page_h=841.89, page_bg_hex="#000000"):
        self.page_w = page_w  # A4 width in PostScript points (210 mm)
        self.page_h = page_h  # A4 height in PostScript points (297 mm)
        self.page_bg_hex = page_bg_hex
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
        # Paint full-page background matching the active UI theme palette
        self.fill_rgb(*PdfDrawAdapter._hex_to_rgb(self.page_bg_hex))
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
    elif sensor_idx == 6:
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

    # -------------------------------------------------------------------------
    # Sensor 7: 4x Vishay VEMD5510FX01 — 4-Slit Differential Knife-Edge FSS
    # -------------------------------------------------------------------------
    elif sensor_idx == 7:
        add_solid_box(-29, 29, -22, 22, 0, 3.5, "#141414", "#555555", layer=0)
        add_hollow_housing(-22, 22, -22, 22, 3.5, 14.8, "#161616", "#B8B8B8")
        add_solid_cylinder(15.0, 3.8, 5.4, 24, "#241800", "#332200", "#D4A017", 2, 0, (0.0, 0.0, 4.6), flat_y_min=-14.0)
        add_solid_box(-6.5, -4.5, -6.1, -4.9, 5.4, 5.95, "#3A2800", "#FFD700", layer=2, group_center=(-5.5, -5.5, 5.65))

        for deg_b in (45, 135, 225, 315):
            ab = math.radians(deg_b)
            cb, sb = math.cos(ab), math.sin(ab)
            prims.append(("poly", [
                (cb * 3.2, sb * 3.2, 5.45),
                (cb * 13.8, sb * 13.8, 5.45),
                (cb * 13.8, sb * 13.8, 7.6),
                (cb * 3.2, sb * 3.2, 7.6),
            ], "#101010", "#555555", {"layer": 2, "sub_order": 2, "group_center": (cb * 8.5, sb * 8.5, 6.5), "cull_mode": "none", "line_width": 0.85}))

        H_ap = 1.9
        dx_v = H_ap * math.tan(tx)
        dy_v = H_ap * math.tan(ty)

        def rot_chip_pt(cx, cy, rot_deg, xl, yl, z):
            rr = math.radians(rot_deg)
            c, s = math.cos(rr), math.sin(rr)
            return (cx + xl * c - yl * s, cy + xl * s + yl * c, z)

        chip_specs = [
            (7.4, 0.0, 0, dx_v, dy_v),
            (-7.4, 0.0, 180, -dx_v, -dy_v),
            (0.0, 7.4, 90, dy_v, -dx_v),
            (0.0, -7.4, 270, -dy_v, dx_v),
        ]
        p_corners = [(-2.0, -2.1), (2.0, -2.1), (2.0, 2.9), (-2.0, 2.9)]
        win_loc = [(-1.5, -1.8), (1.5, -1.8), (1.5, 0.0), (0.3, 1.2), (-1.5, 1.2)]

        for cx, cy, rot_deg, d_along, d_cross in chip_specs:
            gc = (cx, cy, 6.0)
            bot_q = [rot_chip_pt(cx, cy, rot_deg, xl, yl, 5.4) for xl, yl in p_corners]
            top_q = [rot_chip_pt(cx, cy, rot_deg, xl, yl, 6.3) for xl, yl in p_corners]
            for e in range(4):
                ne = (e + 1) % 4
                f_pts = [bot_q[e], bot_q[ne], top_q[ne], top_q[e]]
                ax, ay, az = f_pts[1][0] - f_pts[0][0], f_pts[1][1] - f_pts[0][1], f_pts[1][2] - f_pts[0][2]
                bx, by, bz = f_pts[2][0] - f_pts[0][0], f_pts[2][1] - f_pts[0][1], f_pts[2][2] - f_pts[0][2]
                nx, ny, nz = ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx
                nlen = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
                prims.append(("poly", f_pts, "#181818", "#777777", {"layer": 3, "sub_order": 1, "group_center": gc, "normal": (nx / nlen, ny / nlen, nz / nlen), "cull_mode": "solid", "line_width": 0.8}))
            prims.append(("poly", top_q, "#242424", "#AAAAAA", {"layer": 3, "sub_order": 2, "group_center": gc, "normal": (0.0, 0.0, 1.0), "cull_mode": "solid", "line_width": 0.95}))
            prims.append(("poly", [rot_chip_pt(cx, cy, rot_deg, xl, yl, 6.35) for xl, yl in win_loc], "#0D3B1E", "#33CC66", {"layer": 3, "sub_order": 3, "group_center": gc, "normal": (0.0, 0.0, 1.0), "cull_mode": "front_only", "line_width": 1.0}))

            x_i0 = max(-1.5, -0.6 + d_along - 2.0)
            x_i1 = min(0.3, -0.6 + d_along)
            y_i0 = max(-1.8, -0.3 + d_cross - 2.4)
            y_i1 = min(1.2, -0.3 + d_cross + 2.4)
            if x_i1 - x_i0 > 0.03 and y_i1 - y_i0 > 0.05:
                prims.append(("poly", [
                    rot_chip_pt(cx, cy, rot_deg, x_i0, y_i0, 6.4),
                    rot_chip_pt(cx, cy, rot_deg, x_i1, y_i0, 6.4),
                    rot_chip_pt(cx, cy, rot_deg, x_i1, y_i1, 6.4),
                    rot_chip_pt(cx, cy, rot_deg, x_i0, y_i1, 6.4),
                ], "#FFD700", "#FFF4A3", {"layer": 3, "sub_order": 4, "group_center": gc, "normal": (0.0, 0.0, 1.0), "cull_mode": "front_only", "line_width": 0.9}))

            if show_lid:
                prims.append(("poly", [
                    rot_chip_pt(cx, cy, rot_deg, -2.6, -2.7, 8.2),
                    rot_chip_pt(cx, cy, rot_deg, -0.6, -2.7, 8.2),
                    rot_chip_pt(cx, cy, rot_deg, -0.6, 2.1, 8.2),
                    rot_chip_pt(cx, cy, rot_deg, -2.6, 2.1, 8.2),
                ], "", "#FFD700", {"layer": 7, "sub_order": 1, "normal": (0.0, 0.0, 1.0), "cull_mode": "none", "line_width": 1.25}))

            hit_pt = rot_chip_pt(cx, cy, rot_deg, max(-1.5, min(0.3, -0.6 + d_along)), max(-1.8, min(1.2, -0.3 + d_cross)), 6.4)
            prims.append(("line", sun_pos, hit_pt, "#FFD700", 1.25, {"layer": 9, "sub_order": 0}))

        if show_lid:
            mask_ring = [(x, y, 8.2) for x, y in make_ring_2d(17.0, 24)]
            ce_ring = [(x, y, 12.4) for x, y in make_ring_2d(17.0, 24)]
            prims.append(("poly", mask_ring, "", "#D4A017", {"layer": 7, "sub_order": 0, "normal": (0.0, 0.0, 1.0), "cull_mode": "none", "line_width": 1.1}))
            prims.append(("poly", ce_ring, "", "#88CCEE", {"layer": 7, "sub_order": 2, "normal": (0.0, 0.0, 1.0), "cull_mode": "none", "line_width": 1.1}))

        prims.append(("line", (0, 0, 14.8), (14, 0, 14.8), "#FF2E2E", 1.6, {"layer": 8, "sub_order": 2}))
        prims.append(("line", (0, 0, 14.8), (0, 14, 14.8), "#FFD700", 1.6, {"layer": 8, "sub_order": 2}))
        prims.append(("line", (0, 0, 14.8), (0, 0, 25.0), "#FFFFFF", 1.6, {"layer": 8, "sub_order": 2}))

    # -------------------------------------------------------------------------
    # Sensor 8: 1x onsemi NOIP1SN2000A-QTI (PYTHON 2000) — Digital 2D CMOS FSS
    # -------------------------------------------------------------------------
    else:
        add_solid_box(-32, 32, -25, 25, 0, 4.5, "#141414", "#555555", layer=0)
        add_hollow_housing(-25, 25, -25, 25, 4.5, 19.6, "#181818", "#CCCCCC")
        add_solid_box(-19, 19, -19, 19, 4.5, 6.1, "#332200", "#D4A017", layer=2, group_center=(0.0, 0.0, 5.3))
        add_solid_box(11.8, 15.0, -13.5, -11.0, 6.1, 7.1, "#2E323C", "#CCCCCC", layer=2, group_center=(13.4, -12.25, 6.6))
        add_solid_box(-15.0, -13.0, -13.2, -12.0, 6.1, 6.75, "#3A2800", "#FFD700", layer=2, group_center=(-14.0, -12.6, 6.4))
        add_solid_box(11.5, 13.1, 10.5, 11.4, 6.1, 6.65, "#1C1C1C", "#AAAAAA", layer=2, group_center=(12.3, 10.95, 6.35))

        lcc_cx, lcc_cy, lcc_half = 0.155, -1.697, 9.5
        add_solid_box(lcc_cx - lcc_half, lcc_cx + lcc_half, lcc_cy - lcc_half, lcc_cy + lcc_half, 6.1, 8.48, "#1C1E26", "#D4AF37", layer=3, group_center=(lcc_cx, lcc_cy, 7.3))
        prims.append(("poly", [
            (lcc_cx - 8.4, lcc_cy - 8.4, 8.52),
            (lcc_cx + 8.4, lcc_cy - 8.4, 8.52),
            (lcc_cx + 8.4, lcc_cy + 8.4, 8.52),
            (lcc_cx - 8.4, lcc_cy + 8.4, 8.52),
        ], "#101218", "#FFD700", {"layer": 3, "sub_order": 2, "group_center": (lcc_cx, lcc_cy, 7.3), "normal": (0.0, 0.0, 1.0), "cull_mode": "front_only", "line_width": 0.9}))

        aa_hx, aa_hy = 4.608, 2.88
        prims.append(("poly", [(-aa_hx, -aa_hy, 8.56), (aa_hx, -aa_hy, 8.56), (aa_hx, aa_hy, 8.56), (-aa_hx, aa_hy, 8.56)], "#0D2245", "#4DA6FF", {"layer": 3, "sub_order": 3, "group_center": (0.0, 0.0, 8.56), "normal": (0.0, 0.0, 1.0), "cull_mode": "front_only", "line_width": 1.1}))

        H_ap = 4.0
        dx_n = H_ap * math.tan(tx)
        dy_n = H_ap * math.tan(ty)
        x_holes = (-1.45, -0.75, 0.0, 0.65, 1.4)
        y_holes = (-1.15, -0.55, 0.0, 0.65, 1.2)

        for ix, hx in enumerate(x_holes):
            for iy, hy in enumerate(y_holes):
                is_fid = (ix == 2 and iy == 2)
                sx_sp = hx + dx_n
                sy_sp = hy + dy_n
                if abs(sx_sp) <= aa_hx - 0.12 and abs(sy_sp) <= aa_hy - 0.12:
                    r_sp = 0.28 if is_fid else 0.17
                    prims.append(("poly", [
                        (sx_sp - r_sp, sy_sp - r_sp, 8.62),
                        (sx_sp + r_sp, sy_sp - r_sp, 8.62),
                        (sx_sp + r_sp, sy_sp + r_sp, 8.62),
                        (sx_sp - r_sp, sy_sp + r_sp, 8.62),
                    ], "#FFFFFF" if is_fid else "#FFD700", "#FF2E2E" if is_fid else "#FFF080", {"layer": 3, "sub_order": 4, "group_center": (sx_sp, sy_sp, 8.62), "normal": (0.0, 0.0, 1.0), "cull_mode": "front_only", "line_width": 1.15 if is_fid else 0.8}))
                if show_lid:
                    r_h = 0.24 if is_fid else 0.14
                    prims.append(("poly", [
                        (hx - r_h, hy - r_h, 12.56),
                        (hx + r_h, hy - r_h, 12.56),
                        (hx + r_h, hy + r_h, 12.56),
                        (hx - r_h, hy + r_h, 12.56),
                    ], "", "#FF2E2E" if is_fid else "#FFD700", {"layer": 7, "sub_order": 2, "normal": (0.0, 0.0, 1.0), "cull_mode": "none", "line_width": 1.2 if is_fid else 0.8}))

        if show_lid:
            mask_ring = [(x, y, 12.56) for x, y in make_ring_2d(15.0, 24)]
            ce_ring = [(x, y, 17.5) for x, y in make_ring_2d(15.0, 24)]
            prims.append(("poly", mask_ring, "", "#D4A017", {"layer": 7, "sub_order": 1, "normal": (0.0, 0.0, 1.0), "cull_mode": "none", "line_width": 1.1}))
            prims.append(("poly", ce_ring, "", "#88CCEE", {"layer": 7, "sub_order": 3, "normal": (0.0, 0.0, 1.0), "cull_mode": "none", "line_width": 1.1}))
            prims.append(("poly", [(-25, -25, 19.6), (25, -25, 19.6), (25, 25, 19.6), (-25, 25, 19.6)], "", "#EAEAEA", {"layer": 8, "sub_order": 1, "normal": (0.0, 0.0, 1.0), "cull_mode": "none", "line_width": 1.2}))

        prims.append(("line", (0, 0, 19.6), (14, 0, 19.6), "#FF2E2E", 1.6, {"layer": 8, "sub_order": 2}))
        prims.append(("line", (0, 0, 19.6), (0, 14, 19.6), "#FFD700", 1.6, {"layer": 8, "sub_order": 2}))
        prims.append(("line", (0, 0, 19.6), (0, 0, 29.0), "#FFFFFF", 1.6, {"layer": 8, "sub_order": 2}))

        for hx, hy, col in ((0.0, 0.0, "#FFFFFF"), (-1.45, -1.15, "#FFD700"), (1.4, -1.15, "#FFD700"), (1.4, 1.2, "#FFD700"), (-1.45, 1.2, "#FFD700")):
            hit_x = max(-aa_hx, min(aa_hx, hx + dx_n))
            hit_y = max(-aa_hy, min(aa_hy, hy + dy_n))
            prims.append(("line", sun_pos, (hit_x, hit_y, 8.62), col, 1.5 if col == "#FFFFFF" else 1.1, {"layer": 9, "sub_order": 0}))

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
WIRING_I18N = {
    "RU": {
        "titles": {
            0: "СХЕМА ПОДКЛЮЧЕНИЯ: 4× OPR2101 (4-ЩЕЛЕВАЯ, ЖГУТ 2×3)",
            1: "СХЕМА ПОДКЛЮЧЕНИЯ: 4× OPR2101 (6-ПИКСЕЛЬНАЯ, 28 КОНТ.)",
            2: "СХЕМА ПОДКЛЮЧЕНИЯ: 4× VEML4031 (ПИРАМИДА, 2× I²C + LCL)",
            3: "СХЕМА ПОДКЛЮЧЕНИЯ: HAMAMATSU S5980 (4-КВАДР., ЖГУТ 2×3)",
            4: "СХЕМА ПОДКЛЮЧЕНИЯ: ФД-19КК (4-КВАДР. ТО-КОРПУС, ЖГУТ 2×3)",
            5: "СХЕМА ПОДКЛЮЧЕНИЯ: TCD1254GFG (N-ЩЕЛЕВОЙ ПЗС, ЖГУТ 2×6)",
            6: "СХЕМА ПОДКЛЮЧЕНИЯ: 4× AS7331-AQF (УФ-ПИРАМИДА, 1× I²C + LCL)",
            7: "СХЕМА ПОДКЛЮЧЕНИЯ: 4× VEMD5510FX01 (4-ЩЕЛЕВАЯ V(λ), ЖГУТ 2×3)",
            8: "СХЕМА ПОДКЛЮЧЕНИЯ: NOIP1SN2000A-QTI (2D 5×5 КМОП, 40-PIN LVDS+SPI)",
        },
        "head": "ГОЛОВКА СД (ВНЕШНЯЯ)",
        "avionics": "ПРИБОРНЫЙ ОТСЕК КА (ТИУ/АЦП)",
        "shield": "ЭКРАН / SHIELD",
        "tia": "ТИУ Rf={rf} + АЦП16[{i}]",
        "vref": "Виртуальный 0 В (AGND)",
        "isrc": "Ист. тока 0.5мА + АЦП16",
        "note": "Примечание: вся активная электроника (ТИУ, АЦП, ключи LCL, изоляторы I²C) вынесена в экранированный отсек КА.",
    },
    "EN": {
        "titles": {
            0: "WIRING SCHEMATIC: 4× OPR2101 (4-SLIT DIFF, 2×3 HARNESS)",
            1: "WIRING SCHEMATIC: 4× OPR2101 (6-PIXEL CENTROID, 28-PIN)",
            2: "WIRING SCHEMATIC: 4× VEML4031 (PYRAMID, DUAL I²C + LCL)",
            3: "WIRING SCHEMATIC: HAMAMATSU S5980 (QUAD-PIN, 2×3 HARNESS)",
            4: "WIRING SCHEMATIC: FD-19KK (4-QUAD TO-CAN, 2×3 HARNESS)",
            5: "WIRING SCHEMATIC: TCD1254GFG (N-SLIT LINEAR CCD, 2×6 HARNESS)",
            6: "WIRING SCHEMATIC: 4× AS7331-AQF (UV PYRAMID, SINGLE I²C + LCL)",
            7: "WIRING SCHEMATIC: 4× VEMD5510FX01 (4-SLIT V(λ), 2×3 HARNESS)",
            8: "WIRING SCHEMATIC: NOIP1SN2000A-QTI (2D 5×5 CMOS, 40-PIN LVDS+SPI)",
        },
        "head": "EXTERNAL SENSOR HEAD",
        "avionics": "SPACECRAFT AVIONICS (TIA/ADC)",
        "shield": "SHIELDED CABLE",
        "tia": "TIA Rf={rf} + ADC16[{i}]",
        "vref": "Virtual 0V Ref (AGND)",
        "isrc": "0.5mA I-Src + ADC16[4]",
        "note": "Note: All active electronics (TIA, ADC, LCL switches, I2C isolators) are located inside the shielded S/C bay.",
    },
    "DE": {
        "titles": {
            0: "ANSCHLUSSSCHEMA: 4× OPR2101 (4-SPALT DIFF., 2×3 KABEL)",
            1: "ANSCHLUSSSCHEMA: 4× OPR2101 (6-PIXEL-SCHWERPUNKT, 28-PIN)",
            2: "ANSCHLUSSSCHEMA: 4× VEML4031 (PYRAMIDE, 2× I²C + LCL)",
            3: "ANSCHLUSSSCHEMA: HAMAMATSU S5980 (QUAD-PIN, 2×3 KABEL)",
            4: "ANSCHLUSSSCHEMA: FD-19KK (4-QUAD TO-GEHÄUSE, 2×3 KABEL)",
            5: "ANSCHLUSSSCHEMA: TCD1254GFG (N-SPALT LINEAR-CCD, 2×6 KABEL)",
            6: "ANSCHLUSSSCHEMA: 4× AS7331-AQF (UV-PYRAMIDE, 1× I²C + LCL)",
            7: "ANSCHLUSSPLAN: 4× VEMD5510FX01 (4-SCHLITZ V(λ), 2×3 KABEL)",
            8: "ANSCHLUSSPLAN: NOIP1SN2000A-QTI (2D 5×5 CMOS, 40-PIN LVDS+SPI)",
        },
        "head": "EXTERNER SENSORKOPF",
        "avionics": "RAUMFAHRZEUG-AVIONIK (TIA/ADC)",
        "shield": "GESCHIRMTES KABEL",
        "tia": "TIA Rf={rf} + ADC16[{i}]",
        "vref": "Virtuelle 0V-Ref (AGND)",
        "isrc": "0.5mA Stromq. + ADC16[4]",
        "note": "Hinweis: Alle aktiven Baugruppen (TIA, ADC, LCL-Schalter, I2C-Isolatoren) befinden sich im geschirmten Fach.",
    },
    "FR": {
        "titles": {
            0: "SCHÉMA DE CÂBLAGE : 4× OPR2101 (4 FENTES, FAISCEAU 2×3)",
            1: "SCHÉMA DE CÂBLAGE : 4× OPR2101 (CENTROÏDE 6 PX, 28 BR.)",
            2: "SCHÉMA DE CÂBLAGE : 4× VEML4031 (PYRAMIDE, 2× I²C + LCL)",
            3: "SCHÉMA DE CÂBLAGE : HAMAMATSU S5980 (QUAD-PIN, 2×3)",
            4: "SCHÉMA DE CÂBLAGE : FD-19KK (4 QUAD BOÎTIER TO, 2×3)",
            5: "SCHÉMA DE CÂBLAGE : TCD1254GFG (CCD LINÉAIRE N, 2×6)",
            6: "SCHÉMA DE CÂBLAGE : 4× AS7331-AQF (PYRAMIDE UV, 1× I²C)",
            7: "CÂBLAGE : 4× VEMD5510FX01 (4 FENTES V(λ), FAISCEAU 2×3)",
            8: "CÂBLAGE : NOIP1SN2000A-QTI (CMOS 2D 5×5, 40-BR. LVDS+SPI)",
        },
        "head": "TÊTE CAPTEUR EXTERNE",
        "avionics": "AVIONIQUE SATELLITE (TIA/CAN)",
        "shield": "CÂBLE BLINDÉ",
        "tia": "TIA Rf={rf} + CAN16[{i}]",
        "vref": "Réf. 0V virtuel (AGND)",
        "isrc": "Source 0.5mA + CAN16[4]",
        "note": "Note : toute l'électronique active (TIA, CAN, LCL, isolateurs I2C) est logée dans la baie blindée du satellite.",
    },
    "IT": {
        "titles": {
            0: "SCHEMA CABLAGGIO: 4× OPR2101 (4 FENDITURE, CAVO 2×3)",
            1: "SCHEMA CABLAGGIO: 4× OPR2101 (CENTROIDE 6 PX, 28 PIN)",
            2: "SCHEMA CABLAGGIO: 4× VEML4031 (PIRAMIDE, 2× I²C + LCL)",
            3: "SCHEMA CABLAGGIO: HAMAMATSU S5980 (QUAD-PIN, CAVO 2×3)",
            4: "SCHEMA CABLAGGIO: FD-19KK (4 QUAD TO-CAN, CAVO 2×3)",
            5: "SCHEMA CABLAGGIO: TCD1254GFG (CCD LINEARE N, CAVO 2×6)",
            6: "SCHEMA CABLAGGIO: 4× AS7331-AQF (PIRAMIDE UV, 1× I²C)",
            7: "CABLAGGIO: 4× VEMD5510FX01 (4 FENDITURE V(λ), CAVO 2×3)",
            8: "CABLAGGIO: NOIP1SN2000A-QTI (CMOS 2D 5×5, 40-PIN LVDS+SPI)",
        },
        "head": "TESTA SENSORE ESTERNA",
        "avionics": "AVIONICA SATELLITE (TIA/ADC)",
        "shield": "CAVO SCHERMATO",
        "tia": "TIA Rf={rf} + ADC16[{i}]",
        "vref": "Rif. 0V virtuale (AGND)",
        "isrc": "Sorg. 0.5mA + ADC16[4]",
        "note": "Nota: tutta l'elettronica attiva (TIA, ADC, interruttori LCL, isolatori I2C) è nel vano schermato del satellite.",
    },
    "ES": {
        "titles": {
            0: "ESQUEMA CABLEADO: 4× OPR2101 (4 RENDIJAS, MAZO 2×3)",
            1: "ESQUEMA CABLEADO: 4× OPR2101 (CENTROIDE 6 PX, 28 PIN)",
            2: "ESQUEMA CABLEADO: 4× VEML4031 (PIRÁMIDE, 2× I²C + LCL)",
            3: "ESQUEMA CABLEADO: HAMAMATSU S5980 (QUAD-PIN, MAZO 2×3)",
            4: "ESQUEMA CABLEADO: FD-19KK (4 QUAD TO-CAN, MAZO 2×3)",
            5: "ESQUEMA CABLEADO: TCD1254GFG (CCD LINEAL N, MAZO 2×6)",
            6: "ESQUEMA CABLEADO: 4× AS7331-AQF (PIRÁMIDE UV, 1× I²C)",
            7: "CABLEADO: 4× VEMD5510FX01 (4 RANURAS V(λ), ARNÉS 2×3)",
            8: "CABLEADO: NOIP1SN2000A-QTI (CMOS 2D 5×5, 40-PIN LVDS+SPI)",
        },
        "head": "CABEZAL SENSOR EXTERNO",
        "avionics": "AVIÓNICA SATÉLITE (TIA/ADC)",
        "shield": "CABLE APANTALLADO",
        "tia": "TIA Rf={rf} + ADC16[{i}]",
        "vref": "Ref. 0V virtual (AGND)",
        "isrc": "Fuente 0.5mA + ADC16[4]",
        "note": "Nota: toda la electrónica activa (TIA, ADC, llaves LCL, aisladores I2C) está en la bahía blindada del satélite.",
    },
    "HE": {
        "titles": {
            0: "סכמת חיווט: 4× OPR2101 (4 חריצים, צמה 2×3)",
            1: "סכמת חיווט: 4× OPR2101 (צנטרואיד 6 px, 28 פינים)",
            2: "סכמת חיווט: 4× VEML4031 (פירמידה, 2× I²C + LCL)",
            3: "סכמת חיווט: HAMAMATSU S5980 (QUAD-PIN, צמה 2×3)",
            4: "סכמת חיווט: FD-19KK (4 רביעים TO-CAN, צמה 2×3)",
            5: "סכמת חיווט: TCD1254GFG (CCD ליניארי N, צמה 2×6)",
            6: "סכמת חיווט: 4× AS7331-AQF (פירמידת UV, 1× I²C)",
            7: "חיווט: 4× VEMD5510FX01 (4 חריצים V(λ), צמה 2×3)",
            8: "חיווט: NOIP1SN2000A-QTI (CMOS 2D 5×5, 40-PIN LVDS+SPI)",
        },
        "head": "ראש חיישן חיצוני",
        "avionics": "אוויוניקת לוויין (TIA/ADC)",
        "shield": "כבל מסוכך",
        "tia": "TIA Rf={rf} + ADC16[{i}]",
        "vref": "ייחוס 0V וירטואלי (AGND)",
        "isrc": "מקור 0.5mA + ADC16[4]",
        "note": "הערה: כל האלקטרוניקה הפעילה (TIA, ADC, מתגי LCL, מבודדי I2C) ממוקמת בתא הלוויין המסוכך.",
    },
    "PL": {
        "titles": {
            0: "SCHEMAT POŁĄCZEŃ: 4× OPR2101 (4 SZCZELINY, WIĄZKA 2×3)",
            1: "SCHEMAT POŁĄCZEŃ: 4× OPR2101 (CENTROID 6 PX, 28 PIN)",
            2: "SCHEMAT POŁĄCZEŃ: 4× VEML4031 (PIRAMIDA, 2× I²C + LCL)",
            3: "SCHEMAT POŁĄCZEŃ: HAMAMATSU S5980 (QUAD-PIN, 2×3)",
            4: "SCHEMAT POŁĄCZEŃ: FD-19KK (4 QUAD TO-CAN, 2×3)",
            5: "SCHEMAT POŁĄCZEŃ: TCD1254GFG (LINIOWY CCD N, 2×6)",
            6: "SCHEMAT POŁĄCZEŃ: 4× AS7331-AQF (PIRAMIDA UV, 1× I²C)",
            7: "POŁĄCZENIA: 4× VEMD5510FX01 (4-SZCZEL. V(λ), 2×3)",
            8: "POŁĄCZENIA: NOIP1SN2000A-QTI (2D 5×5 CMOS, 40-PIN LVDS+SPI)",
        },
        "head": "ZEWNĘTRZNA GŁOWICA CZUJNIKA",
        "avionics": "AWIONIKA SATELITY (TIA/ADC)",
        "shield": "KABEL EKRANOWANY",
        "tia": "TIA Rf={rf} + ADC16[{i}]",
        "vref": "Wirt. ref. 0V (AGND)",
        "isrc": "Źródło 0.5mA + ADC16[4]",
        "note": "Uwaga: cała elektronika aktywna (TIA, ADC, klucze LCL, izolatory I2C) znajduje się w ekranowanym przedziale.",
    },
    "ZH": {
        "titles": {
            0: "接线图：4× OPR2101（四狭缝，2×3 线束）",
            1: "接线图：4× OPR2101（6 像素质心，28 芯）",
            2: "接线图：4× VEML4031（金字塔，2× I²C + LCL）",
            3: "接线图：HAMAMATSU S5980（四象限 PIN，2×3）",
            4: "接线图：FD-19KK（TO 封装四象限，2×3）",
            5: "接线图：TCD1254GFG（N 狭缝线阵 CCD，2×6）",
            6: "接线图：4× AS7331-AQF（紫外金字塔，1× I²C）",
            7: "接线图：4× VEMD5510FX01（四狭缝 V(λ)，2×3 线束）",
            8: "接线图：NOIP1SN2000A-QTI（2D 5×5 CMOS，40针 LVDS+SPI）",
        },
        "head": "外部光学探头",
        "avionics": "星内航电（TIA/ADC）",
        "shield": "屏蔽线缆",
        "tia": "TIA Rf={rf} + ADC16[{i}]",
        "vref": "虚地参考 0V (AGND)",
        "isrc": "0.5mA 恒流源 + ADC16[4]",
        "note": "说明：全部有源器件（TIA、ADC、LCL 开关、I2C 隔离器）均安装在航天器屏蔽电子舱内。",
    },
    "AR": {
        "titles": {
            0: "مخطط التوصيل: 4× OPR2101 (4 شقوق، ضفيرة 2×3)",
            1: "مخطط التوصيل: 4× OPR2101 (مركزي 6 بكسل، 28 سناً)",
            2: "مخطط التوصيل: 4× VEML4031 (هرم، 2× I²C + LCL)",
            3: "مخطط التوصيل: HAMAMATSU S5980 (رباعي PIN، 2×3)",
            4: "مخطط التوصيل: FD-19KK (رباعي TO-CAN، 2×3)",
            5: "مخطط التوصيل: TCD1254GFG (CCD خطي N، 2×6)",
            6: "مخطط التوصيل: 4× AS7331-AQF (هرم UV، 1× I²C)",
            7: "التوصيل: 4× VEMD5510FX01 (4 شقوق V(λ)، كابل 2×3)",
            8: "التوصيل: NOIP1SN2000A-QTI (CMOS 2D 5×5، 40-PIN LVDS+SPI)",
        },
        "head": "رأس المستشعر الخارجي",
        "avionics": "إلكترونيات القمر (TIA/ADC)",
        "shield": "كابل محمي",
        "tia": "TIA Rf={rf} + ADC16[{i}]",
        "vref": "مرجع 0V افتراضي (AGND)",
        "isrc": "مصدر 0.5mA + ADC16[4]",
        "note": "ملاحظة: جميع الإلكترونيات النشطة (TIA وADC ومفاتيح LCL وعوازل I2C) موجودة داخل حجرة القمر المحمية.",
    },
    "FA": {
        "titles": {
            0: "شماتیک سیم‌کشی: 4× OPR2101 (۴ شکاف، دسته 2×3)",
            1: "شماتیک سیم‌کشی: 4× OPR2101 (مرکز جرم 6 px، ۲۸ پین)",
            2: "شماتیک سیم‌کشی: 4× VEML4031 (هرم، 2× I²C + LCL)",
            3: "شماتیک سیم‌کشی: HAMAMATSU S5980 (چهارربع PIN، 2×3)",
            4: "شماتیک سیم‌کشی: FD-19KK (چهارربع TO-CAN، 2×3)",
            5: "شماتیک سیم‌کشی: TCD1254GFG (CCD خطی N، 2×6)",
            6: "شماتیک سیم‌کشی: 4× AS7331-AQF (هرم UV، 1× I²C)",
            7: "سیم‌کشی: 4× VEMD5510FX01 (۴ شکاف V(λ)، کابل 2×3)",
            8: "سیم‌کشی: NOIP1SN2000A-QTI (CMOS 2D 5×5، 40-PIN LVDS+SPI)",
        },
        "head": "هد حسگر خارجی",
        "avionics": "اویونیک ماهواره (TIA/ADC)",
        "shield": "کابل شیلددار",
        "tia": "TIA Rf={rf} + ADC16[{i}]",
        "vref": "مرجع 0V مجازی (AGND)",
        "isrc": "منبع 0.5mA + ADC16[4]",
        "note": "نکته: تمام الکترونیک فعال (TIA، ADC، کلیدهای LCL و ایزولاتورهای I2C) داخل محفظه شیلدشده ماهواره قرار دارد.",
    },
}


def draw_wiring_schematic(draw_api, sensor_idx, lang, w, h, theme="dark"):
    """
    Draw themed electrical wiring & conditioning schematic using an abstract
    drawing adapter `draw_api` (supports both tk.Canvas and VectorUnicodePDF).
    PDF export calls with default theme='dark' to keep pure-black pages.
    """
    is_ru = (lang == "RU")
    wi = WIRING_I18N.get(lang, WIRING_I18N["EN"])
    wp = WIRING_THEMES.get(theme, WIRING_THEMES["dark"])
    c_outer = wp["outer"]
    c_block = wp["block"]
    c_box = wp["box"]
    c_box_red = wp["box_red"]
    c_box_neu = wp["box_neu"]
    c_box_amb = wp["box_amb"]
    c_pin_bg = wp["pin_bg"]
    c_av_bg = wp["av_bg"]
    c_av_red = wp["av_red"]
    c_txt = wp["txt"]
    c_dim = wp["dim"]
    c_gold = wp["gold"]
    c_red = wp["red"]
    c_red_ln = wp["red_ln"]
    c_wire_w = wp["wire_w"]
    c_violet = wp["violet"]

    draw_api.clear()
    draw_api.rect(4, 4, w - 8, h - 8, fill=c_outer, stroke=c_gold, lw=1.5)

    draw_api.text(14, 18, wi["titles"][sensor_idx], color=c_gold, size=10, bold=True)
    draw_api.line(12, 34, w - 12, 34, color=c_red_ln, lw=1.2)

    lx0, ly0, lw, lh = 16, 48, int(w * 0.43), h - 92
    draw_api.rect(lx0, ly0, lw, lh, fill=c_block, stroke=c_wire_w, lw=1.3)
    draw_api.text(lx0 + 8, ly0 + 14, wi["head"], color=c_gold, size=9, bold=True)

    rx0, ry0, rw, rh = int(w * 0.56), 48, int(w * 0.41), h - 92
    draw_api.rect(rx0, ry0, rw, rh, fill=c_block, stroke=c_gold, lw=1.3)
    draw_api.text(rx0 + 8, ry0 + 14, wi["avionics"], color=c_gold, size=9, bold=True)

    mx = int(w * 0.495)
    draw_api.line(mx, ly0 + 20, mx, ly0 + lh - 10, color=c_red, lw=1.0, dashed=True)
    draw_api.text(mx - 22, ly0 + lh + 12, wi["shield"], color=c_red, size=8, bold=False)

    if sensor_idx in (0, 3, 4, 7):
        if sensor_idx == 0:
            ch_names = ["OPR1 (X+, 6×PIN)", "OPR2 (X-, 6×PIN)", "OPR3 (Y+, 6×PIN)", "OPR4 (Y-, 6×PIN)", "COM (VR = 0 V)", "Pt1000 (0805)"]
            pin_labels = ["P1: X+", "P2: X-", "P3: Y+", "P4: Y-", "P5: COM", "P6: PT"]
            rf_ru, rf_en = "3.3к", "3.3k"
        elif sensor_idx == 3:
            ch_names = ["Quad A (-X,+Y)", "Quad B (+X,+Y)", "Quad C (+X,-Y)", "Quad D (-X,-Y)", "Cathode (VR=0 V)", "Pt1000 (0805)"]
            pin_labels = ["P1: QA", "P2: QB", "P3: QC", "P4: QD", "P5: COM", "P6: PT"]
            rf_ru, rf_en = "3.3к", "3.3k"
        elif sensor_idx == 7:
            ch_names = [
                "VEMD1 (+X, V(λ) 540нм)",
                "VEMD2 (-X, V(λ) 540нм)",
                "VEMD3 (+Y, V(λ) 540нм)",
                "VEMD4 (-Y, V(λ) 540нм)",
                "Общ. катод (QFN Pad, 0В)",
                "Pt1000 (0805, ≤+110°C)",
            ] if is_ru else [
                "VEMD1 (+X, V(λ) 540nm)",
                "VEMD2 (-X, V(λ) 540nm)",
                "VEMD3 (+Y, V(λ) 540nm)",
                "VEMD4 (-Y, V(λ) 540nm)",
                "Common Cathode (QFN, 0V)",
                "Pt1000 (0805, ≤+110°C)",
            ]
            pin_labels = ["P1: X+", "P2: X-", "P3: Y+", "P4: Y-", "P5: COM", "P6: PT"]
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
                lbl_rx = wi["tia"].format(rf=(rf_ru if is_ru else rf_en), i=i)
                draw_api.text(rx0 + 16, yy, lbl_rx, color=c_txt, size=8, bold=False)
            elif i == 4:
                draw_api.rect(rx0 + 10, yy - 13, rw - 20, 26, fill=c_av_bg, stroke=c_wire_w, lw=1.1)
                draw_api.text(rx0 + 16, yy, wi["vref"], color=c_txt, size=8, bold=False)
            else:
                draw_api.rect(rx0 + 10, yy - 13, rw - 20, 26, fill=c_av_red, stroke=c_red, lw=1.1)
                draw_api.text(rx0 + 16, yy, wi["isrc"], color=c_gold, size=8, bold=False)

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

    elif sensor_idx == 6:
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

    else:
        rows = (
            [
                ("LVDS DOUT[7:0] P/N", "8/4/2/1× 720 Мбит/с (100 Ом)", "ПЛИС КА LVDS RX (CoG 25 пятен)", c_violet),
                ("LVDS CLK_OUT & SYNC", "360 МГц DDR + CRC-10", "Синхронизация кадра 1920×1200", c_violet),
                ("4-провод. SPI + 72 МГц", "SCK/MOSI/MISO/SS_N + PLL", "Конфиг. ROI / AEC / Tsensor", c_gold),
                ("Триггеры + R_IBIAS 47к", "RST_N, TRIG[2:0], MON[1:0]", "Глобальный затвор (180–230 к/с)", c_wire_w),
                ("3 линии питания (LCL)", "1.8В → 3.3В → 3.3В_PIX (>10мкс)", "3× LCL (SEL) | 0.37–1.45 Вт", c_red),
                ("Pt1000 (0805) + Tsensor", "Контроль T_J ≤ +85°C", "I²C АЦП ADS122C04 (0x40)", c_gold),
            ]
            if is_ru
            else [
                ("LVDS DOUT[7:0] P/N", "8/4/2/1× 720 Mbps (100 Ω)", "S/C FPGA LVDS RX (25-Spot CoG)", c_violet),
                ("LVDS CLK_OUT & SYNC", "360 MHz DDR + CRC-10", "Frame Sync 1920×1200 (10-bit)", c_violet),
                ("4-Wire SPI + 72 MHz Osc", "SCK/MOSI/MISO/SS_N + PLL", "ROI / AEC / On-chip Tsensor", c_gold),
                ("Triggers + R_IBIAS 47kΩ", "RST_N, TRIG[2:0], MON[1:0]", "Global Shutter (180–230 fps)", c_wire_w),
                ("Sequenced 3-Rail LCL", "1.8V → 3.3V → 3.3V_PIX (>10µs)", "3× LCL (SEL) | 0.37–1.45 W", c_red),
                ("Pt1000 (0805) + Tsensor", "Guard T_J ≤ +85°C", "I²C ADC ADS122C04 (0x40)", c_gold),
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

    draw_api.text(14, h - 22, wi["note"], color=c_dim, size=8, bold=False)


# =============================================================================
# FULL ELECTRICAL CIRCUIT SCHEMATIC (E3) GENERATOR (OPA388 + ADS124S08 / ADS122C04)
# =============================================================================
SCHEMATIC_I18N = {
    "RU": {
        "as_title": "ПРИНЦИПИАЛЬНАЯ СХЕМА (Э3): 4× AS7331-AQF (ЕДИНАЯ I²C 0x74..0x77) + ADS122C04 (Pt1000)",
        "as_sub": "Питание +3.3 В | 1 шина I²C без мультиплексора (0x74..0x77) + 4× LCL + REXT 3.3 МОм | 24-бит I²C АЦП ADS122C04 (Pt1000)",
        "as_notes": [
            "1. 4× ams OSRAM AS7331-AQF на одной шине I²C (0x74 +X, 0x75 +Y, 0x76 -X, 0x77 -Y) через пины A1/A0 — мультиплексор не нужен.",
            "2. Каждый датчик имеет опорный резистор REXT = 3.3 МОм (1%), 2× 100 нФ (VDDA/VDDD) и отдельный ключ LCL (10 мА, 200 мс) от SEL.",
            "3. Окна из синтетического УФ-кварца КУ-1/JGS1 (БЕЗ церия!) пропускают UVC 240–280 нм, обнуляя ошибку альбедо Земли на НОО.",
            "4. Pt1000 (0805) на вершине пирамиды оцифровывается логометрически по I²C АЦП TI ADS122C04 (0x40): IDAC1 (250 мкА) -> R_REF (2.49 кОм).",
        ],
        "veml_title": "ПРИНЦИПИАЛЬНАЯ СХЕМА (Э3): 4× VEML4031 (I²C) + АЦП ADS122C04 (I²C) ДЛЯ Pt1000",
        "veml_sub": "Питание +3.3 В | 2 шины I²C (0x29 / 0x10) с изоляцией + 4× ключа LCL | 24-бит I²C АЦП ADS122C04 + IDAC1 для Pt1000",
        "veml_notes": [
            "1. Две раздельные шины I²C (I²C_X и I²C_Y) исключают конфликт адресов 0x29 / 0x10 и обеспечивают резервирование осей.",
            "2. Четыре ключа LCL (10 мА, 200 мс) отключают и перезапускают любой датчик при защёлкивании (SEL) на НОО.",
            "3. Резисторы 220 Ом и изоляторы ISO1540 защищают МК КА от ЭСР; подтяжка 2.2 кОм к +3.3 В.",
            "4. Pt1000 (0805) оцифровывается логометрически по I²C АЦП TI ADS122C04 (0x40): IDAC1 (250 мкА) -> R_REF (2.49 кОм) -> Pt1000.",
        ],
        "tags": {
            0: "4× OPR2101 (4-ЩЕЛЕВАЯ)",
            1: "4× OPR2101 (6-ПИКС. + MUX 16:4)",
            3: "HAMAMATSU S5980 (4-КВАДР.)",
            4: "ФД-19КК гр. А/Б (ТО-КОРПУС)",
            5: "TCD1254GFG (N-ЩЕЛЕВОЙ ПЗС)",
            7: "4× VEMD5510FX01 (V(λ) 4-ЩЕЛЕВОЙ)",
        },
        "ccd_title": "ПРИНЦИПИАЛЬНАЯ СХЕМА (Э3): {tag} + OPA388/OPA350 + {adc}",
        "ccd_sub": "Питание +3.3 В | TCD1254GFG (2500 пикс., SH/ICG/fM) + OPA350 буфер + OPA388 ФНЧ | {chip} + Pt1000 + Подогрев 22 Ом",
        "ccd_notes_base": [
            "1. Выход ПЗС OS (темновой ~2.3 В, насыщение ~1.0 В) буферизуется OPA350 и нормируется каскадом OPA388 с активным ФНЧ.",
            "2. Тактовые сигналы SH, ICG, fM (2 МГц, 3.3 В КМОП) формируются таймерами МК КА через буфер 74HC04 и демпферы 33 Ом.",
            "3. Тепловой контур TCD1254GFG (-25..+60°C): Pt1000 (R_REF 2.49 кОм, IDAC1 250 мкА) + теневой подогреватель 1206 (22 Ом).",
        ],
        "ccd_note_spi": "4. Режим SPI: TI ADS124S08 (24-бит, SPI CRC-8) оцифровывает видео-отсчёты ПЗС (AIN0/1), VMID и канал Pt1000.",
        "ccd_note_i2c": "4. Режим I²C: 2× TI ADS122C04 (I²C 1 МГц, CRC-16) — U3A (0x40) видео-тракт и ШИМ-монитор, U3B (0x41) — VMID и Pt1000.",
        "ana_title": "ПРИНЦИПИАЛЬНАЯ СХЕМА (Э3): {tag} + OPA388 (ТИУ/ФНЧ) + {adc}",
        "ana_sub": "Питание +3.3 В | Фотогальванический режим VR = 0 В (VMID = 1.650 В) | ТИУ + ФНЧ на OPA388 | {chip} + IDAC для Pt1000",
        "ana_notes_base": [
            "1. Фотогальванический режим VR = 0 В: буфер U2 (OPA388) задаёт VMID = +1.650 В — совместим с общим катодом и общим анодом.",
            "2. ТИУ (U1A..D OPA388, Rf=1.00k 0.1%, Cf=10nF, 15.9 кГц) + активный ФНЧ 2-го пор. на OPA388 (U4A..D, 1.0k/47nF, 3.4 кГц), защита BAV199.",
            "3. Логометрический канал Pt1000 (R_REF=2.49k 0.05%, IDAC1=250 мкА, <93 мкВт) включается импульсно (1–5 Гц) без наводок.",
        ],
        "ana_note_spi": "4. Режим SPI: TI ADS124S08 (24-бит, 12 кан., PGA 1–128×, ИОН 2.500 В, CRC-8) оцифровывает CH1..4, Pt1000 и управляет MUX (GPIO0..3).",
        "ana_note_i2c": "4. Режим I²C: 2× TI ADS122C04 (24-бит, I²C 1 МГц, CRC-16) — U3A (0x40) оцифровывает CH1..4, U3B (0x41) — VMID, Pt1000 и AVDD/2.",
        "d_head_as": "1. ГОЛОВКА СД (4× AS7331-AQF)",
        "d_head_veml": "1. ГОЛОВКА СД (4× VEML4031)",
        "d_iso_as": "2. ЕДИНАЯ ШИНА I²C И 4× LCL (SEL)",
        "d_iso_veml": "2. ИЗОЛЯЦИЯ I²C И 4× LCL (SEL)",
        "d_pt": "3. ТРАКТ Pt1000 (HIGH-SIDE R_REF)",
        "d_adc": "4. I²C АЦП U3 — TI ADS122C04",
        "d_mcu": "5. МК КА (БОРТ)",
        "d_pwr": "6. ПИТАНИЕ +3.3 В",
        "d_notes_as": "ИНЖЕНЕРНЫЕ ПРИМЕЧАНИЯ (4× AS7331-AQF + I²C АЦП ADS122C04):",
        "d_notes_veml": "ИНЖЕНЕРНЫЕ ПРИМЕЧАНИЯ (VEML4031 + I²C АЦП ADS122C04):",
        "a_head": "1. ГОЛОВКА СД (ВНЕШН.)",
        "a_com": "COM (Катод / Анод)",
        "a_tia": "2. ЗАЩИТА (BAV199), 4× ТИУ И ФНЧ (OPA388)",
        "a_vmid": "3. ОПОРА ВИРТУАЛЬНОГО НУЛЯ VMID = 1.650 В (U2 OPA388)",
        "a_pt": "4. ЛОГОМЕТРИЧЕСКИЙ КАНАЛ Pt1000 (HIGH-SIDE R_REF)",
        "a_adc_spi": "5. 24-БИТ АЦП U3 — TI ADS124S08",
        "a_adc_i2c": "5. АЦП I²C — 2× TI ADS122C04",
        "a_mcu": "6. МК КА (БОРТ)",
        "a_pwr": "7. ПИТАНИЕ И LCL",
        "a_sel": "SEL (5 лет)",
        "a_notes": "КЛЮЧЕВЫЕ ПРИНЦИПЫ ПРИНЦИПИАЛЬНОЙ СХЕМЫ (OPA388 + АЦП + Pt1000):",
        "noip_title": "ПРИНЦИПИАЛЬНАЯ СХЕМА (Э3): NOIP1SN2000A-QTI (2.3 МП КМОП) + ПЛИС (LVDS/SPI) + LCL",
        "noip_sub": "Секвенсор питания 1.8В → 3.3В → PIX (>10 мкс) | 8/4/2/1× LVDS 720 Мбит/с + SPI ≤10 МГц | 72 МГц + R_IBIAS 47 кОм | ADS122C04 (Pt1000)",
        "noip_notes": [
            "1. КМОП-матрица onsemi PYTHON 2000 (NOIP1SN2000A-QTI, 1920×1200, 4.8 мкм, LCC-84) за маской 5×5 апертур (Ø80/110 мкм, H_ap=4.00 мм) даёт точность ~2.48″.",
            "2. Жёсткая последовательность включения LCL: vdd_18 (1.8 В) → пауза >10 мкс → vdd_33 (3.3 В) → пауза >10 мкс → vdd_pix (3.3 В); отключение — в обратном порядке.",
            "3. Выход 8/4/2/1× LVDS (720 Мбит/с, терм. 100 Ом) + CLK + SYNC → ПЛИС КА; конфигурация и 16 ROI по 4-пров. SPI ≤10 МГц; опорный генератор 72 МГц, R_IBIAS = 47 кОм.",
            "4. Потребление 0.37–1.45 Вт (дежурн. 50 мВт), T_J = −40…+85 °C: встроенный термодатчик (0.75 °C/LSB) + логометрический Pt1000 через TI ADS122C04 (0x40).",
        ],
        "d_head_noip": "1. ГОЛОВКА СД (NOIP1SN2000A)",
        "d_lvds_bus": "2. LVDS (100 Ом) + SPI ≤10 МГц + 72 МГц",
        "d_seq_lcl": "3. СЕКВЕНСОР ПИТАНИЯ И LCL (SEL)",
        "d_fpga": "ПЛИС / БЦВМ",
        "d_notes_noip": "ИНЖЕНЕРНЫЕ ПРИМЕЧАНИЯ (NOIP1SN2000A-QTI 2.3 МП КМОП + LVDS + СЕКВЕНСОР LCL):",
    },
    "EN": {
        "as_title": "ELECTRICAL SCHEMATIC (E3): 4× AS7331-AQF (SINGLE I²C 0x74..0x77) + ADS122C04 (Pt1000)",
        "as_sub": "Supply +3.3 V | Single Zero-MUX I²C Bus (0x74..0x77) + 4× LCL + REXT 3.3 MΩ | 24-bit I²C ADC ADS122C04 (Pt1000)",
        "as_notes": [
            "1. All 4× ams OSRAM AS7331-AQF share a single I²C bus (0x74 +X, 0x75 +Y, 0x76 -X, 0x77 -Y) via A1/A0 pins — zero I²C MUX needed.",
            "2. Each sensor uses REXT = 3.3 MOhm (1%), dual 100 nF decoupling (VDDA/VDDD), and an individual LCL switch (10 mA, 200 ms).",
            "3. Synthetic UV fused silica windows (KU-1 / JGS1, NO Cerium!) transmit UVC 240–280 nm for zero LEO Earth albedo error.",
            "4. Top-hub Pt1000 (0805) is digitized ratiometrically by I²C ADC TI ADS122C04 (0x40): IDAC1 (250 uA) -> R_REF (2.49 kOhm).",
        ],
        "veml_title": "ELECTRICAL SCHEMATIC (E3): 4× VEML4031 (I²C) + ADS122C04 (I²C ADC) FOR Pt1000",
        "veml_sub": "Supply +3.3 V | Dual Isolated I²C Buses (0x29 / 0x10) + 4× LCL Switches | 24-bit I²C ADC ADS122C04 + IDAC1 for Pt1000",
        "veml_notes": [
            "1. Dual isolated I²C buses (I²C_X & I²C_Y) avoid 0x29 / 0x10 address collision and isolate single-axis faults.",
            "2. Four per-sensor LCL switches (10 mA, 200 ms) protect every VEML4031 rail against LEO heavy-ion SEL.",
            "3. Series 220 Ohm ESD resistors and ISO1540 isolators protect the S/C MCU; 2.2 kOhm pull-ups to +3.3 V.",
            "4. Base Pt1000 (0805) is digitized ratiometrically via I²C ADC TI ADS122C04 (0x40): IDAC1 (250 uA) -> R_REF (2.49k) -> Pt1000.",
        ],
        "tags": {
            0: "4× OPR2101 (4-SLIT DIFF)",
            1: "4× OPR2101 (6-PIXEL + MUX 16:4)",
            3: "HAMAMATSU S5980 (QUAD-PIN)",
            4: "FD-19KK gr. A/B (TO-CAN)",
            5: "TCD1254GFG (N-SLIT LINEAR CCD)",
            7: "4× VEMD5510FX01 (V(λ) 4-SLIT)",
        },
        "ccd_title": "ELECTRICAL SCHEMATIC (E3): {tag} + OPA388/OPA350 + {adc}",
        "ccd_sub": "Supply +3.3 V | TCD1254GFG (2500 px, SH/ICG/fM) + OPA350 Buffer + OPA388 LPF | {chip} + Pt1000 + 22 Ω Heater",
        "ccd_notes_base": [
            "1. TCD1254GFG OS video (~2.3 V dark, ~1.0 V saturation) is buffered by OPA350 and conditioned by OPA388 + Active LPF.",
            "2. CMOS 3.3 V clocks SH, ICG, fM (2 MHz) are driven from S/C MCU timers via 74HC04 buffers and 33 Ohm damping resistors.",
            "3. Thermal guard (-25..+60 deg C): Pt1000 (R_REF 2.49 kOhm, IDAC1 250 uA) + 1206 22 Ohm shadow micro-heater.",
        ],
        "ccd_note_spi": "4. SPI mode: TI ADS124S08 (24-bit, SPI CRC-8) digitizes conditioned CCD video/dark reference, VMID and Pt1000.",
        "ccd_note_i2c": "4. I²C mode: 2x TI ADS122C04 (I²C 1 MHz, CRC-16) — U3A (0x40) CCD video channels, U3B (0x41) VMID & Pt1000.",
        "ana_title": "ELECTRICAL SCHEMATIC (E3): {tag} + OPA388 (TIA/LPF) + {adc}",
        "ana_sub": "Supply +3.3 V | Photovoltaic Mode VR = 0 V (VMID = 1.650 V) | TIA + Active LPF on OPA388 | {chip} + IDAC for Pt1000",
        "ana_notes_base": [
            "1. Photovoltaic mode VR = 0 V: U2 (OPA388) holds VMID = +1.650 V — compatible with common-cathode and common-anode photodiodes.",
            "2. Zero-drift TIA (U1A..D OPA388, Rf=1.00k 0.1%, Cf=10nF, 15.9 kHz) + 2nd-order Active LPF on OPA388 (U4A..D, 1.0k/47nF, 3.4 kHz), BAV199 ESD.",
            "3. Ratiometric Pt1000 (R_REF=2.49k 0.05%, IDAC1=250 uA, <93 uW) pulses at 1-5 Hz between photodiode reads for zero crosstalk.",
        ],
        "ana_note_spi": "4. SPI mode: TI ADS124S08 (24-bit, 12-ch, PGA 1-128x, 2.500 V ref, CRC-8) digitizes CH1..4, Pt1000 and drives optional MUX (GPIO0..3).",
        "ana_note_i2c": "4. I²C mode: 2x TI ADS122C04 (24-bit, I²C 1 MHz, CRC-16) — U3A (0x40) digitizes CH1..4, U3B (0x41) digitizes VMID, Pt1000 & AVDD/2.",
        "d_head_as": "1. SENSOR HEAD (4× AS7331-AQF)",
        "d_head_veml": "1. SENSOR HEAD (4× VEML4031)",
        "d_iso_as": "2. SINGLE I²C ISOLATOR & 4× LCL (SEL)",
        "d_iso_veml": "2. I²C ISOLATORS & 4× LCL (SEL)",
        "d_pt": "3. Pt1000 RATIOMETRIC FRONT-END",
        "d_adc": "4. I²C ADC U3 — TI ADS122C04",
        "d_mcu": "5. S/C MCU",
        "d_pwr": "6. POWER +3.3 V",
        "d_notes_as": "ENGINEERING NOTES (4× AS7331-AQF + I²C ADC ADS122C04):",
        "d_notes_veml": "ENGINEERING NOTES (VEML4031 + I²C ADC ADS122C04):",
        "a_head": "1. EXTERNAL HEAD",
        "a_com": "COM (Cathode/Anode)",
        "a_tia": "2. ESD (BAV199), 4× TIA & ACTIVE LPF (OPA388)",
        "a_vmid": "3. VIRTUAL GROUND VMID = 1.650 V (U2 OPA388)",
        "a_pt": "4. RATIOMETRIC Pt1000 CHANNEL (HIGH-SIDE R_REF)",
        "a_adc_spi": "5. 24-BIT ADC U3 — TI ADS124S08",
        "a_adc_i2c": "5. I²C ADCs — 2× TI ADS122C04",
        "a_mcu": "6. S/C MCU",
        "a_pwr": "7. POWER & LCL",
        "a_sel": "SEL (5 yr)",
        "a_notes": "KEY CIRCUIT DESIGN PRINCIPLES (OPA388 + ADC + Pt1000):",
        "noip_title": "ELECTRICAL SCHEMATIC (E3): NOIP1SN2000A-QTI (2.3MP CMOS) + FPGA (LVDS/SPI) + SEQ LCL",
        "noip_sub": "Sequenced Rails 1.8V → 3.3V → PIX (>10 µs) | 8/4/2/1× LVDS 720 Mbps + SPI ≤10 MHz | 72 MHz Osc + R_IBIAS 47 kΩ | ADS122C04 (Pt1000)",
        "noip_notes": [
            "1. onsemi PYTHON 2000 (NOIP1SN2000A-QTI, 1920×1200, 4.8 µm, LCC-84) behind a 5×5 coded pinhole mask (Ø80/110 µm, H_ap=4.00 mm) yields ~2.48″ (1σ).",
            "2. Strict sequenced LCL power-up: vdd_18 (1.8 V) → >10 µs → vdd_33 (3.3 V) → >10 µs → vdd_pix (3.3 V); reverse sequence on power-down.",
            "3. 8/4/2/1× LVDS data (720 Mbps DDR, 100 Ω term) + CLK + SYNC → S/C FPGA; 4-wire SPI ≤10 MHz for 16 ROIs/AEC; 72 MHz osc + R_IBIAS = 47 kΩ.",
            "4. Power 0.37–1.45 W (50 mW standby), T_J = −40…+85 °C: on-chip Tsensor (0.75 °C/LSB) + ratiometric Pt1000 via TI ADS122C04 (0x40).",
        ],
        "d_head_noip": "1. SENSOR HEAD (NOIP1SN2000A)",
        "d_lvds_bus": "2. LVDS (100 Ω) + SPI ≤10 MHz + 72 MHz",
        "d_seq_lcl": "3. SEQUENCED POWER & LCL (SEL)",
        "d_fpga": "S/C FPGA",
        "d_notes_noip": "ENGINEERING DESIGN NOTES (NOIP1SN2000A-QTI 2.3MP CMOS + LVDS + SEQ LCL):",
    },
    "DE": {
        "as_title": "SCHALTPLAN (E3): 4× AS7331-AQF (EINZEL-I²C 0x74..0x77) + ADS122C04 (Pt1000)",
        "as_sub": "Versorgung +3.3 V | Ein I²C-Bus ohne MUX (0x74..0x77) + 4× LCL + REXT 3.3 MΩ | 24-Bit-I²C-ADC ADS122C04 (Pt1000)",
        "as_notes": [
            "1. Alle 4× ams OSRAM AS7331-AQF teilen einen I²C-Bus (0x74 +X, 0x75 +Y, 0x76 -X, 0x77 -Y) über A1/A0 — kein I²C-MUX nötig.",
            "2. Jeder Sensor besitzt REXT = 3.3 MΩ (1%), 2× 100 nF Entkopplung (VDDA/VDDD) und einen LCL-Schalter (10 mA, 200 ms).",
            "3. Synthetisches UV-Quarzglas KU-1/JGS1 (OHNE Cer!) transmittiert UVC 240–280 nm ohne LEO-Erdalbedo-Fehler.",
            "4. Pt1000 (0805) an der Spitze wird ratiometrisch per I²C-ADC TI ADS122C04 (0x40) erfasst: IDAC1 (250 µA) -> R_REF (2.49 kΩ).",
        ],
        "veml_title": "SCHALTPLAN (E3): 4× VEML4031 (I²C) + ADS122C04 (I²C-ADC) FÜR Pt1000",
        "veml_sub": "Versorgung +3.3 V | 2 isolierte I²C-Busse (0x29 / 0x10) + 4× LCL-Schalter | 24-Bit-I²C-ADC ADS122C04 + IDAC1 für Pt1000",
        "veml_notes": [
            "1. Zwei isolierte I²C-Busse (I²C_X & I²C_Y) vermeiden 0x29 / 0x10 Adresskonflikte und sichern Achsenredundanz.",
            "2. Vier LCL-Schalter (10 mA, 200 ms) schützen jeden VEML4031-Pfad vor Schwerionen-Latch-up (SEL) im LEO.",
            "3. 220-Ω-ESD-Serienwiderstände und ISO1540-Isolatoren schützen den Bord-MCU; 2.2-kΩ-Pull-ups an +3.3 V.",
            "4. Basis-Pt1000 (0805) wird ratiometrisch über TI ADS122C04 (0x40) digitalisiert: IDAC1 (250 µA) -> R_REF (2.49k) -> Pt1000.",
        ],
        "tags": {
            0: "4× OPR2101 (4-SPALT DIFF.)",
            1: "4× OPR2101 (6-PIXEL + MUX 16:4)",
            3: "HAMAMATSU S5980 (QUAD-PIN)",
            4: "FD-19KK Gr. A/B (TO-GEHÄUSE)",
            5: "TCD1254GFG (N-SPALT LINEAR-CCD)",
            7: "4× VEMD5510FX01 (V(λ) 4-SCHLITZ)",
        },
        "ccd_title": "SCHALTPLAN (E3): {tag} + OPA388/OPA350 + {adc}",
        "ccd_sub": "Versorgung +3.3 V | TCD1254GFG (2500 px, SH/ICG/fM) + OPA350-Puffer + OPA388-TP | {chip} + Pt1000 + 22-Ω-Heizer",
        "ccd_notes_base": [
            "1. TCD1254GFG OS-Video (~2.3 V dunkel, ~1.0 V Sättigung) wird durch OPA350 gepuffert und per OPA388 + Aktiv-TP konditioniert.",
            "2. 3.3-V-CMOS-Takte SH, ICG, fM (2 MHz) kommen von Bord-MCU-Timern über 74HC04-Treiber und 33-Ω-Dämpfungswiderstände.",
            "3. Thermoschutz (-25..+60 °C): Pt1000 (R_REF 2.49 kΩ, IDAC1 250 µA) + 1206-Schatten-Mikroheizer (22 Ω).",
        ],
        "ccd_note_spi": "4. SPI-Modus: TI ADS124S08 (24-Bit, SPI CRC-8) digitalisiert CCD-Video/Dunkelreferenz, VMID und Pt1000.",
        "ccd_note_i2c": "4. I²C-Modus: 2× TI ADS122C04 (I²C 1 MHz, CRC-16) — U3A (0x40) CCD-Videokanäle, U3B (0x41) VMID & Pt1000.",
        "ana_title": "SCHALTPLAN (E3): {tag} + OPA388 (TIA/TP) + {adc}",
        "ana_sub": "Versorgung +3.3 V | Fotovoltaikbetrieb VR = 0 V (VMID = 1.650 V) | TIA + Aktiv-TP auf OPA388 | {chip} + IDAC für Pt1000",
        "ana_notes_base": [
            "1. Fotovoltaikbetrieb VR = 0 V: U2 (OPA388) hält VMID = +1.650 V — kompatibel mit gemeinsamer Kathode und Anode.",
            "2. Zero-Drift-TIA (U1A..D OPA388, Rf=1.00k 0.1%, Cf=10nF, 15.9 kHz) + Aktiv-TP 2. Ord. (U4A..D OPA388, 3.4 kHz), BAV199 ESD.",
            "3. Ratiometrischer Pt1000 (R_REF=2.49k 0.05%, IDAC1=250 µA, <93 µW) pulst mit 1–5 Hz ohne Übersprechen.",
        ],
        "ana_note_spi": "4. SPI-Modus: TI ADS124S08 (24-Bit, 12 Kan., PGA 1–128×, 2.500 V Ref, CRC-8) misst CH1..4, Pt1000 und steuert MUX (GPIO0..3).",
        "ana_note_i2c": "4. I²C-Modus: 2× TI ADS122C04 (24-Bit, I²C 1 MHz, CRC-16) — U3A (0x40) misst CH1..4, U3B (0x41) misst VMID, Pt1000 & AVDD/2.",
        "d_head_as": "1. SENSORKOPF (4× AS7331-AQF)",
        "d_head_veml": "1. SENSORKOPF (4× VEML4031)",
        "d_iso_as": "2. EINZEL-I²C-ISOLATOR & 4× LCL (SEL)",
        "d_iso_veml": "2. I²C-ISOLATOREN & 4× LCL (SEL)",
        "d_pt": "3. Pt1000 RATIOMETRISCHES FRONT-END",
        "d_adc": "4. I²C-ADC U3 — TI ADS122C04",
        "d_mcu": "5. BORD-MCU",
        "d_pwr": "6. VERSORGUNG +3.3 V",
        "d_notes_as": "INGENIEURHINWEISE (4× AS7331-AQF + I²C-ADC ADS122C04):",
        "d_notes_veml": "INGENIEURHINWEISE (VEML4031 + I²C-ADC ADS122C04):",
        "a_head": "1. SENSORKOPF (EXT.)",
        "a_com": "COM (Kathode/Anode)",
        "a_tia": "2. ESD (BAV199), 4× TIA & AKTIV-TP (OPA388)",
        "a_vmid": "3. VIRTUELLE MASSE VMID = 1.650 V (U2 OPA388)",
        "a_pt": "4. RATIOMETRISCHER Pt1000-KANAL (HIGH-SIDE R_REF)",
        "a_adc_spi": "5. 24-BIT-ADC U3 — TI ADS124S08",
        "a_adc_i2c": "5. I²C-ADCs — 2× TI ADS122C04",
        "a_mcu": "6. BORD-MCU",
        "a_pwr": "7. VERSORGUNG & LCL",
        "a_sel": "SEL (5 J.)",
        "a_notes": "SCHALTUNGSPRINZIPIEN (OPA388 + ADC + Pt1000):",
        "noip_title": "SCHALTPLAN (E3): NOIP1SN2000A-QTI (2.3MP CMOS) + FPGA (LVDS/SPI) + SEQ-LCL",
        "noip_sub": "Sequenz-Speisung 1.8V → 3.3V → PIX (>10 µs) | 8/4/2/1× LVDS 720 Mbps + SPI ≤10 MHz | 72 MHz + R_IBIAS 47 kΩ | ADS122C04 (Pt1000)",
        "noip_notes": [
            "1. onsemi PYTHON 2000 (NOIP1SN2000A-QTI, 1920×1200, 4.8 µm, LCC-84) hinter 5×5-Maske (Ø80/110 µm, H_ap=4.00 mm) erreicht ~2.48″ (1σ).",
            "2. Strikte LCL-Einschaltfolge: vdd_18 (1.8 V) → >10 µs → vdd_33 (3.3 V) → >10 µs → vdd_pix (3.3 V); Abschaltung in umgekehrter Folge.",
            "3. 8/4/2/1× LVDS (720 Mbps, 100 Ω) + CLK + SYNC → Bord-FPGA; 4-Draht-SPI ≤10 MHz für 16 ROIs; 72-MHz-Oszillator + R_IBIAS = 47 kΩ.",
            "4. Leistung 0.37–1.45 W (50 mW Standby), T_J = −40…+85 °C: interner Tsensor (0.75 °C/LSB) + ratiometrischer Pt1000 an TI ADS122C04.",
        ],
        "d_head_noip": "1. SENSORKOPF (NOIP1SN2000A)",
        "d_lvds_bus": "2. LVDS (100 Ω) + SPI ≤10 MHz + 72 MHz",
        "d_seq_lcl": "3. SEQUENZ-SPEISUNG & LCL (SEL)",
        "d_fpga": "BORD-FPGA",
        "d_notes_noip": "ENTWURFSHINWEISE (NOIP1SN2000A-QTI 2.3MP CMOS + LVDS + SEQ-LCL):",
    },
    "FR": {
        "as_title": "SCHÉMA ÉLECTRIQUE (E3) : 4× AS7331-AQF (BUS I²C UNIQUE 0x74..0x77) + ADS122C04",
        "as_sub": "Alimentation +3.3 V | Bus I²C unique sans MUX (0x74..0x77) + 4× LCL + REXT 3.3 MΩ | CAN I²C 24 bits ADS122C04",
        "as_notes": [
            "1. Les 4× ams OSRAM AS7331-AQF partagent un seul bus I²C (0x74 +X, 0x75 +Y, 0x76 -X, 0x77 -Y) via A1/A0 — sans multiplexeur.",
            "2. Chaque capteur dispose de REXT = 3.3 MΩ (1%), 2× 100 nF (VDDA/VDDD) et d'un interrupteur LCL (10 mA, 200 ms) anti-SEL.",
            "3. Fenêtres en silice UV KU-1/JGS1 (SANS cérium !) transmettant l'UVC 240–280 nm pour zéro erreur d'albédo terrestre LEO.",
            "4. Pt1000 (0805) au sommet numérisé ratiométriquement par TI ADS122C04 (0x40) : IDAC1 (250 µA) -> R_REF (2.49 kΩ).",
        ],
        "veml_title": "SCHÉMA ÉLECTRIQUE (E3) : 4× VEML4031 (I²C) + CAN ADS122C04 (I²C) POUR Pt1000",
        "veml_sub": "Alimentation +3.3 V | Double bus I²C isolé (0x29 / 0x10) + 4× LCL | CAN I²C 24 bits ADS122C04 + IDAC1 pour Pt1000",
        "veml_notes": [
            "1. Deux bus I²C isolés (I²C_X & I²C_Y) évitent les conflits d'adresses 0x29 / 0x10 et isolent les pannes d'axe.",
            "2. Quatre commutateurs LCL (10 mA, 200 ms) protègent chaque VEML4031 contre le latch-up (SEL) en orbite LEO.",
            "3. Résistances ESD 220 Ω et isolateurs ISO1540 protègent le MCU bord ; résistances pull-up 2.2 kΩ vers +3.3 V.",
            "4. Pt1000 de base (0805) numérisé ratiométriquement par TI ADS122C04 (0x40) : IDAC1 (250 µA) -> R_REF (2.49k) -> Pt1000.",
        ],
        "tags": {
            0: "4× OPR2101 (4 FENTES DIFF.)",
            1: "4× OPR2101 (6 PIXELS + MUX 16:4)",
            3: "HAMAMATSU S5980 (QUAD-PIN)",
            4: "FD-19KK gr. A/B (BOÎTIER TO)",
            5: "TCD1254GFG (CCD LINÉAIRE N)",
            7: "4× VEMD5510FX01 (V(λ) 4 FENTES)",
        },
        "ccd_title": "SCHÉMA ÉLECTRIQUE (E3) : {tag} + OPA388/OPA350 + {adc}",
        "ccd_sub": "Alim. +3.3 V | TCD1254GFG (2500 px, SH/ICG/fM) + Tampon OPA350 + FPB OPA388 | {chip} + Pt1000 + Chauffage 22 Ω",
        "ccd_notes_base": [
            "1. La sortie vidéo OS TCD1254GFG (~2.3 V noir, ~1.0 V saturation) est tamponnée par OPA350 et filtrée par OPA388 + FPB actif.",
            "2. Les horloges CMOS 3.3 V SH, ICG, fM (2 MHz) sont générées par le MCU via 74HC04 et résistances d'amortissement 33 Ω.",
            "3. Garde thermique (-25..+60 °C) : Pt1000 (R_REF 2.49 kΩ, IDAC1 250 µA) + micro-réchauffeur d'éclipse 1206 (22 Ω).",
        ],
        "ccd_note_spi": "4. Mode SPI : TI ADS124S08 (24 bits, SPI CRC-8) numérise la vidéo CCD, la référence noire, VMID et Pt1000.",
        "ccd_note_i2c": "4. Mode I²C : 2× TI ADS122C04 (I²C 1 MHz, CRC-16) — U3A (0x40) canaux vidéo CCD, U3B (0x41) VMID & Pt1000.",
        "ana_title": "SCHÉMA ÉLECTRIQUE (E3) : {tag} + OPA388 (TIA/FPB) + {adc}",
        "ana_sub": "Alim. +3.3 V | Mode photovoltaïque VR = 0 V (VMID = 1.650 V) | TIA + FPB actif OPA388 | {chip} + IDAC Pt1000",
        "ana_notes_base": [
            "1. Mode photovoltaïque VR = 0 V : U2 (OPA388) maintient VMID = +1.650 V — compatible cathode commune et anode commune.",
            "2. TIA zéro-dérive (U1A..D OPA388, Rf=1.00k 0.1%, Cf=10nF, 15.9 kHz) + FPB actif 2e ordre (U4A..D OPA388, 3.4 kHz), ESD BAV199.",
            "3. Canal ratiométrique Pt1000 (R_REF=2.49k 0.05%, IDAC1=250 µA, <93 µW) pulsé à 1–5 Hz sans diaphonie.",
        ],
        "ana_note_spi": "4. Mode SPI : TI ADS124S08 (24 bits, 12 can., PGA 1–128×, réf. 2.500 V, CRC-8) numérise CH1..4, Pt1000 et pilote MUX (GPIO0..3).",
        "ana_note_i2c": "4. Mode I²C : 2× TI ADS122C04 (24 bits, I²C 1 MHz, CRC-16) — U3A (0x40) numérise CH1..4, U3B (0x41) VMID, Pt1000 & AVDD/2.",
        "d_head_as": "1. TÊTE CAPTEUR (4× AS7331-AQF)",
        "d_head_veml": "1. TÊTE CAPTEUR (4× VEML4031)",
        "d_iso_as": "2. ISOLATEUR I²C UNIQUE & 4× LCL",
        "d_iso_veml": "2. ISOLATEURS I²C & 4× LCL (SEL)",
        "d_pt": "3. CHAÎNE RATIOMÉTRIQUE Pt1000",
        "d_adc": "4. CAN I²C U3 — TI ADS122C04",
        "d_mcu": "5. MCU BORD",
        "d_pwr": "6. ALIM. +3.3 V",
        "d_notes_as": "NOTES D'INGÉNIERIE (4× AS7331-AQF + CAN I²C ADS122C04) :",
        "d_notes_veml": "NOTES D'INGÉNIERIE (VEML4031 + CAN I²C ADS122C04) :",
        "a_head": "1. TÊTE EXTERNE",
        "a_com": "COM (Cathode/Anode)",
        "a_tia": "2. ESD (BAV199), 4× TIA & FPB ACTIF (OPA388)",
        "a_vmid": "3. MASSE VIRTUELLE VMID = 1.650 V (U2 OPA388)",
        "a_pt": "4. CANAL RATIOMÉTRIQUE Pt1000 (HIGH-SIDE R_REF)",
        "a_adc_spi": "5. CAN 24 BITS U3 — TI ADS124S08",
        "a_adc_i2c": "5. CAN I²C — 2× TI ADS122C04",
        "a_mcu": "6. MCU BORD",
        "a_pwr": "7. ALIM. & LCL",
        "a_sel": "SEL (5 ans)",
        "a_notes": "PRINCIPES CLÉS DU SCHÉMA (OPA388 + CAN + Pt1000) :",
        "noip_title": "SCHÉMA ÉLECTRIQUE (E3) : NOIP1SN2000A-QTI (2.3MP CMOS) + FPGA (LVDS/SPI) + LCL",
        "noip_sub": "Séquence alim. 1.8V → 3.3V → PIX (>10 µs) | 8/4/2/1× LVDS 720 Mbps + SPI ≤10 MHz | 72 MHz + R_IBIAS 47 kΩ | ADS122C04 (Pt1000)",
        "noip_notes": [
            "1. CMOS onsemi PYTHON 2000 (NOIP1SN2000A-QTI, 1920×1200, 4.8 µm, LCC-84) sous masque 5×5 (Ø80/110 µm, H_ap=4.00 mm) atteint ~2.48″.",
            "2. Séquence LCL stricte : vdd_18 (1.8 V) → >10 µs → vdd_33 (3.3 V) → >10 µs → vdd_pix (3.3 V) ; extinction dans l’ordre inverse.",
            "3. 8/4/2/1× LVDS (720 Mbps, 100 Ω) + CLK + SYNC → FPGA bord ; SPI 4 fils ≤10 MHz (16 ROI) ; oscillateur 72 MHz + R_IBIAS = 47 kΩ.",
            "4. Puissance 0.37–1.45 W (50 mW veille), T_J = −40…+85 °C : capteur T intégré (0.75 °C/LSB) + Pt1000 via TI ADS122C04 (0x40).",
        ],
        "d_head_noip": "1. TÊTE CAPTEUR (NOIP1SN2000A)",
        "d_lvds_bus": "2. LVDS (100 Ω) + SPI ≤10 MHz + 72 MHz",
        "d_seq_lcl": "3. SÉQUENCEUR ALIM. ET LCL (SEL)",
        "d_fpga": "FPGA BORD",
        "d_notes_noip": "NOTES D’INGÉNIERIE (NOIP1SN2000A-QTI 2.3MP CMOS + LVDS + LCL) :",
    },
    "IT": {
        "as_title": "SCHEMA ELETTRICO (E3): 4× AS7331-AQF (I²C UNICO 0x74..0x77) + ADS122C04 (Pt1000)",
        "as_sub": "Alimentazione +3.3 V | Bus I²C unico senza MUX (0x74..0x77) + 4× LCL + REXT 3.3 MΩ | ADC I²C 24-bit ADS122C04",
        "as_notes": [
            "1. Tutti i 4× ams OSRAM AS7331-AQF condividono un bus I²C (0x74 +X, 0x75 +Y, 0x76 -X, 0x77 -Y) via A1/A0 — senza MUX.",
            "2. Ogni sensore usa REXT = 3.3 MΩ (1%), 2× 100 nF (VDDA/VDDD) e un interruttore LCL dedicato (10 mA, 200 ms) anti-SEL.",
            "3. Finestre in quarzo UV KU-1/JGS1 (SENZA cerio!) trasmettono UVC 240–280 nm azzerando l'errore di albedo terrestre LEO.",
            "4. Pt1000 (0805) sul vertice digitalizzato raziometricamente da TI ADS122C04 (0x40): IDAC1 (250 µA) -> R_REF (2.49 kΩ).",
        ],
        "veml_title": "SCHEMA ELETTRICO (E3): 4× VEML4031 (I²C) + ADC ADS122C04 (I²C) PER Pt1000",
        "veml_sub": "Alimentazione +3.3 V | Doppio bus I²C isolato (0x29 / 0x10) + 4× LCL | ADC I²C 24-bit ADS122C04 + IDAC1 per Pt1000",
        "veml_notes": [
            "1. Due bus I²C isolati (I²C_X & I²C_Y) evitano collisioni 0x29 / 0x10 e isolano guasti su singolo asse.",
            "2. Quattro interruttori LCL (10 mA, 200 ms) proteggono ogni VEML4031 dal latch-up (SEL) da ioni pesanti in LEO.",
            "3. Resistori ESD 220 Ω e isolatori ISO1540 proteggono la MCU di bordo; pull-up 2.2 kΩ verso +3.3 V.",
            "4. Pt1000 base (0805) digitalizzato raziometricamente tramite TI ADS122C04 (0x40): IDAC1 (250 µA) -> R_REF (2.49k) -> Pt1000.",
        ],
        "tags": {
            0: "4× OPR2101 (4 FENDITURE)",
            1: "4× OPR2101 (6 PIXEL + MUX 16:4)",
            3: "HAMAMATSU S5980 (QUAD-PIN)",
            4: "FD-19KK gr. A/B (TO-CAN)",
            5: "TCD1254GFG (CCD LINEARE N)",
            7: "4× VEMD5510FX01 (V(λ) 4 FEND.)",
        },
        "ccd_title": "SCHEMA ELETTRICO (E3): {tag} + OPA388/OPA350 + {adc}",
        "ccd_sub": "Alim. +3.3 V | TCD1254GFG (2500 px, SH/ICG/fM) + Buffer OPA350 + FPB OPA388 | {chip} + Pt1000 + Riscald. 22 Ω",
        "ccd_notes_base": [
            "1. L'uscita video OS TCD1254GFG (~2.3 V buio, ~1.0 V saturazione) è bufferizzata da OPA350 e filtrata da OPA388 + FPB attivo.",
            "2. I clock CMOS 3.3 V SH, ICG, fM (2 MHz) sono pilotati dai timer MCU via 74HC04 e resistori smorzatori da 33 Ω.",
            "3. Protezione termica (-25..+60 °C): Pt1000 (R_REF 2.49 kΩ, IDAC1 250 µA) + micro-riscaldatore d'eclissi 1206 (22 Ω).",
        ],
        "ccd_note_spi": "4. Modalità SPI: TI ADS124S08 (24-bit, SPI CRC-8) digitalizza video CCD, riferimento buio, VMID e Pt1000.",
        "ccd_note_i2c": "4. Modalità I²C: 2× TI ADS122C04 (I²C 1 MHz, CRC-16) — U3A (0x40) canali video CCD, U3B (0x41) VMID & Pt1000.",
        "ana_title": "SCHEMA ELETTRICO (E3): {tag} + OPA388 (TIA/FPB) + {adc}",
        "ana_sub": "Alim. +3.3 V | Modo fotovoltaico VR = 0 V (VMID = 1.650 V) | TIA + FPB attivo OPA388 | {chip} + IDAC Pt1000",
        "ana_notes_base": [
            "1. Modo fotovoltaico VR = 0 V: U2 (OPA388) mantiene VMID = +1.650 V — compatibile con catodo comune e anodo comune.",
            "2. TIA zero-drift (U1A..D OPA388, Rf=1.00k 0.1%, Cf=10nF, 15.9 kHz) + FPB attivo 2° ord. (U4A..D OPA388, 3.4 kHz), ESD BAV199.",
            "3. Canale raziometrico Pt1000 (R_REF=2.49k 0.05%, IDAC1=250 µA, <93 µW) impulsato a 1–5 Hz senza diafonia.",
        ],
        "ana_note_spi": "4. Modalità SPI: TI ADS124S08 (24-bit, 12 can., PGA 1–128×, rif. 2.500 V, CRC-8) legge CH1..4, Pt1000 e gestisce MUX (GPIO0..3).",
        "ana_note_i2c": "4. Modalità I²C: 2× TI ADS122C04 (24-bit, I²C 1 MHz, CRC-16) — U3A (0x40) legge CH1..4, U3B (0x41) VMID, Pt1000 & AVDD/2.",
        "d_head_as": "1. TESTA SENSORE (4× AS7331-AQF)",
        "d_head_veml": "1. TESTA SENSORE (4× VEML4031)",
        "d_iso_as": "2. ISOLATORE I²C UNICO & 4× LCL",
        "d_iso_veml": "2. ISOLATORI I²C & 4× LCL (SEL)",
        "d_pt": "3. FRONT-END RAZIOMETRICO Pt1000",
        "d_adc": "4. ADC I²C U3 — TI ADS122C04",
        "d_mcu": "5. MCU BORDO",
        "d_pwr": "6. ALIM. +3.3 V",
        "d_notes_as": "NOTE INGEGNERISTICHE (4× AS7331-AQF + ADC I²C ADS122C04):",
        "d_notes_veml": "NOTE INGEGNERISTICHE (VEML4031 + ADC I²C ADS122C04):",
        "a_head": "1. TESTA ESTERNA",
        "a_com": "COM (Catodo/Anodo)",
        "a_tia": "2. ESD (BAV199), 4× TIA & FPB ATTIVO (OPA388)",
        "a_vmid": "3. MASSA VIRTUALE VMID = 1.650 V (U2 OPA388)",
        "a_pt": "4. CANALE RAZIOMETRICO Pt1000 (HIGH-SIDE R_REF)",
        "a_adc_spi": "5. ADC 24-BIT U3 — TI ADS124S08",
        "a_adc_i2c": "5. ADC I²C — 2× TI ADS122C04",
        "a_mcu": "6. MCU BORDO",
        "a_pwr": "7. ALIM. & LCL",
        "a_sel": "SEL (5 anni)",
        "a_notes": "PRINCIPI CHIAVE DELLO SCHEMA (OPA388 + ADC + Pt1000):",
        "noip_title": "SCHEMA ELETTRICO (E3): NOIP1SN2000A-QTI (2.3MP CMOS) + FPGA (LVDS/SPI) + LCL",
        "noip_sub": "Sequenza 1.8V → 3.3V → PIX (>10 µs) | 8/4/2/1× LVDS 720 Mbps + SPI ≤10 MHz | 72 MHz + R_IBIAS 47 kΩ | ADS122C04 (Pt1000)",
        "noip_notes": [
            "1. CMOS onsemi PYTHON 2000 (NOIP1SN2000A-QTI, 1920×1200, 4.8 µm, LCC-84) dietro maschera 5×5 (Ø80/110 µm, H_ap=4.00 mm): ~2.48″.",
            "2. Sequenza LCL rigida: vdd_18 (1.8 V) → >10 µs → vdd_33 (3.3 V) → >10 µs → vdd_pix (3.3 V); spegnimento inverso.",
            "3. 8/4/2/1× LVDS (720 Mbps, 100 Ω) + CLK + SYNC → FPGA bordo; SPI 4 fili ≤10 MHz (16 ROI); oscillatore 72 MHz + R_IBIAS = 47 kΩ.",
            "4. Potenza 0.37–1.45 W (50 mW standby), T_J = −40…+85 °C: Tsensor interno (0.75 °C/LSB) + Pt1000 via TI ADS122C04 (0x40).",
        ],
        "d_head_noip": "1. TESTA SENSORE (NOIP1SN2000A)",
        "d_lvds_bus": "2. LVDS (100 Ω) + SPI ≤10 MHz + 72 MHz",
        "d_seq_lcl": "3. SEQUENZIATORE ALIM. E LCL (SEL)",
        "d_fpga": "FPGA BORDO",
        "d_notes_noip": "NOTE PROGETTUALI (NOIP1SN2000A-QTI 2.3MP CMOS + LVDS + LCL):",
    },
    "ES": {
        "as_title": "ESQUEMA ELÉCTRICO (E3): 4× AS7331-AQF (I²C ÚNICO 0x74..0x77) + ADS122C04 (Pt1000)",
        "as_sub": "Alimentación +3.3 V | Bus I²C único sin MUX (0x74..0x77) + 4× LCL + REXT 3.3 MΩ | ADC I²C 24-bit ADS122C04",
        "as_notes": [
            "1. Los 4× ams OSRAM AS7331-AQF comparten un único bus I²C (0x74 +X, 0x75 +Y, 0x76 -X, 0x77 -Y) vía A1/A0 — sin MUX.",
            "2. Cada sensor integra REXT = 3.3 MΩ (1%), 2× 100 nF (VDDA/VDDD) y llave LCL individual (10 mA, 200 ms) anti-SEL.",
            "3. Ventanas de cuarzo UV KU-1/JGS1 (¡SIN cerio!) transmiten UVC 240–280 nm eliminando el error de albedo terrestre LEO.",
            "4. Pt1000 (0805) superior digitalizado ratiométricamente por TI ADS122C04 (0x40): IDAC1 (250 µA) -> R_REF (2.49 kΩ).",
        ],
        "veml_title": "ESQUEMA ELÉCTRICO (E3): 4× VEML4031 (I²C) + ADC ADS122C04 (I²C) PARA Pt1000",
        "veml_sub": "Alimentación +3.3 V | Doble bus I²C aislado (0x29 / 0x10) + 4× LCL | ADC I²C 24-bit ADS122C04 + IDAC1 para Pt1000",
        "veml_notes": [
            "1. Dos buses I²C aislados (I²C_X e I²C_Y) evitan colisiones 0x29 / 0x10 y aíslan fallos de un eje.",
            "2. Cuatro llaves LCL (10 mA, 200 ms) protegen cada VEML4031 contra latch-up (SEL) por iones pesados en LEO.",
            "3. Resistencias ESD de 220 Ω y aisladores ISO1540 protegen el MCU; pull-ups de 2.2 kΩ a +3.3 V.",
            "4. Pt1000 base (0805) digitalizado ratiométricamente vía TI ADS122C04 (0x40): IDAC1 (250 µA) -> R_REF (2.49k) -> Pt1000.",
        ],
        "tags": {
            0: "4× OPR2101 (4 RENDIJAS)",
            1: "4× OPR2101 (6 PÍXELES + MUX 16:4)",
            3: "HAMAMATSU S5980 (QUAD-PIN)",
            4: "FD-19KK gr. A/B (TO-CAN)",
            5: "TCD1254GFG (CCD LINEAL N)",
            7: "4× VEMD5510FX01 (4 RANURAS V(λ))",
        },
        "ccd_title": "ESQUEMA ELÉCTRICO (E3): {tag} + OPA388/OPA350 + {adc}",
        "ccd_sub": "Alim. +3.3 V | TCD1254GFG (2500 px, SH/ICG/fM) + Buffer OPA350 + FPB OPA388 | {chip} + Pt1000 + Calef. 22 Ω",
        "ccd_notes_base": [
            "1. La salida de vídeo OS TCD1254GFG (~2.3 V oscuro, ~1.0 V saturación) pasa por buffer OPA350 y OPA388 + FPB activo.",
            "2. Relojes CMOS 3.3 V SH, ICG, fM (2 MHz) generados por temporizadores MCU vía 74HC04 y amortiguación de 33 Ω.",
            "3. Control térmico (-25..+60 °C): Pt1000 (R_REF 2.49 kΩ, IDAC1 250 µA) + microcalefactor de eclipse 1206 (22 Ω).",
        ],
        "ccd_note_spi": "4. Modo SPI: TI ADS124S08 (24-bit, SPI CRC-8) digitaliza vídeo CCD, referencia oscura, VMID y Pt1000.",
        "ccd_note_i2c": "4. Modo I²C: 2× TI ADS122C04 (I²C 1 MHz, CRC-16) — U3A (0x40) canales vídeo CCD, U3B (0x41) VMID y Pt1000.",
        "ana_title": "ESQUEMA ELÉCTRICO (E3): {tag} + OPA388 (TIA/FPB) + {adc}",
        "ana_sub": "Alim. +3.3 V | Modo fotovoltaico VR = 0 V (VMID = 1.650 V) | TIA + FPB activo OPA388 | {chip} + IDAC Pt1000",
        "ana_notes_base": [
            "1. Modo fotovoltaico VR = 0 V: U2 (OPA388) mantiene VMID = +1.650 V — compatible con cátodo común y ánodo común.",
            "2. TIA deriva cero (U1A..D OPA388, Rf=1.00k 0.1%, Cf=10nF, 15.9 kHz) + FPB activo 2.º ord. (U4A..D OPA388, 3.4 kHz), ESD BAV199.",
            "3. Canal ratiométrico Pt1000 (R_REF=2.49k 0.05%, IDAC1=250 µA, <93 µW) pulsado a 1–5 Hz sin diafonía.",
        ],
        "ana_note_spi": "4. Modo SPI: TI ADS124S08 (24-bit, 12 can., PGA 1–128×, ref. 2.500 V, CRC-8) mide CH1..4, Pt1000 y controla MUX (GPIO0..3).",
        "ana_note_i2c": "4. Modo I²C: 2× TI ADS122C04 (24-bit, I²C 1 MHz, CRC-16) — U3A (0x40) mide CH1..4, U3B (0x41) VMID, Pt1000 y AVDD/2.",
        "d_head_as": "1. CABEZAL (4× AS7331-AQF)",
        "d_head_veml": "1. CABEZAL (4× VEML4031)",
        "d_iso_as": "2. AISLADOR I²C ÚNICO & 4× LCL",
        "d_iso_veml": "2. AISLADORES I²C & 4× LCL (SEL)",
        "d_pt": "3. FRONT-END RATIOMÉTRICO Pt1000",
        "d_adc": "4. ADC I²C U3 — TI ADS122C04",
        "d_mcu": "5. MCU ABORDO",
        "d_pwr": "6. ALIM. +3.3 V",
        "d_notes_as": "NOTAS DE INGENIERÍA (4× AS7331-AQF + ADC I²C ADS122C04):",
        "d_notes_veml": "NOTAS DE INGENIERÍA (VEML4031 + ADC I²C ADS122C04):",
        "a_head": "1. CABEZAL EXTERNO",
        "a_com": "COM (Cátodo/Ánodo)",
        "a_tia": "2. ESD (BAV199), 4× TIA & FPB ACTIVO (OPA388)",
        "a_vmid": "3. MASA VIRTUAL VMID = 1.650 V (U2 OPA388)",
        "a_pt": "4. CANAL RATIOMÉTRICO Pt1000 (HIGH-SIDE R_REF)",
        "a_adc_spi": "5. ADC 24-BIT U3 — TI ADS124S08",
        "a_adc_i2c": "5. ADCs I²C — 2× TI ADS122C04",
        "a_mcu": "6. MCU ABORDO",
        "a_pwr": "7. ALIM. & LCL",
        "a_sel": "SEL (5 años)",
        "a_notes": "PRINCIPIOS CLAVE DEL ESQUEMA (OPA388 + ADC + Pt1000):",
        "noip_title": "ESQUEMA ELÉCTRICO (E3): NOIP1SN2000A-QTI (CMOS 2D) + LVDS/SPI + LCL + ADS122C04",
        "noip_sub": "Secuencia +1.8 V → +3.3 V → +3.3 V_PIX (>10 µs) | 8/4/2/1× LVDS (720 Mbps) + SPI ≤10 MHz | Osc 72 MHz | Pt1000 (ADS122C04)",
        "noip_notes": [
            "1. CMOS onsemi PYTHON 2000 (NOIP1SN2000A-QTI, 1920×1200, 4.8 µm, LCC-84) tras máscara 5×5 (Ø80/110 µm, H_ap=4.00 mm): ~2.48″.",
            "2. Secuencia LCL estricta: vdd_18 (1.8 V) → >10 µs → vdd_33 (3.3 V) → >10 µs → vdd_pix (3.3 V); apagado en orden inverso.",
            "3. 8/4/2/1× LVDS (720 Mbps, 100 Ω) + CLK + SYNC → FPGA bordo; SPI 4 hilos ≤10 MHz (16 ROI); osc. 72 MHz + R_IBIAS = 47 kΩ.",
            "4. Potencia 0.37–1.45 W (50 mW espera), T_J = −40…+85 °C: Tsensor interno (0.75 °C/LSB) + Pt1000 vía TI ADS122C04 (0x40).",
        ],
        "d_head_noip": "1. CABEZA SENSOR (NOIP1SN2000A)",
        "d_lvds_bus": "2. LVDS (100 Ω) + SPI ≤10 MHz + 72 MHz",
        "d_seq_lcl": "3. SECUENCIADOR ALIM. Y LCL (SEL)",
        "d_fpga": "FPGA BORDO",
        "d_notes_noip": "NOTAS DE INGENIERÍA (NOIP1SN2000A-QTI CMOS 2.3MP + LVDS + LCL):",
    },
    "HE": {
        "as_title": "סכמה חשמלית (E3): 4× ams OSRAM AS7331-AQF (פירמידת UV) + Pt1000",
        "as_sub": "אפיק I²C יחיד 400 kHz (0x74..0x77, ללא MUX!) + ISO1540 + 4× LCL (SEL) + TI ADS122C04 ל-Pt1000",
        "as_notes": [
            "1. ארבע כתובות I²C בלתי תלויות A1/A0 (0x74..0x77) על אפיק יחיד — ללא מרבב I²C!",
            "2. מיתוג 4× LCL עצמאי (10 mA, השהיית 200 ms) לבידוד SEL לכל שבב; חלונות KU-1 (UVC 240–280 nm, 0% אלבדו).",
            "3. מדידת Pt1000 יחסית: TI ADS122C04 (I²C 0x40), IDAC1 = 250 µA → R_REF 2.49 kΩ → Pt1000.",
            "4. סנכרון חשיפה: קו SYN ו-READY משותפים (64 ms, GAIN 128×) למדידה בו-זמנית של 4 פאות הפירמידה.",
        ],
        "veml_title": "סכמה חשמלית (E3): חיישן דיגיטלי 4× VEML4031 (I²C) + Pt1000",
        "veml_sub": "אפיק I²C כפול 100/400 kHz (0x29/0x10) + ISO1540 + 4× LCL (SEL) + TI ADS122C04 ל-Pt1000",
        "veml_notes": [
            "1. שני אפיקי I²C מבודדים (I²C_X ו-I²C_Y) דרך ISO1540 מונעים התנגשות כתובות (0x29 ו-0x10).",
            "2. הגנת SEL (LEO 5 שנים): ארבעה מתגי LCL (10 mA, השהיה 200 ms) מאפסים ערוץ נפרד ללא אובדן החיישן.",
            "3. ערוץ Pt1000 יחסי: TI ADS122C04 (I²C 0x40), IDAC1 250 µA → R_REF 2.49 kΩ → Pt1000 (0805).",
            "4. חלונות צריום Ø11×2 מ״מ עם מנחת ND 0.25 שומרים על מוני 16 ביט מתחת לרוויה ב-AM0.",
        ],
        "tags": {
            0: "4× OPR2101 (4 חריצים)",
            1: "4× OPR2101 (צנטרואיד 6 px)",
            3: "Hamamatsu S5980 (4-רביעים)",
            4: "FD-19KK (4-רביעים TO-Can)",
            5: "Toshiba TCD1254GFG (CCD חריץ N)",
            7: "4× VEMD5510FX01 (4 חריצים V(λ))",
        },
        "ccd_title": "סכמה חשמלית (E3): {tag} — באפר OS OPA350 + OPA388 + {adc}",
        "ccd_sub": "הזנת 4.0V/3.3V | 2500 px (φM=2 MHz) | באפר OS OPA350 + LPF OPA388 | ADC: {chip} לטלמטריה",
        "ccd_notes_base": [
            "1. יציאת וידאו OS (פין 1): מעקב מתח OPA350 + LPF OPA388 → ADC מהיר ב-MCU (1–2 MSPS).",
            "2. קווי שעון 74HC04 עם נגדי 33 Ω דואגים לחזיתות חדות עבור φM (2 MHz), SH ו-ICG ללא הדהוד.",
            "3. בקרת חום (−25…+60 °C): חיישן Pt1000 + מיקרו-מחמם 1206 22 Ω בבקרת PWM מתחת ל-−15 °C.",
        ],
        "ccd_note_spi": "4. אפיק SPI: TI ADS124S08 (24 ביט, CRC-8) דוגם Pt1000, מתח VAD/VDD וזרם מחמם.",
        "ccd_note_i2c": "4. אפיק I²C: זוג TI ADS122C04 (0x40 + 0x41) דוגם Pt1000, טלמטריית מתח ומחמם.",
        "ana_title": "סכמה חשמלית (E3): {tag} — 4× TIA OPA388 + LPF + {adc}",
        "ana_sub": "הזנת +3.3V | מצב פוטו-וולטאי VR=0V (VMID=1.65V) | 4× TIA OPA388 | ADC: {chip} + Pt1000",
        "ana_notes_base": [
            "1. תאימות אוטומטית לקתודה/אנודה משותפת: ייחוס וירטואלי VMID = +1.650 V (באפר OPA388) שומר VR = 0 V.",
            "2. ערך אחיד Rf = 1.00 kΩ (0.1%) ו-Cf = 10 nF C0G לכל פוטודיודה; PGA פנימי מכויל דינמית.",
            "3. ערוץ Pt1000 ללא הפרעות: IDAC1 (250 µA) מופעל רק בזמן דגימת טמפרטורה (1–5 Hz).",
        ],
        "ana_note_spi": "4. ממשק SPI: TI ADS124S08 (24 ביט, 12 ערוצים, PGA 1–128×, CRC-8) דוגם 4× TIA + Pt1000.",
        "ana_note_i2c": "4. ממשק I²C: 2× TI ADS122C04 (0x40 ל-4× TIA, 0x41 ל-Pt1000 + טלמטריית מתח).",
        "d_head_as": "1. פירמידת UV (4× AS7331-AQF)",
        "d_head_veml": "1. ראש חיישן (4× VEML4031)",
        "d_iso_as": "2. מבודד I²C יחיד ו-4× LCL",
        "d_iso_veml": "2. מבודדי I²C ו-4× LCL (SEL)",
        "d_pt": "3. מדידת Pt1000 יחסית",
        "d_adc": "4. ADC I²C U3 — TI ADS122C04",
        "d_mcu": "5. MCU לוויין",
        "d_pwr": "6. הזנה +3.3 V",
        "d_notes_as": "הערות תכנון (4× AS7331-AQF UV אנטי-אלבדו + ADS122C04):",
        "d_notes_veml": "הערות תכנון (4× VEML4031 + I²C + ADS122C04):",
        "a_head": "1. ראש חיישן (חיצוני)",
        "a_com": "COM (קתודה/אנודה)",
        "a_tia": "2. הגנת ESD + 4× TIA (OPA388 Zero-Drift)",
        "a_vmid": "3. ייחוס וירטואלי VMID = 1.650 V (U2 OPA388)",
        "a_pt": "4. ערוץ יחסי Pt1000 (HIGH-SIDE R_REF)",
        "a_adc_spi": "5. ADC 24-BIT U3 — TI ADS124S08",
        "a_adc_i2c": "5. ממירי I²C — 2× TI ADS122C04",
        "a_mcu": "6. MCU לוויין",
        "a_pwr": "7. הזנה ו-LCL",
        "a_sel": "SEL (5 שנים)",
        "a_notes": "עקרונות מפתח בסכמה (OPA388 + ADC + Pt1000):",
        "noip_title": "סכימה חשמלית (E3): NOIP1SN2000A-QTI (CMOS 2D) + LVDS/SPI + LCL + ADS122C04",
        "noip_sub": "רצף +1.8 V → +3.3 V → +3.3 V_PIX (>10 µs) | 8/4/2/1× LVDS (720 Mbps) + SPI ≤10 MHz | שעון 72 MHz | Pt1000 (ADS122C04)",
        "noip_notes": [
            "1. חיישן CMOS onsemi PYTHON 2000 (NOIP1SN2000A-QTI, 1920×1200, 4.8 µm, LCC-84) מאחורי מסכת 5×5 (Ø80/110 µm, H_ap=4.00 mm): ~2.48″.",
            "2. רצף הדלקת LCL מחמיר: vdd_18 (1.8 V) → >10 µs → vdd_33 (3.3 V) → >10 µs → vdd_pix (3.3 V); כיבוי בסדר הפוך.",
            "3. ערוצי 8/4/2/1× LVDS (720 Mbps, 100 Ω) + CLK + SYNC → FPGA לוויין; SPI 4 חוטים ≤10 MHz (16 ROI); מתנד 72 MHz + R_IBIAS = 47 kΩ.",
            "4. הספק 0.37–1.45 W (50 mW המתנה), T_J = −40…+85 °C: חיישן Tsensor פנימי (0.75 °C/LSB) + Pt1000 דרך TI ADS122C04 (0x40).",
        ],
        "d_head_noip": "1. ראש חיישן (NOIP1SN2000A)",
        "d_lvds_bus": "2. LVDS (100 Ω) + SPI ≤10 MHz + 72 MHz",
        "d_seq_lcl": "3. בקר רצף מתחים ו-LCL (SEL)",
        "d_fpga": "FPGA לוויין",
        "d_notes_noip": "הערות הנדסיות (NOIP1SN2000A-QTI CMOS 2.3MP + LVDS + LCL):",
    },
    "PL": {
        "as_title": "SCHEMAT ELEKTRYCZNY (E3): 4× ams OSRAM AS7331-AQF (Piramida UV) + Pt1000",
        "as_sub": "Pojedyncza magistrala I²C 400 kHz (0x74..0x77, bez MUX!) + ISO1540 + 4× LCL + TI ADS122C04 (Pt1000)",
        "as_notes": [
            "1. Cztery niezależne adresy I²C A1/A0 (0x74..0x77) na jednej magistrali — bez multipleksera I²C!",
            "2. Niezależne klucze 4× LCL (10 mA, pauza 200 ms) chronią przed SEL; okna KU-1 (UVC 240–280 nm, 0% albedo).",
            "3. Kanał ratiometryczny Pt1000: TI ADS122C04 (I²C 0x40), IDAC1 = 250 µA → R_REF 2.49 kΩ → Pt1000.",
            "4. Synchronizacja ekspozycji: wspólne linie SYN i READY (64 ms, GAIN 128×) dla jednoczesnego pomiaru 4 ścian.",
        ],
        "veml_title": "SCHEMAT ELEKTRYCZNY (E3): Cyfrowy 4× VEML4031 (I²C) + Pt1000",
        "veml_sub": "Podwójna I²C 100/400 kHz (0x29/0x10) + ISO1540 + 4× LCL (SEL) + TI ADS122C04 dla Pt1000",
        "veml_notes": [
            "1. Dwie izolowane magistrale I²C (I²C_X i I²C_Y) przez ISO1540 eliminują konflikty adresów (0x29 i 0x10).",
            "2. Ochrona SEL (LEO 5 lat): cztery klucze LCL (10 mA, pauza 200 ms) resetują pojedynczy kanał bez utraty głowicy.",
            "3. Kanał ratiometryczny Pt1000: TI ADS122C04 (I²C 0x40), IDAC1 250 µA → R_REF 2.49 kΩ → Pt1000 (0805).",
            "4. Okna cerowe Ø11×2 mm z tłumikiem ND 0.25 utrzymują 16-bitowe liczniki poniżej nasycenia przy AM0.",
        ],
        "tags": {
            0: "4× OPR2101 (4 szczeliny)",
            1: "4× OPR2101 (Centroid 6 px)",
            3: "Hamamatsu S5980 (4-kwadr.)",
            4: "FD-19KK (4-kwadr. TO-Can)",
            5: "Toshiba TCD1254GFG (CCD N)",
            7: "4× VEMD5510FX01 (4 SZCZEL. V(λ))",
        },
        "ccd_title": "SCHEMAT ELEKTRYCZNY (E3): {tag} — Bufor OS OPA350 + OPA388 + {adc}",
        "ccd_sub": "Zasilanie 4.0V/3.3V | 2500 px (φM=2 MHz) | Bufor OS OPA350 + LPF OPA388 | ADC: {chip}",
        "ccd_notes_base": [
            "1. Wyjście wideo OS (Pin 1): wtórnik OPA350 + LPF OPA388 → szybki przetwornik ADC w MCU (1–2 MSPS).",
            "2. Sterowniki 74HC04 z rezystorami 33 Ω zapewniają strome zbocza φM (2 MHz), SH i ICG bez dzwonienia.",
            "3. Termokontrola (−25…+60 °C): Pt1000 + mikrogrzałka 1206 22 Ω sterowana PWM poniżej −15 °C.",
        ],
        "ccd_note_spi": "4. Interfejs SPI: TI ADS124S08 (24-bit, CRC-8) próbkuje Pt1000, szyny VAD/VDD i prąd grzałki.",
        "ccd_note_i2c": "4. Interfejs I²C: para TI ADS122C04 (0x40 + 0x41) próbkuje Pt1000, telemetrię zasilania i grzałki.",
        "ana_title": "SCHEMAT ELEKTRYCZNY (E3): {tag} — 4× TIA OPA388 + LPF + {adc}",
        "ana_sub": "Zasilanie +3.3V | Tryb fotowolt. VR=0V (VMID=1.65V) | 4× TIA OPA388 | ADC: {chip} + Pt1000",
        "ana_notes_base": [
            "1. Automatyczna zgodność katody/anody wspólnej: wirtualne 0V VMID = +1.650 V (bufor OPA388) utrzymuje VR = 0 V.",
            "2. Jednolity rezystor Rf = 1.00 kΩ (0.1%) i Cf = 10 nF C0G dla wszystkich fotodiod; skalowanie przez PGA.",
            "3. Brak przesłuchów od Pt1000: źródło IDAC1 (250 µA) włączane tylko w cyklu pomiaru temp. (1–5 Hz).",
        ],
        "ana_note_spi": "4. Interfejs SPI: TI ADS124S08 (24-bit, 12 kan., PGA 1–128×, CRC-8) digitalizuje 4× TIA + Pt1000.",
        "ana_note_i2c": "4. Interfejs I²C: 2× TI ADS122C04 (0x40 dla 4× TIA, 0x41 dla Pt1000 i telemetrii zasilania).",
        "d_head_as": "1. PIRAMIDA UV (4× AS7331-AQF)",
        "d_head_veml": "1. GŁOWICA (4× VEML4031)",
        "d_iso_as": "2. IZOLATOR 1× I²C & 4× LCL",
        "d_iso_veml": "2. IZOLATORY I²C & 4× LCL (SEL)",
        "d_pt": "3. TOR RATIOMETRYCZNY Pt1000",
        "d_adc": "4. ADC I²C U3 — TI ADS122C04",
        "d_mcu": "5. MCU POKŁADOWY",
        "d_pwr": "6. ZASIL. +3.3 V",
        "d_notes_as": "UWAGI PROJEKTOWE (4× AS7331-AQF UV ANTY-ALBEDO + ADS122C04):",
        "d_notes_veml": "UWAGI PROJEKTOWE (4× VEML4031 + I²C + ADS122C04):",
        "a_head": "1. GŁOWICA CZUJNIKA (ZEWN.)",
        "a_com": "COM (Katoda/Anoda)",
        "a_tia": "2. OCHRONA ESD + 4× TIA (OPA388 Zero-Drift)",
        "a_vmid": "3. WIRTUALNA MASA VMID = 1.650 V (U2 OPA388)",
        "a_pt": "4. KANAŁ RATIOMETRYCZNY Pt1000 (HIGH-SIDE R_REF)",
        "a_adc_spi": "5. 24-BIT ADC U3 — TI ADS124S08",
        "a_adc_i2c": "5. ADC I²C — 2× TI ADS122C04",
        "a_mcu": "6. MCU POKŁADOWY",
        "a_pwr": "7. ZASILANIE & LCL",
        "a_sel": "SEL (5 lat)",
        "a_notes": "KLUCZOWE ZASADY SCHEMATU (OPA388 + ADC + Pt1000):",
        "noip_title": "SCHEMAT ELEKTRYCZNY (E3): NOIP1SN2000A-QTI (CMOS 2D) + LVDS/SPI + LCL + ADS122C04",
        "noip_sub": "Sekwencja +1.8 V → +3.3 V → +3.3 V_PIX (>10 µs) | 8/4/2/1× LVDS (720 Mbps) + SPI ≤10 MHz | Zegar 72 MHz | Pt1000 (ADS122C04)",
        "noip_notes": [
            "1. CMOS onsemi PYTHON 2000 (NOIP1SN2000A-QTI, 1920×1200, 4.8 µm, LCC-84) za maską 5×5 (Ø80/110 µm, H_ap=4.00 mm): ~2.48″.",
            "2. Ścisła sekwencja LCL: vdd_18 (1.8 V) → >10 µs → vdd_33 (3.3 V) → >10 µs → vdd_pix (3.3 V); wyłączanie w odwrotnej kolejności.",
            "3. 8/4/2/1× LVDS (720 Mbps, 100 Ω) + CLK + SYNC → FPGA pokładowy; SPI 4-przew. ≤10 MHz (16 ROI); oscylator 72 MHz + R_IBIAS = 47 kΩ.",
            "4. Moc 0.37–1.45 W (50 mW standby), T_J = −40…+85 °C: wewnętrzny Tsensor (0.75 °C/LSB) + Pt1000 przez TI ADS122C04 (0x40).",
        ],
        "d_head_noip": "1. GŁOWICA (NOIP1SN2000A)",
        "d_lvds_bus": "2. LVDS (100 Ω) + SPI ≤10 MHz + 72 MHz",
        "d_seq_lcl": "3. SEKWENCER ZASIL. I LCL (SEL)",
        "d_fpga": "FPGA POKŁADOWY",
        "d_notes_noip": "UWAGI PROJEKTOWE (NOIP1SN2000A-QTI CMOS 2.3MP + LVDS + LCL):",
    },
    "ZH": {
        "as_title": "电气原理图 (E3)：4× ams OSRAM AS7331-AQF（紫外金字塔）+ Pt1000",
        "as_sub": "单路 400 kHz I²C 总线 (0x74..0x77，免 MUX!) + ISO1540 + 4× LCL + TI ADS122C04 (Pt1000)",
        "as_notes": [
            "1. 单路 I²C 总线挂载 4 个硬件地址 A1/A0 (0x74..0x77)，无需 I²C 多路复用器！",
            "2. 4 路独立 LCL 开关（10 mA，200 ms 复位）防 SEL；KU-1 紫外石英窗（UVC 240–280 nm，零地球反照）。",
            "3. Pt1000 比例测量：TI ADS122C04 (I²C 0x40)，IDAC1 = 250 µA → R_REF 2.49 kΩ → Pt1000。",
            "4. 同步曝光：共用 SYN 与 READY 线（64 ms，GAIN 128×）实现四斜面同步采样。",
        ],
        "veml_title": "电气原理图 (E3)：数字型 4× VEML4031 (I²C) + Pt1000",
        "veml_sub": "双路 I²C 100/400 kHz (0x29/0x10) + ISO1540 + 4× LCL (SEL) + TI ADS122C04 测温",
        "veml_notes": [
            "1. 经 ISO1540 隔离的双路 I²C（I²C_X 与 I²C_Y）避免地址冲突（0x29 与 0x10）。",
            "2. 5 年 LEO 抗 SEL 保护：4 路独立 LCL（10 mA，200 ms）单通道复位不影响其余探头。",
            "3. Pt1000 比例通道：TI ADS122C04 (I²C 0x40)，IDAC1 250 µA → R_REF 2.49 kΩ → Pt1000 (0805)。",
            "4. Ø11×2 mm 掺铈石英窗配 ND 0.25 衰减片，确保 AM0 光照下 16 位计数不饱和。",
        ],
        "tags": {
            0: "4× OPR2101 (四狭缝)",
            1: "4× OPR2101 (6 像素质心)",
            3: "Hamamatsu S5980 (四象限)",
            4: "FD-19KK (TO 四象限)",
            5: "Toshiba TCD1254GFG (N 狭缝 CCD)",
            7: "4× VEMD5510FX01 (四狭缝 V(λ))",
        },
        "ccd_title": "电气原理图 (E3)：{tag} — OPA350 OS 缓冲 + OPA388 + {adc}",
        "ccd_sub": "4.0V/3.3V 供电 | 2500 px (φM=2 MHz) | OPA350 缓冲 + OPA388 LPF | ADC: {chip}",
        "ccd_notes_base": [
            "1. OS 视频输出（Pin 1）：OPA350 电压跟随 + OPA388 LPF → MCU 高速 ADC（1–2 MSPS）。",
            "2. 74HC04 驱动串联 33 Ω 阻尼电阻，保障 φM (2 MHz)、SH 与 ICG 边沿陡峭无振铃。",
            "3. 热控（−25…+60 °C）：Pt1000 + 1206 22 Ω 微加热器，阴影区低于 −15 °C 时 PWM 加热。",
        ],
        "ccd_note_spi": "4. SPI 总线：TI ADS124S08（24 位，CRC-8）采集 Pt1000、VAD/VDD 电源及加热电流。",
        "ccd_note_i2c": "4. I²C 总线：双片 TI ADS122C04（0x40 + 0x41）采集 Pt1000、电源与加热遥测。",
        "ana_title": "电气原理图 (E3)：{tag} — 4× OPA388 TIA + LPF + {adc}",
        "ana_sub": "+3.3V 供电 | 零偏压光伏 VR=0V (VMID=1.65V) | 4× OPA388 TIA | ADC: {chip} + Pt1000",
        "ana_notes_base": [
            "1. 共阴/共阳自动兼容：虚地基准 VMID = +1.650 V（OPA388 缓冲）始终保持 VR = 0 V。",
            "2. 全型号统一 Rf = 1.00 kΩ (0.1%) 与 Cf = 10 nF C0G；量程由 ADC 内置 PGA 程控匹配。",
            "3. Pt1000 零串扰：IDAC1（250 µA）仅在测温周期（1–5 Hz）开启，光电采样期间关闭。",
        ],
        "ana_note_spi": "4. SPI 接口：TI ADS124S08（24 位，12 通道，PGA 1–128×，CRC-8）数字化 4× TIA + Pt1000。",
        "ana_note_i2c": "4. I²C 接口：2× TI ADS122C04（0x40 采 4× TIA，0x41 采 Pt1000 与电源遥测）。",
        "d_head_as": "1. 紫外金字塔（4× AS7331-AQF）",
        "d_head_veml": "1. 探头（4× VEML4031）",
        "d_iso_as": "2. 单路 I²C 隔离与 4× LCL",
        "d_iso_veml": "2. 双路 I²C 隔离与 4× LCL (SEL)",
        "d_pt": "3. Pt1000 比例测温前端",
        "d_adc": "4. I²C ADC U3 — TI ADS122C04",
        "d_mcu": "5. 星载 MCU",
        "d_pwr": "6. 供电 +3.3 V",
        "d_notes_as": "设计要点（4× AS7331-AQF 抗反照紫外 + ADS122C04）：",
        "d_notes_veml": "设计要点（4× VEML4031 + I²C + ADS122C04）：",
        "a_head": "1. 敏感器探头（舱外）",
        "a_com": "COM（共阴/共阳）",
        "a_tia": "2. ESD 保护 + 4× TIA（OPA388 零漂移）",
        "a_vmid": "3. 虚地基准 VMID = 1.650 V (U2 OPA388)",
        "a_pt": "4. Pt1000 比例测温通道 (HIGH-SIDE R_REF)",
        "a_adc_spi": "5. 24 位 ADC U3 — TI ADS124S08",
        "a_adc_i2c": "5. I²C ADC — 2× TI ADS122C04",
        "a_mcu": "6. 星载 MCU",
        "a_pwr": "7. 电源与 LCL",
        "a_sel": "SEL（5 年）",
        "a_notes": "原理图核心设计原则（OPA388 + ADC + Pt1000）：",
        "noip_title": "电气原理图 (E3)：NOIP1SN2000A-QTI (2D CMOS) + LVDS/SPI + LCL + ADS122C04",
        "noip_sub": "上电时序 +1.8 V → +3.3 V → +3.3 V_PIX (>10 µs) | 8/4/2/1× LVDS (720 Mbps) + SPI ≤10 MHz | 72 MHz 晶振 | Pt1000 (ADS122C04)",
        "noip_notes": [
            "1. 安森美 PYTHON 2000 CMOS（NOIP1SN2000A-QTI，1920×1200，4.8 µm，LCC-84）配 5×5 编码针孔掩模（Ø80/110 µm，H_ap=4.00 mm）：~2.48″。",
            "2. 严格 LCL 上电时序：vdd_18 (1.8 V) → >10 µs → vdd_33 (3.3 V) → >10 µs → vdd_pix (3.3 V)；下电按严格逆序执行。",
            "3. 8/4/2/1× LVDS (720 Mbps, 100 Ω) + CLK + SYNC → 星载 FPGA；四线 SPI ≤10 MHz（16 ROI）；72 MHz 晶振 + R_IBIAS = 47 kΩ。",
            "4. 功耗 0.37–1.45 W（待机 50 mW），结温 T_J = −40…+85 °C：片内 Tsensor (0.75 °C/LSB) + TI ADS122C04 (0x40) 测 Pt1000。",
        ],
        "d_head_noip": "1. 探头 (NOIP1SN2000A)",
        "d_lvds_bus": "2. LVDS (100 Ω) + SPI ≤10 MHz + 72 MHz",
        "d_seq_lcl": "3. 电源时序与 LCL (SEL)",
        "d_fpga": "星载 FPGA",
        "d_notes_noip": "工程设计说明 (NOIP1SN2000A-QTI 2.3MP CMOS + LVDS + LCL)：",
    },
    "AR": {
        "as_title": "مخطط كهربائي (E3): 4× ams OSRAM AS7331-AQF (هرم UV) + Pt1000",
        "as_sub": "ناقل I²C واحد 400 kHz (0x74..0x77، بدون MUX!) + ISO1540 + 4× LCL + TI ADS122C04 لـ Pt1000",
        "as_notes": [
            "1. أربعة عناوين I²C مستقلة A1/A0 (0x74..0x77) على ناقل واحد — دون حاجة لمضاعف I²C!",
            "2. حماية 4× LCL مستقلة (10 mA، مهلة 200 ms) ضد SEL؛ نوافذ KU-1 (UVC 240–280 nm، 0% انعكاس).",
            "3. قناة Pt1000 نسبية: TI ADS122C04 (I²C 0x40)، IDAC1 = 250 µA → R_REF 2.49 kΩ → Pt1000.",
            "4. تزامن التعريض: خطا SYN وREADY مشتركان (64 ms، GAIN 128×) لقياس الأوجه الأربعة آنياً.",
        ],
        "veml_title": "مخطط كهربائي (E3): مستشعر رقمي 4× VEML4031 (I²C) + Pt1000",
        "veml_sub": "ناقل I²C مزدوج 100/400 kHz (0x29/0x10) + ISO1540 + 4× LCL (SEL) + TI ADS122C04 لـ Pt1000",
        "veml_notes": [
            "1. ناقلا I²C معزولان (I²C_X وI²C_Y) عبر ISO1540 يمنعان تضارب العناوين (0x29 و0x10).",
            "2. حماية SEL (LEO 5 سنوات): أربعة مفاتيح LCL (10 mA، مهلة 200 ms) تعيد تشغيل القناة المعطلة فقط.",
            "3. قناة Pt1000 نسبية: TI ADS122C04 (I²C 0x40)، IDAC1 250 µA → R_REF 2.49 kΩ → Pt1000 (0805).",
            "4. نوافذ سيريوم Ø11×2 مم مع مخفف ND 0.25 تحفظ عدادات 16 بت دون التشبع عند AM0.",
        ],
        "tags": {
            0: "4× OPR2101 (4 شقوق)",
            1: "4× OPR2101 (مركزي 6 px)",
            3: "Hamamatsu S5980 (رباعي)",
            4: "FD-19KK (رباعي TO-Can)",
            5: "Toshiba TCD1254GFG (CCD N)",
            7: "4× VEMD5510FX01 (4 شقوق V(λ))",
        },
        "ccd_title": "مخطط كهربائي (E3): {tag} — عازل OS OPA350 + OPA388 + {adc}",
        "ccd_sub": "تغذية 4.0V/3.3V | 2500 px (φM=2 MHz) | عازل OPA350 + LPF OPA388 | ADC: {chip}",
        "ccd_notes_base": [
            "1. خرج الفيديو OS (Pin 1): تابع جهد OPA350 + مرشح OPA388 LPF → محول ADC سريع في MCU (1–2 MSPS).",
            "2. مشغلات 74HC04 مع مقاومات 33 Ω تضمن حواف حادة لـ φM (2 MHz) وSH وICG دون رنين.",
            "3. التحكم الحراري (−25…+60 °C): Pt1000 + سخان دقيق 1206 22 Ω بتحكم PWM دون −15 °C.",
        ],
        "ccd_note_spi": "4. واجهة SPI: TI ADS124S08 (24 بت، CRC-8) يقيس Pt1000 وجهد VAD/VDD وتيار السخان.",
        "ccd_note_i2c": "4. واجهة I²C: زوج TI ADS122C04 (0x40 + 0x41) يقيس Pt1000 وتليمترية الطاقة والسخان.",
        "ana_title": "مخطط كهربائي (E3): {tag} — 4× TIA OPA388 + LPF + {adc}",
        "ana_sub": "تغذية +3.3V | وضع كهروضوئي VR=0V (VMID=1.65V) | 4× TIA OPA388 | ADC: {chip} + Pt1000",
        "ana_notes_base": [
            "1. توافق تلقائي للمهبط/المصعد المشترك: المرجع الافتراضي VMID = +1.650 V (عازل OPA388) يثبت VR = 0 V.",
            "2. قيمة موحدة Rf = 1.00 kΩ (0.1%) وCf = 10 nF C0G لكل الثنائيات؛ يتم ضبط المدى عبر PGA.",
            "3. عزل ضوضاء Pt1000: يعمل مصدر IDAC1 (250 µA) فقط أثناء دورة قياس الحرارة (1–5 Hz).",
        ],
        "ana_note_spi": "4. واجهة SPI: TI ADS124S08 (24 بت، 12 قناة، PGA 1–128×، CRC-8) لرقمنة 4× TIA + Pt1000.",
        "ana_note_i2c": "4. واجهة I²C: 2× TI ADS122C04 (0x40 لـ 4× TIA، و0x41 لـ Pt1000 وتليمترية الطاقة).",
        "d_head_as": "1. هرم UV (4× AS7331-AQF)",
        "d_head_veml": "1. رأس المستشعر (4× VEML4031)",
        "d_iso_as": "2. عازل I²C واحد و4× LCL",
        "d_iso_veml": "2. عوازل I²C و4× LCL (SEL)",
        "d_pt": "3. واجهة قياس Pt1000 النسبية",
        "d_adc": "4. محول ADC I²C U3 — TI ADS122C04",
        "d_mcu": "5. MCU القمر",
        "d_pwr": "6. تغذية +3.3 V",
        "d_notes_as": "ملاحظات التصميم (4× AS7331-AQF UV مضاد للانعكاس + ADS122C04):",
        "d_notes_veml": "ملاحظات التصميم (4× VEML4031 + I²C + ADS122C04):",
        "a_head": "1. رأس المستشعر (خارجي)",
        "a_com": "COM (مهبط/مصعد)",
        "a_tia": "2. حماية ESD + 4× TIA (OPA388 Zero-Drift)",
        "a_vmid": "3. مرجع افتراضي VMID = 1.650 V (U2 OPA388)",
        "a_pt": "4. قناة نسبية Pt1000 (HIGH-SIDE R_REF)",
        "a_adc_spi": "5. محول ADC 24-BIT U3 — TI ADS124S08",
        "a_adc_i2c": "5. محولات I²C — 2× TI ADS122C04",
        "a_mcu": "6. MCU القمر",
        "a_pwr": "7. الطاقة وLCL",
        "a_sel": "SEL (5 سنوات)",
        "a_notes": "المبادئ الأساسية للمخطط (OPA388 + ADC + Pt1000):",
        "noip_title": "المخطط الكهربائي (E3): NOIP1SN2000A-QTI (CMOS 2D) + LVDS/SPI + LCL + ADS122C04",
        "noip_sub": "تسلسل +1.8 V → +3.3 V → +3.3 V_PIX (>10 µs) | 8/4/2/1× LVDS (720 Mbps) + SPI ≤10 MHz | مذبذب 72 MHz | Pt1000 (ADS122C04)",
        "noip_notes": [
            "1. مستشعر CMOS onsemi PYTHON 2000 (NOIP1SN2000A-QTI، 1920×1200، 4.8 µm، LCC-84) خلف قناع 5×5 (Ø80/110 µm، H_ap=4.00 mm): ~2.48″.",
            "2. تسلسل تشغيل LCL صارم: vdd_18 (1.8 V) → >10 µs → vdd_33 (3.3 V) → >10 µs → vdd_pix (3.3 V)؛ الإطفاء بالترتيب العكسي.",
            "3. خطوط 8/4/2/1× LVDS (720 Mbps، 100 Ω) + CLK + SYNC → FPGA القمر؛ SPI رباعي ≤10 MHz (16 ROI)؛ مذبذب 72 MHz + R_IBIAS = 47 kΩ.",
            "4. القدرة 0.37–1.45 W (50 mW استعداد)، T_J = −40…+85 °C: مستشعر Tsensor داخلي (0.75 °C/LSB) + Pt1000 عبر TI ADS122C04 (0x40).",
        ],
        "d_head_noip": "1. رأس المستشعر (NOIP1SN2000A)",
        "d_lvds_bus": "2. LVDS (100 Ω) + SPI ≤10 MHz + 72 MHz",
        "d_seq_lcl": "3. مسلسل التغذية و LCL (SEL)",
        "d_fpga": "FPGA القمر",
        "d_notes_noip": "ملاحظات هندسية (NOIP1SN2000A-QTI CMOS 2.3MP + LVDS + LCL):",
    },
    "FA": {
        "as_title": "شماتیک الکتریکی (E3): 4× ams OSRAM AS7331-AQF (هرم UV) + Pt1000",
        "as_sub": "گذرگاه واحد I²C 400 kHz (0x74..0x77، بدون MUX!) + ISO1540 + 4× LCL + TI ADS122C04 برای Pt1000",
        "as_notes": [
            "1. چهار آدرس مستقل I²C A1/A0 (0x74..0x77) روی یک گذرگاه — بدون نیاز به مالتی‌پلکسر I²C!",
            "2. چهار کلید LCL مستقل (10 mA، وقفه 200 ms) برای SEL؛ پنجره‌های KU-1 (UVC 240–280 nm، آلبدو صفر).",
            "3. کانال نسبتی Pt1000: TI ADS122C04 (I²C 0x40)، IDAC1 = 250 µA → R_REF 2.49 kΩ → Pt1000.",
            "4. همگام‌سازی نوردهی: خطوط مشترک SYN و READY (64 ms، GAIN 128×) برای نمونه‌برداری همزمان ۴ وجه.",
        ],
        "veml_title": "شماتیک الکتریکی (E3): حسگر دیجیتال 4× VEML4031 (I²C) + Pt1000",
        "veml_sub": "دو گذرگاه I²C 100/400 kHz (0x29/0x10) + ISO1540 + 4× LCL (SEL) + TI ADS122C04 برای Pt1000",
        "veml_notes": [
            "1. دو گذرگاه ایزوله I²C (I²C_X و I²C_Y) از طریق ISO1540 از تداخل آدرس (0x29 و 0x10) جلوگیری می‌کند.",
            "2. حفاظت SEL (LEO ۵ ساله): چهار کلید LCL (10 mA، وقفه 200 ms) کانال معیوب را جداگانه ریست می‌کند.",
            "3. کانال نسبتی Pt1000: TI ADS122C04 (I²C 0x40)، IDAC1 250 µA → R_REF 2.49 kΩ → Pt1000 (0805).",
            "4. پنجره‌های سریم Ø11×2 mm با تضعیف‌کننده ND 0.25 شمارنده‌های ۱۶ بیتی را زیر اشباع AM0 نگه می‌دارد.",
        ],
        "tags": {
            0: "4× OPR2101 (۴ شکاف)",
            1: "4× OPR2101 (مرکز جرم 6 px)",
            3: "Hamamatsu S5980 (چهارربع)",
            4: "FD-19KK (چهارربع TO-Can)",
            5: "Toshiba TCD1254GFG (CCD N)",
            7: "4× VEMD5510FX01 (۴ شکاف V(λ))",
        },
        "ccd_title": "شماتیک الکتریکی (E3): {tag} — بافر OS OPA350 + OPA388 + {adc}",
        "ccd_sub": "تغذیه 4.0V/3.3V | 2500 px (φM=2 MHz) | بافر OPA350 + LPF OPA388 | ADC: {chip}",
        "ccd_notes_base": [
            "1. خروجی ویدیو OS (Pin 1): ولتاژفالوور OPA350 + فیلتر OPA388 LPF → ADC سریع MCU (1–2 MSPS).",
            "2. درایورهای 74HC04 با مقاومت 33 Ω لبه‌های تیز برای φM (2 MHz)، SH و ICG بدون نوسان فراهم می‌کنند.",
            "3. کنترل حرارتی (−25…+60 °C): Pt1000 + میکروهیتر 1206 22 Ω با کنترل PWM زیر −15 °C.",
        ],
        "ccd_note_spi": "4. رابط SPI: TI ADS124S08 (24 بیت، CRC-8) برای Pt1000، ریل‌های VAD/VDD و جریان هیتر.",
        "ccd_note_i2c": "4. رابط I²C: جفت TI ADS122C04 (0x40 + 0x41) برای Pt1000، تله‌متری تغذیه و هیتر.",
        "ana_title": "شماتیک الکتریکی (E3): {tag} — 4× TIA OPA388 + LPF + {adc}",
        "ana_sub": "تغذیه +3.3V | مد فتوولتائیک VR=0V (VMID=1.65V) | 4× TIA OPA388 | ADC: {chip} + Pt1000",
        "ana_notes_base": [
            "1. سازگاری خودکار کاتد/آند مشترک: مرجع مجازی VMID = +1.650 V (بافر OPA388) ولتاژ VR = 0 V را تثبیت می‌کند.",
            "2. مقادیر یکسان Rf = 1.00 kΩ (0.1%) و Cf = 10 nF C0G برای تمام فتودیودها؛ مقیاس‌دهی با PGA داخلی.",
            "3. حذف تداخل Pt1000: منبع IDAC1 (250 µA) فقط در چرخه دماسنجی (1–5 Hz) روشن می‌شود.",
        ],
        "ana_note_spi": "4. رابط SPI: TI ADS124S08 (24 بیت، ۱۲ کانال، PGA 1–128×، CRC-8) برای 4× TIA + Pt1000.",
        "ana_note_i2c": "4. رابط I²C: 2× TI ADS122C04 (0x40 برای 4× TIA، و 0x41 برای Pt1000 و تله‌متری تغذیه).",
        "d_head_as": "1. هرم UV (4× AS7331-AQF)",
        "d_head_veml": "1. هد حسگر (4× VEML4031)",
        "d_iso_as": "2. ایزولاتور I²C واحد و 4× LCL",
        "d_iso_veml": "2. ایزولاتورهای I²C و 4× LCL (SEL)",
        "d_pt": "3. طبقه نسبتی Pt1000",
        "d_adc": "4. مبدل ADC I²C U3 — TI ADS122C04",
        "d_mcu": "5. MCU ماهواره",
        "d_pwr": "6. تغذیه +3.3 V",
        "d_notes_as": "نکات طراحی (4× AS7331-AQF UV ضدآلبدو + ADS122C04):",
        "d_notes_veml": "نکات طراحی (4× VEML4031 + I²C + ADS122C04):",
        "a_head": "1. هد حسگر (خارجی)",
        "a_com": "COM (کاتد/آند)",
        "a_tia": "2. حفاظت ESD + 4× TIA (OPA388 Zero-Drift)",
        "a_vmid": "3. مرجع مجازی VMID = 1.650 V (U2 OPA388)",
        "a_pt": "4. کانال نسبتی Pt1000 (HIGH-SIDE R_REF)",
        "a_adc_spi": "5. مبدل ADC 24-BIT U3 — TI ADS124S08",
        "a_adc_i2c": "5. مبدل‌های I²C — 2× TI ADS122C04",
        "a_mcu": "6. MCU ماهواره",
        "a_pwr": "7. تغذیه و LCL",
        "a_sel": "SEL (۵ سال)",
        "a_notes": "اصول کلیدی شماتیک (OPA388 + ADC + Pt1000):",
        "noip_title": "شماتیک الکتریکی (E3): NOIP1SN2000A-QTI (CMOS 2D) + LVDS/SPI + LCL + ADS122C04",
        "noip_sub": "توالی +1.8 V → +3.3 V → +3.3 V_PIX (>10 µs) | 8/4/2/1× LVDS (720 Mbps) + SPI ≤10 MHz | اسیلاتور 72 MHz | Pt1000 (ADS122C04)",
        "noip_notes": [
            "1. حسگر CMOS onsemi PYTHON 2000 (NOIP1SN2000A-QTI، 1920×1200، 4.8 µm، LCC-84) پشت ماسک 5×5 (Ø80/110 µm، H_ap=4.00 mm): ~2.48″.",
            "2. توالی سخت‌گیرانه LCL: vdd_18 (1.8 V) → >10 µs → vdd_33 (3.3 V) → >10 µs → vdd_pix (3.3 V)؛ خاموش‌کردن به ترتیب معکوس.",
            "3. خطوط 8/4/2/1× LVDS (720 Mbps، 100 Ω) + CLK + SYNC → FPGA فضاپیما؛ SPI چهارسیمه ≤10 MHz (16 ROI)؛ 72 MHz + R_IBIAS = 47 kΩ.",
            "4. توان 0.37–1.45 W (50 mW آماده‌باش)، T_J = −40…+85 °C: حسگر داخلی Tsensor (0.75 °C/LSB) + Pt1000 از طریق TI ADS122C04 (0x40).",
        ],
        "d_head_noip": "1. سر حسگر (NOIP1SN2000A)",
        "d_lvds_bus": "2. LVDS (100 Ω) + SPI ≤10 MHz + 72 MHz",
        "d_seq_lcl": "3. توالی‌سنج تغذیه و LCL (SEL)",
        "d_fpga": "FPGA فضاپیما",
        "d_notes_noip": "نکات مهندسی (NOIP1SN2000A-QTI CMOS 2.3MP + LVDS + LCL):",
    },
}


def get_circuit_schematic_spec(sensor_idx, adc_interface, lang):
    """Return structured metadata, ADC selection, and notes for the generated E3 schematic."""
    si = SCHEMATIC_I18N.get(lang, SCHEMATIC_I18N["EN"])
    is_digital = (sensor_idx in (2, 6, 8))
    eff_iface = ("LVDS" if sensor_idx == 8 else "I2C") if is_digital else ("I2C" if adc_interface == "I2C" else "SPI")

    if sensor_idx == 8:
        return {
            "is_digital": True,
            "effective_interface": "LVDS",
            "adc_chip": "LVDS 720Mbps + SPI + ADS122C04 (Pt1000)",
            "title": si["noip_title"],
            "subtitle": si["noip_sub"],
            "pga_hint": "NOIP1SN2000A: On-chip 10-bit ADC (8/4/2/1× LVDS) | Pt1000: PGA 1× (250 µA)",
            "notes": list(si["noip_notes"]),
        }

    if sensor_idx == 6:
        return {
            "is_digital": True,
            "effective_interface": "I2C",
            "adc_chip": "TI ADS122C04 (I²C, 0x40)",
            "title": si["as_title"],
            "subtitle": si["as_sub"],
            "pga_hint": "AS7331 UVC: GAIN 128×, 64 ms | Pt1000: PGA 1× (250 µA)",
            "notes": list(si["as_notes"]),
        }

    if is_digital:
        return {
            "is_digital": True,
            "effective_interface": "I2C",
            "adc_chip": "TI ADS122C04 (I²C, 0x40)",
            "title": si["veml_title"],
            "subtitle": si["veml_sub"],
            "pga_hint": "Pt1000: PGA 1× (IDAC1 250 µA, R_REF 2.49 kΩ)",
            "notes": list(si["veml_notes"]),
        }

    pga_map = {
        0: "OPR2101 (4-slit): PGA 4× / 8× (Rf = 1.00 kΩ)",
        1: "OPR2101 (6-px): PGA 8× / 16× + MUX 16:4 (GPIO0..3)",
        3: "Hamamatsu S5980: PGA 1× / 2× (Imax ~ 0.90 mA)",
        4: "FD-19KK: PGA 4× / 8× (Imax ~ 0.36 mA, T ≤ +60°C)",
        5: "TCD1254GFG: OS Video 0–1.0V (PGA 1×/2×, fM=2MHz)",
        7: "4× VEMD5510FX01 (V(λ)): PGA 1× / 2× (Rf = 3.30 kΩ, Imax ~ 0.45 mA)",
    }
    adc_chip = "TI ADS124S08 (SPI, TQFP-32)" if eff_iface == "SPI" else "2× TI ADS122C04 (I²C, 0x40 + 0x41)"
    adc_short = "ADS124S08 (SPI)" if eff_iface == "SPI" else "2× ADS122C04 (I²C)"
    tag = si["tags"][sensor_idx]
    if sensor_idx == 5:
        return {
            "is_digital": False,
            "effective_interface": eff_iface,
            "adc_chip": adc_chip,
            "title": si["ccd_title"].format(tag=tag, adc=adc_short),
            "subtitle": si["ccd_sub"].format(chip=adc_chip),
            "pga_hint": pga_map[5],
            "notes": list(si["ccd_notes_base"]) + [si["ccd_note_spi"] if eff_iface == "SPI" else si["ccd_note_i2c"]],
        }
    return {
        "is_digital": False,
        "effective_interface": eff_iface,
        "adc_chip": adc_chip,
        "title": si["ana_title"].format(tag=tag, adc=adc_short),
        "subtitle": si["ana_sub"].format(chip=adc_chip),
        "pga_hint": pga_map[sensor_idx],
        "notes": list(si["ana_notes_base"]) + [si["ana_note_spi"] if eff_iface == "SPI" else si["ana_note_i2c"]],
    }


def draw_circuit_schematic(draw_api, sensor_idx, adc_interface, lang, w, h):
    """
    Draw the full Electrical Circuit Schematic (E3) scaled cleanly from a 1200x760 grid
    into either Tkinter Canvas (`TkCanvasDrawAdapter`) or Vector PDF (`PdfDrawAdapter`).
    """
    si = SCHEMATIC_I18N.get(lang, SCHEMATIC_I18N["EN"])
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

    if sensor_idx == 8:
        box(22, 82, 236, 520, "#0D0D0D", "#FFFFFF", 1.3)
        txt(140, 102, si["d_head_noip"], "#FFD700", 10.8, True, "center")
        txt(140, 118, "PYTHON 2000 · LCC-84 · 5×5 Mask", "#66D9EF", 8.8, False, "center")

        cmos_rows = [
            ("LVDS DOUT[7:0] P/N", "8/4/2/1× 720 Mbps + CLK + SYNC", 156, "#66D9EF"),
            ("4-Wire SPI (≤10 MHz)", "SCK / MOSI / MISO / SS_N (3.3V)", 234, "#FFD700"),
            ("CLK_PLL & Triggers", "72 MHz Osc · RST_N · TRIG[2:0]", 312, "#66D9EF"),
            ("Rails + R_IBIAS 47kΩ", "1.8V -> 3.3V -> 3.3V_PIX (>10µs)", 390, "#FF2E2E"),
        ]
        for name, sub, cy, col in cmos_rows:
            box(36, cy - 24, 186, 48, "#161616", col, 1.2)
            txt(129, cy - 5, name, "#FFFFFF", 9.6, True, "center")
            txt(129, cy + 12, sub, col, 7.8, False, "center")
            ln(222, cy, 294, cy, col, 1.4)
            dot(294, cy, col, 2.8)

        box(36, 444, 186, 38, "#141414", "#66D9EF", 1.0)
        txt(129, 460, "On-chip Tsensor (SPI)", "#66D9EF", 8.8, True, "center")
        txt(129, 474, "0.75 °C/LSB · T_J ≤ +85 °C", "#D4D4D4", 7.8, False, "center")

        box(36, 496, 186, 54, "#241B00", "#FFD700", 1.2)
        txt(129, 516, "Pt1000 (0805 RTD)", "#FFD700", 10.0, True, "center")
        txt(129, 534, "763..1480 Ω (-40..+85°C)", "#E5E5E5", 8.6, False, "center")
        ln(222, 514, 294, 514, "#FFD700", 1.4)
        ln(222, 534, 294, 534, "#FFFFFF", 1.2)
        dot(294, 514, "#FFD700", 2.8)
        dot(294, 534, "#FFFFFF", 2.8)

        ln(272, 82, 272, 608, "#FF2E2E", 1.1, dashed=True)
        box(282, 118, 48, 466, "#121212", "#666666", 1.0)
        txt(306, 134, "J1 40p", "#FFD700", 9.4, True, "center")
        txt(306, 148, "100Ω", "#66D9EF", 7.8, False, "center")
        txt(306, 574, "SHLD", "#FF2E2E", 8.2, True, "center")

        box(350, 82, 344, 224, "#0D0D0D", "#66D9EF", 1.3)
        txt(522, 102, si["d_lvds_bus"], "#66D9EF", 10.2, True, "center")
        box(368, 122, 308, 76, "#141414", "#66D9EF", 1.1)
        txt(522, 139, "10× LVDS Diff Pairs (8 Data + CLK + SYNC)", "#66D9EF", 8.8, True, "center")
        ln(330, 156, 384, 156, "#66D9EF", 1.4)
        resistor(384, 162, 42, 11, "#66D9EF")
        txt(405, 151, "100 Ω", "#D4D4D4", 8.0, False, "center")
        box(444, 148, 178, 36, "#102028", "#66D9EF", 1.0)
        txt(533, 163, "TIA/EIA-644 · 720 Mbps DDR", "#FFFFFF", 8.3, True, "center")
        txt(533, 176, "10-bit · 16 ROI · 180–230 fps", "#66D9EF", 7.8, False, "center")
        ln(426, 162, 444, 162, "#66D9EF", 1.3)
        ln(622, 166, 718, 166, "#66D9EF", 1.5)

        box(368, 210, 308, 82, "#141414", "#FFD700", 1.1)
        txt(522, 226, "4-Wire SPI (≤10 MHz) + 72 MHz Osc + RST_N", "#FFD700", 8.8, True, "center")
        ln(330, 234, 384, 234, "#FFD700", 1.3)
        ln(330, 312, 358, 312, "#66D9EF", 1.2)
        ln(358, 312, 358, 266, "#66D9EF", 1.2)
        ln(358, 266, 384, 266, "#66D9EF", 1.2)
        resistor(384, 246, 36, 10, "#FFD700")
        txt(402, 237, "33 Ω", "#D4D4D4", 7.8, False, "center")
        box(436, 236, 224, 44, "#1E1800", "#FFD700", 1.0)
        txt(548, 252, "72 MHz LVCMOS Osc (≤20 ps jitter)", "#FFFFFF", 8.1, True, "center")
        txt(548, 268, "SPI 9b Addr / 16b Data · 16× ROI", "#FFD700", 7.8, False, "center")
        ln(420, 246, 436, 246, "#FFD700", 1.3)
        ln(660, 256, 718, 256, "#FFD700", 1.5)

        box(350, 318, 344, 114, "#1A0808", "#FF2E2E", 1.3)
        txt(522, 336, si["d_seq_lcl"], "#FFD700", 10.0, True, "center")
        ln(330, 390, 368, 390, "#FF2E2E", 1.4)
        box(368, 350, 308, 34, "#2B0000", "#FF2E2E", 1.0)
        txt(522, 371, "1) vdd_18 (1.8V) -> >10µs -> 2) vdd_33 (3.3V) -> >10µs -> 3) vdd_pix", "#FFFFFF", 7.9, True, "center")
        box(368, 390, 308, 32, "#141010", "#FFD700", 1.0)
        txt(522, 410, "3× LCL (SEL) · Ptot 0.37–1.45 W · Standby 50 mW · R_IBIAS 47 kΩ", "#FFD700", 7.8, False, "center")
        ln(676, 368, 1020, 368, "#FF2E2E", 1.3)

        box(350, 444, 344, 158, "#0D0D0D", "#FFD700", 1.3)
        txt(522, 464, si["d_pt"], "#FFD700", 10.5, True, "center")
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

        box(718, 82, 260, 266, "#10141A", "#66D9EF", 1.5)
        txt(848, 104, "4A. LVDS RX & CoG CORE", "#66D9EF", 10.6, True, "center")
        txt(848, 122, "10-bit Deserializer · CRC-10 Check", "#D4D4D4", 8.5, False, "center")
        box(734, 140, 228, 58, "#0B1218", "#66D9EF", 1.0)
        txt(848, 160, "8/4/2/1× LVDS -> 1920×1200", "#FFFFFF", 8.8, True, "center")
        txt(848, 179, "5×5 Coded Mask (25 Spots CoG)", "#66D9EF", 8.2, False, "center")
        box(734, 210, 228, 56, "#141414", "#FFD700", 1.0)
        txt(848, 229, "SPI Controller + AEC / ROI", "#FFD700", 8.8, True, "center")
        txt(848, 248, "σ_25 ≈ 2.48″ (1σ) · FOV ±36°×±19.7°", "#E5E5E5", 8.0, False, "center")
        txt(848, 294, "Output: Sun Vector S(α, β) + Status", "#FFFFFF", 8.3, True, "center")
        txt(848, 316, "SpaceWire / CAN / RS-422 Telemetry", "#B8B8B8", 8.0, False, "center")
        ln(978, 166, 1020, 166, "#66D9EF", 1.5)
        ln(978, 246, 1020, 246, "#FFD700", 1.5)

        box(718, 366, 260, 236, "#10141A", "#FFD700", 1.5)
        txt(848, 388, si["d_adc"], "#FFD700", 11.0, True, "center")
        txt(848, 406, "TSSOP-16 · 24-bit · I²C Addr 0x40", "#D4D4D4", 8.8, False, "center")
        txt(848, 422, "2× IDAC · PGA 1–128× · CRC-16", "#B8B8B8", 8.5, False, "center")
        txt(728, 464, "REFP / AIN0 (IDAC1)", "#FFD700", 8.8, True)
        txt(728, 492, "REFN / AIN1 (PT+)", "#FFD700", 8.8, True)
        txt(728, 518, "AIN2 (PT- / AGND)", "#FFFFFF", 8.8, False)
        txt(728, 544, "AIN3 (VDD_18 / 2)", "#B8B8B8", 8.8, False)
        ln(694, 514, 718, 490, "#FFD700", 1.4)
        ln(694, 534, 718, 516, "#FFFFFF", 1.2)
        ln(978, 458, 1020, 458, "#FFD700", 1.5)
        ln(978, 486, 1020, 486, "#FFD700", 1.5)
        ln(978, 514, 1020, 514, "#FF2E2E", 1.2)
        txt(972, 461, "SDA", "#FFD700", 8.8, True, "right")
        txt(972, 489, "SCL", "#FFD700", 8.8, True, "right")
        txt(972, 517, "DRDY#", "#FF2E2E", 8.8, True, "right")

        box(1020, 82, 158, 344, "#0D0D0D", "#FFFFFF", 1.3)
        txt(1099, 104, f"5. {si['d_fpga']}", "#FFD700", 10.6, True, "center")
        txt(1099, 122, "RTG4 / PolarFire / Zynq", "#D4D4D4", 8.5, False, "center")
        txt(1099, 168, "LVDS RX (720 Mbps)", "#66D9EF", 8.6, True, "center")
        txt(1099, 192, "25-Spot Centroid", "#FFFFFF", 8.4, False, "center")
        txt(1099, 248, "SPI Master ≤10 MHz", "#FFD700", 8.6, True, "center")
        txt(1099, 272, "ROI + AEC + Tsensor", "#D4D4D4", 8.2, False, "center")
        txt(1099, 368, "SEQ_EN[1..3] (LCL)", "#FF2E2E", 8.4, True, "center")
        txt(1099, 392, "LCL_FLT[1..3]", "#FF2E2E", 8.2, False, "center")

        box(1020, 440, 158, 162, "#1A0808", "#FF2E2E", 1.3)
        txt(1099, 462, "6. PWR +1.8 / +3.3 V", "#FFD700", 9.6, True, "center")
        txt(1099, 486, "I²C -> ADS122C04 (Pt)", "#FFD700", 8.4, True, "center")
        txt(1099, 510, "LDO1: vdd_18 (140mA)", "#66D9EF", 8.2, False, "center")
        txt(1099, 530, "LDO2: vdd_33 (355mA)", "#FFFFFF", 8.2, False, "center")
        txt(1099, 550, "LDO3: vdd_pix (10mA)", "#FFD700", 8.2, False, "center")
        txt(1099, 574, "Seq >10 µs (Up & Dn)", "#FF2E2E", 8.2, True, "center")

        box(22, 616, 1156, 126, "#0E0E0E", "#FFD700", 1.1)
        txt(36, 636, si["d_notes_noip"], "#FFD700", 10.0, True)
        for idx_n, n_txt in enumerate(spec["notes"]):
            txt(36, 658 + idx_n * 20, n_txt, "#E8E8E8", 9.0, False)
        return

    if spec["is_digital"]:
        is_as = (sensor_idx == 6)
        box(22, 82, 236, 520, "#0D0D0D", "#FFFFFF", 1.3)
        head_d_title = si["d_head_as"] if is_as else si["d_head_veml"]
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
        txt(522, 102, si["d_iso_as"] if is_as else si["d_iso_veml"], "#FFD700", 10.5, True, "center")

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
        txt(551, 228, "LCL #1, #2 (10 mA / 200 ms) -> +X, +Y" if is_as else "2× LCL (10 mA / 200 ms) -> VDD_X1,X2", "#FFFFFF", 8.2, False, "center")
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
        txt(551, 376, "LCL #3, #4 (10 mA / 200 ms) -> -X, -Y" if is_as else "2× LCL (10 mA / 200 ms) -> VDD_Y1,Y2", "#FFFFFF", 8.2, False, "center")
        ln(422, 316, 444, 316, "#FFD700" if is_as else "#FF2E2E", 1.3)
        ln(576, 322, 1020, 322, "#FFD700" if is_as else "#FF2E2E", 1.5)

        box(350, 444, 344, 158, "#0D0D0D", "#FFD700", 1.3)
        txt(522, 464, si["d_pt"], "#FFD700", 10.5, True, "center")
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
        txt(848, 388, si["d_adc"], "#FFD700", 11.0, True, "center")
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
        txt(1099, 104, si["d_mcu"], "#FFD700", 11.0, True, "center")
        txt(1099, 122, "STM32 / 1906ВМ", "#D4D4D4", 9.0, False, "center")
        txt(1099, 184, "I²C1 (0x74..0x77)" if is_as else "I²C1 (X-Axis)", "#D699FF" if is_as else "#FFD700", 9.0, True, "center")
        txt(1099, 326, "SYNCH / READY" if is_as else "I²C2 (Y-Axis)", "#FFD700" if is_as else "#FF2E2E", 9.0, True, "center")
        txt(1099, 382, "LCL_EN[1..4]", "#FFFFFF", 8.6, False, "center")
        txt(1099, 400, "LCL_FLT[1..4]", "#FF2E2E", 8.6, False, "center")

        box(1020, 440, 158, 162, "#1A0808", "#FF2E2E", 1.3)
        txt(1099, 462, si["d_pwr"], "#FFD700", 10.0, True, "center")
        txt(1099, 486, "I²C -> ADS122C04", "#FFD700", 8.8, True, "center")
        txt(1099, 512, "+3.3V -> FB1 600Ω", "#FFFFFF", 8.6, False, "center")
        txt(1099, 536, "10 µF + 4× 100 nF", "#D4D4D4", 8.4, False, "center")
        txt(1099, 562, "AVDD / DVDD 3.3V", "#FF2E2E", 8.8, True, "center")

        box(22, 616, 1156, 126, "#0E0E0E", "#FFD700", 1.1)
        note_hdr = si["d_notes_as"] if is_as else si["d_notes_veml"]
        txt(36, 636, note_hdr, "#FFD700", 10.0, True)
        for idx_n, n_txt in enumerate(spec["notes"]):
            txt(36, 658 + idx_n * 20, n_txt, "#E8E8E8", 9.0, False)
        return

    # ANALOG SENSORS (OPR2101 / S5980 / FD-19KK / TCD1254GFG / VEMD5510FX01 + Pt1000)
    ch_labels = {
        0: ["CH1 (X+ OPR1)", "CH2 (X- OPR2)", "CH3 (Y+ OPR3)", "CH4 (Y- OPR4)"],
        1: ["CH1 (X_PRI MUX)", "CH2 (Y_PRI MUX)", "CH3 (X_RED MUX)", "CH4 (Y_RED MUX)"],
        3: ["CH1 (Quad A)", "CH2 (Quad B)", "CH3 (Quad C)", "CH4 (Quad D)"],
        4: ["CH1 (Quad A, K1)", "CH2 (Quad B, K2)", "CH3 (Quad C, K3)", "CH4 (Quad D, K4)"],
        5: ["CH1 (CCD OS Video)", "CH2 (Dark Ref OS)", "CH3 (SH / ICG / fM)", "CH4 (Heater 22 Ω)"],
        7: ["CH1 (X+ VEMD1)", "CH2 (X- VEMD2)", "CH3 (Y+ VEMD3)", "CH4 (Y- VEMD4)"],
    }[sensor_idx]
    head_sub = {
        0: "4× OPR2101 (4-Slit)",
        1: "4× OPR2101 (24 PIN + MUX)",
        3: "Hamamatsu S5980",
        4: "FD-19KK gr. A/B (TO-Can)",
        5: "Toshiba TCD1254GFG (2500 px)",
        7: "4× Vishay VEMD5510FX01 (V(λ))",
    }[sensor_idx]
    rf_val = "3.30k" if sensor_idx == 7 else "1.00k"
    rf_bw = "4.82kHz" if sensor_idx == 7 else "15.9kHz"

    box(20, 82, 186, 518, "#0D0D0D", "#FFFFFF", 1.3)
    txt(113, 102, si["a_head"], "#FFD700", 10.5, True, "center")
    txt(113, 118, head_sub, "#B8B8B8", 8.5, False, "center")

    ch_y = [176, 250, 314, 378]
    for idx_c, lbl in enumerate(ch_labels):
        cy = ch_y[idx_c]
        box(32, cy - 22, 152, 42, "#1A0808", "#FF2E2E", 1.1)
        txt(108, cy - 5, lbl, "#FFFFFF", 9.0, True, "center")
        sub_ch = (
            ("OPA350 Buf / 74HC04" if idx_c < 3 else "1206 Shadow Heater")
            if sensor_idx == 5
            else ("6×PIN -> MUX (VR=0V)" if sensor_idx == 1 else "PIN PD (VR = 0 V)")
        )
        txt(108, cy + 12, sub_ch, "#FFD700", 8.0, False, "center")
        ln(184, cy, 242, cy, "#FFD700", 1.3)
        dot(242, cy, "#FFD700", 2.6)

    box(32, 428, 152, 34, "#141414", "#FFFFFF", 1.0)
    txt(108, 448, "AGND / CCD_GND" if sensor_idx == 5 else si["a_com"], "#FFFFFF", 8.5, True, "center")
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
    txt(494, 100, si["a_tia"], "#FFD700", 10.2, True, "center")
    txt(494, 115, f"TIA: Rf={rf_val} 0.1%, Cf=10nF ({rf_bw}) | LPF OPA388: 1.0k/47nF (3.4kHz)", "#D4D4D4", 8.0, False, "center")

    # CH1 Detailed TIA + Active LPF on OPA388
    ln(278, ch_y[0], 314, ch_y[0], "#FFD700", 1.3)
    box(314, ch_y[0] - 11, 44, 22, "#2B0000", "#FF2E2E", 1.0)
    txt(336, ch_y[0] + 2, "D1 ESD", "#FFFFFF", 7.5, True, "center")
    ln(358, ch_y[0], 402, ch_y[0], "#FFD700", 1.3)
    ln(380, ch_y[0], 380, 138, "#FFD700", 1.1)
    ln(380, 138, 404, 138, "#FFD700", 1.1)
    resistor(404, 138, 38, 10, "#FFD700")
    txt(423, 128, f"Rf1 {rf_val}", "#FFD700", 7.6, True, "center")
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
    txt(634, ch_y[0] + 31, "U4A OPA388 (LPF)", "#FF2E2E", 7.4, True, "center")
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
        txt(448, cy - 4, f"U1{ch_let} OPA388 (TIA CH{ch_num})", "#FFD700", 8.2, True, "center")
        txt(448, cy + 10, f"Rf={rf_val}, Cf=10nF | (+)→VMID", "#D4D4D4", 7.3, False, "center")
        ln(520, cy, 540, cy, "#FFD700", 1.3)
        box(540, cy - 18, 134, 36, "#200808", "#FF2E2E", 1.1)
        txt(607, cy - 4, f"U4{ch_let} OPA388 (LPF)", "#FF2E2E", 8.2, True, "center")
        txt(607, cy + 10, "1.0k / 47nF C0G (3.4kHz)", "#E5E5E5", 7.3, False, "center")
        ln(674, cy, 718, cy, "#FFD700", 1.4)

    # 3. VMID Buffer U2 (OPA388)
    box(296, 418, 396, 78, "#0D0D0D", "#FFFFFF", 1.2)
    txt(494, 435, si["a_vmid"], "#FFD700", 9.6, True, "center")
    txt(494, 456, "AVDD (+3.3V) -[R9 10.0k 0.1%]-+-[R10 10.0k 0.1%]- AGND", "#FFFFFF", 8.4, False, "center")
    txt(494, 476, "C9 100nF -> U2 (OPA388) + R11 10Ω / C11 100nF -> VMID = 1.650V", "#66D9EF", 8.4, True, "center")
    ln(278, 445, 296, 445, "#FFFFFF", 1.4)
    ln(692, 445, 718, 445, "#FFFFFF", 1.5)

    # 4. Ratiometric Pt1000 Channel
    box(296, 506, 396, 94, "#0D0D0D", "#FFD700", 1.2)
    txt(494, 523, si["a_pt"], "#FFD700", 9.4, True, "center")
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
        txt(852, 104, si["a_adc_spi"], "#FFD700", 10.6, True, "center")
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
        txt(852, 104, si["a_adc_i2c"], "#66D9EF", 10.6, True, "center")
        txt(852, 122, "2× TSSOP-16 · 24-bit · I²C 1 MHz · CRC-16", "#D4D4D4", 8.2, False, "center")
        box(730, 140, 244, 258, "#0C0F14", "#FFD700", 1.2)
        txt(852, 158, "U3A — ADS122C04 (Addr 0x40)", "#FFD700", 9.0, True, "center")
        txt(852, 173, "4× TIA/LPF · PGA 1–128× · Vref 2.048V", "#B8B8B8", 7.6, False, "center")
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
    txt(1102, 104, si["a_mcu"], "#FFD700", 10.5, True, "center")
    txt(1102, 124, "STM32 / 1906ВМ", "#D4D4D4", 8.8, False, "center")
    if spec["effective_interface"] == "SPI":
        txt(1102, 152, "SPI + CRC-8", "#FFD700", 9.0, True, "center")
        txt(1102, 220, "SCLK / MOSI / MISO", "#FFFFFF", 8.0, False, "center")
        txt(1102, 244, "CS# / DRDY# / RST#", "#FF2E2E", 8.0, False, "center")
        txt(1102, 354, "Alt. I²C: 2× ADS122C04", "#B8B8B8", 7.8, False, "center")
    else:
        txt(1102, 152, "I²C 1 MHz + CRC-16", "#66D9EF", 9.0, True, "center")
        txt(1102, 220, "SDA / SCL (0x40,0x41)", "#FFFFFF", 8.0, False, "center")
        txt(1102, 244, "DRDY_A# / DRDY_B#", "#FF2E2E", 8.0, False, "center")
        txt(1102, 354, "Alt. SPI: ADS124S08", "#B8B8B8", 7.8, False, "center")

    box(1026, 414, 152, 186, "#1A0808", "#FF2E2E", 1.3)
    txt(1102, 434, si["a_pwr"], "#FFD700", 10.0, True, "center")
    txt(1102, 456, si["a_sel"], "#B8B8B8", 8.2, False, "center")
    txt(1102, 480, "+3.3 V BUS", "#FFFFFF", 8.8, True, "center")
    txt(1102, 500, "LCL 30 mA / 200 ms", "#FFD700", 8.2, False, "center")
    txt(1102, 520, "FB1 600Ω + 10 µF", "#D4D4D4", 8.0, False, "center")
    txt(1102, 544, "AVDD / DVDD +3.3 V", "#FF2E2E", 8.2, True, "center")
    ln(986, 554, 1026, 554, "#FF2E2E", 1.5)
    dot(1026, 554, "#FF2E2E", 2.8)

    box(20, 616, 1158, 126, "#0E0E0E", "#FFD700", 1.1)
    txt(34, 636, si["a_notes"], "#FFD700", 10.0, True)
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

    def __init__(self, pdf, ox, oy, theme="dark", remap_theme=False):
        self.pdf = pdf
        self.ox = ox
        self.oy = oy
        self.theme = theme
        self.remap_theme = remap_theme

    @staticmethod
    def _hex_to_rgb(h):
        h = h.lstrip("#")
        return tuple(int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))

    def _c(self, col):
        return _remap_schematic_color(col, self.theme) if self.remap_theme and col else col

    def clear(self):
        pass

    def rect(self, x, y, w, h, fill="#000000", stroke="#FFFFFF", lw=1.0):
        self.pdf.line_w(lw * 0.7)
        if fill:
            self.pdf.fill_rgb(*self._hex_to_rgb(self._c(fill)))
        if stroke:
            self.pdf.stroke_rgb(*self._hex_to_rgb(self._c(stroke)))
        self.pdf.rect(self.ox + x, self.oy + y, w, h, fill=bool(fill), stroke=bool(stroke))

    def line(self, x1, y1, x2, y2, color="#FFFFFF", lw=1.0, dashed=False):
        self.pdf.line_w(lw * 0.7)
        self.pdf.stroke_rgb(*self._hex_to_rgb(self._c(color)))
        self.pdf.line(self.ox + x1, self.oy + y1, self.ox + x2, self.oy + y2)

    def poly(self, pts, fill="#000000", stroke="#FFFFFF", lw=1.0):
        self.pdf.line_w(lw * 0.7)
        if fill:
            self.pdf.fill_rgb(*self._hex_to_rgb(self._c(fill)))
        if stroke:
            self.pdf.stroke_rgb(*self._hex_to_rgb(self._c(stroke)))
        shifted = [(self.ox + px, self.oy + py) for px, py in pts]
        self.pdf.polygon(shifted, fill=bool(fill), stroke=bool(stroke))

    def circle(self, cx, cy, r, fill="#000000", stroke="#FFFFFF", lw=1.0):
        self.pdf.line_w(lw * 0.7)
        if fill:
            self.pdf.fill_rgb(*self._hex_to_rgb(self._c(fill)))
        if stroke:
            self.pdf.stroke_rgb(*self._hex_to_rgb(self._c(stroke)))
        self.pdf.circle(self.ox + cx, self.oy + cy, r, fill=bool(fill), stroke=bool(stroke))

    def text(self, x, y, txt, color="#FFFFFF", size=9, bold=False, align="left"):
        self.pdf.fill_rgb(*self._hex_to_rgb(self._c(color)))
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
    "DE": [
        ("classification", "Klasse & Aufgabe"),
        ("detector", "Fotodetektor & Hersteller"),
        ("aperture", "Blende / Optische Maske"),
        ("optics", "Fenster, Filter & Albedo"),
        ("fov", "Lineares Sichtfeld (FOV)"),
        ("accuracy", "Genauigkeit & Auflösung"),
        ("spectrum", "Spektral- & Dynamikbereich"),
        ("interface", "Front-End, ADC & SEL-Schutz"),
        ("harness", "Kabelbaum, Stecker & Redund."),
        ("dimensions", "Abmessungen & ca. Masse"),
        ("thermal", "Temperaturbereich & Kontrolle"),
        ("radiation", "LEO-5-Jahres-Beständigkeit"),
    ],
    "FR": [
        ("classification", "Classe et rôle"),
        ("detector", "Photodétecteur et fabricant"),
        ("aperture", "Ouverture / Masque optique"),
        ("optics", "Fenêtre, filtrage et albédo"),
        ("fov", "Champ linéaire (FOV)"),
        ("accuracy", "Précision et résolution"),
        ("spectrum", "Plage spectrale et dynamique"),
        ("interface", "Front-End, CAN et garde SEL"),
        ("harness", "Faisceau, connecteur et réd."),
        ("dimensions", "Encombrement et masse est."),
        ("thermal", "Plage thermique et contrôle"),
        ("radiation", "Tenue LEO 5 ans"),
    ],
    "IT": [
        ("classification", "Classe e ruolo"),
        ("detector", "Fotorivelatore e produttore"),
        ("aperture", "Apertura / Maschera ottica"),
        ("optics", "Finestra, filtri e albedo"),
        ("fov", "Campo lineare (FOV)"),
        ("accuracy", "Precisione e risoluzione"),
        ("spectrum", "Gamma spettrale e dinamica"),
        ("interface", "Front-End, ADC e protezione SEL"),
        ("harness", "Cablaggio, connettore e rid."),
        ("dimensions", "Ingombro e massa stimata"),
        ("thermal", "Gamma termica e controllo"),
        ("radiation", "Resilienza LEO 5 anni"),
    ],
    "ES": [
        ("classification", "Clase y función"),
        ("detector", "Fotodetector y fabricante"),
        ("aperture", "Apertura / Máscara óptica"),
        ("optics", "Ventana, filtrado y albedo"),
        ("fov", "Campo lineal (FOV)"),
        ("accuracy", "Precisión y resolución"),
        ("spectrum", "Rango espectral y dinámico"),
        ("interface", "Front-End, ADC y guarda SEL"),
        ("harness", "Mazo, conector y redundancia"),
        ("dimensions", "Dimensiones y masa est."),
        ("thermal", "Rango térmico y control"),
        ("radiation", "Resistencia LEO 5 años"),
    ],
    "HE": [
        ("classification", "סיווג וייעוד"),
        ("detector", "גלאי אופטי ויצרן"),
        ("aperture", "צמצם / מסכה אופטית"),
        ("optics", "חלון, סינון ואלבדו"),
        ("fov", "שדה ראייה ליניארי (FOV)"),
        ("accuracy", "דיוק ורזולוציה"),
        ("spectrum", "ספקטרום וטווח דינמי"),
        ("interface", "קדם-מגבר, ADC והגנת SEL"),
        ("harness", "צמה, מחבר ויתירות"),
        ("dimensions", "מידות מארז ומסה משוערת"),
        ("thermal", "טווח תרמי ובקרת חום"),
        ("radiation", "עמידות LEO (5 שנים)"),
    ],
    "PL": [
        ("classification", "Klasa i przeznaczenie"),
        ("detector", "Fotodetektor i producent"),
        ("aperture", "Apertura / Maska optyczna"),
        ("optics", "Okno, filtracja i albedo"),
        ("fov", "Liniowe pole widzenia (FOV)"),
        ("accuracy", "Dokładność i rozdzielczość"),
        ("spectrum", "Widmo i zakres dynamiczny"),
        ("interface", "Tor analogowy, ADC i SEL"),
        ("harness", "Wiązka, złącze i redund."),
        ("dimensions", "Wymiary i szac. masa"),
        ("thermal", "Zakres temp. i termokontrola"),
        ("radiation", "Odporność LEO (5 lat)"),
    ],
    "ZH": [
        ("classification", "类别与用途"),
        ("detector", "光电探测器与厂商"),
        ("aperture", "光阑 / 光学掩模"),
        ("optics", "窗口、滤光与反照抑制"),
        ("fov", "线性视场角 (FOV)"),
        ("accuracy", "精度与分辨率"),
        ("spectrum", "光谱与动态范围"),
        ("interface", "前端、ADC 与 SEL 保护"),
        ("harness", "线束、接插件与冗余"),
        ("dimensions", "外形尺寸与估算质量"),
        ("thermal", "工作温区与热控"),
        ("radiation", "LEO 5 年抗辐照能力"),
    ],
    "AR": [
        ("classification", "الفئة والوظيفة"),
        ("detector", "الكاشف الضوئي والشركة المصنعة"),
        ("aperture", "الفتحة / القناع البصري"),
        ("optics", "النافذة والترشيح والانعكاس"),
        ("fov", "مجال الرؤية الخطي (FOV)"),
        ("accuracy", "الدقة والوضوح الزاوي"),
        ("spectrum", "الطيف والمدى الديناميكي"),
        ("interface", "الواجهة التماثلية وADC وحماية SEL"),
        ("harness", "الضفيرة والموصل والاحتياطي"),
        ("dimensions", "الأبعاد والكتلة التقديرية"),
        ("thermal", "النطاق الحراري والتحكم"),
        ("radiation", "التحمل المداري LEO (5 سنوات)"),
    ],
    "FA": [
        ("classification", "رده و کاربری"),
        ("detector", "آشکارساز نوری و سازنده"),
        ("aperture", "روزنه / ماسک نوری"),
        ("optics", "پنجره، فیلتراسیون و آلبدو"),
        ("fov", "میدان دید خطی (FOV)"),
        ("accuracy", "دقت و تفکیک‌پذیری"),
        ("spectrum", "طیف و دامنه دینامیکی"),
        ("interface", "طبقه ورودی، ADC و حفاظت SEL"),
        ("harness", "دسته سیم، کانکتور و افزونگی"),
        ("dimensions", "ابعاد بدنه و جرم تقریبی"),
        ("thermal", "بازه دمایی و کنترل حرارتی"),
        ("radiation", "تاب‌آوری LEO (۵ سال)"),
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
        {
            "idx": 7,
            "short_name": "8. 4× VEMD5510 (V(λ))",
            "full_name": "8. 4× Vishay VEMD5510FX01 — 4-щелевой дифференциальный ТСД (V(λ))",
            "model_code": "FSS-4xVEMD5510-3D",
            "values": {
                "classification": "ТСД (точный двухосный, 4-щелевой «нож», спектр V(λ) 540 нм)",
                "detector": "4× Vishay VEMD5510FX01 (QFN 4.0×5.0×0.9 мм, 7.5 мм², AEC-Q101, ±65°)",
                "aperture": "4 щели 2.00×4.80 мм без фаски на H_ap = 1.90 мм (чистая зона 1.80×3.00 мм)",
                "optics": "2-стекольный стек Ø34 мм: кварц КУ-1 1.5 мм + цериевое стекло 2.5 мм (без ИК-фильтра)",
                "fov": "±25.1° × ±25.1° (чистая линейная зона без фаски, конус бленды ±36°)",
                "accuracy": "≤ 0.03° (~1.49″/LSB при 16-бит), логометрическая инверсия без дрейфа AM0",
                "spectrum": "420–620 нм (пик 540 нм V(λ), без ИК), I_ra = 0.7 мкА @ 100 лк, C_D = 650/950 пФ",
                "interface": "4× ТИУ OPA388 (Rf=3.30 кОм, VR=0 В) + ФНЧ + ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "6-жильный экранированный жгут 2×3 (4× ФД, COM, Pt1000)",
                "dimensions": "44 × 44 × 14.80 мм (фланец 58×44 мм, стенка 4.85 мм), ~45 г (АМг6)",
                "thermal": "−40…+110 °C, термопады катода с 2×2 переходн. отв. + Pt1000 (0805)",
                "radiation": "НОО ≤ 800 км, 5 лет; защита 4.85/4.0 мм + церий 2.5 мм, пассивная головка",
            },
        },
        {
            "idx": 8,
            "short_name": "9. NOIP1SN2000A (2D)",
            "full_name": "9. 1× onsemi NOIP1SN2000A-QTI (PYTHON 2000) — Цифровой 2D ТСД (5×5 маска)",
            "model_code": "DSS-NOIP1SN2000A-3D",
            "values": {
                "classification": "2D ТСД (сверхточный цифровой матричный с кодированной маской 5×5)",
                "detector": "1× onsemi NOIP1SN2000A-QTI (КМОП 1920×1200, 4.8 мкм, глобал. затвор, LCC-84)",
                "aperture": "Неравномерная кодовая маска 5×5 (24× Ø80 мкм + центр Ø110 мкм), H_ap = 4.00 мм",
                "optics": "Стек Ø30 мм: цериевое стекло 3.0 мм + фильтр 500–700 нм + маска ND 3.0 (t_int=1 мс)",
                "fov": "±36.0° (X) × ±19.7° (Y) — все 25 пятен | ±42.1° × ±26.3° (расшир. 9 пятен)",
                "accuracy": "~2.48″ (0.00069°, 1σ) по усреднённому центроиду 25 пятен (0.05 пикс / √25)",
                "spectrum": "400–1000 нм (QE 57% @ 550 нм), 10-бит АЦП, DR 60 дБ, 180–230 кадр/с",
                "interface": "8/4/2/1× LVDS (720 Мбит/с) + SPI ≤10 МГц + 72 МГц + 3× LCL + ADS122C04 (Pt1000)",
                "harness": "40-контактный дифференциальный разъём (100 Ом LVDS + SPI + 3 линии LCL + Pt1000)",
                "dimensions": "64 × 50 × 19.60 мм (монолит АМг6, стенки 5.8 мм + белая бленда), ~98 г",
                "thermal": "−40…+85 °C (T_J), P = 0.37–1.45 Вт (50 мВт деж.), Tsensor (0.75 °C/LSB) + Pt1000",
                "radiation": "НОО ≤ 800 км, 5 лет; церий 3.0 мм, секвенсор LCL (1.8В→3.3В→PIX, пауза >10 мкс)",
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
        {
            "idx": 7,
            "short_name": "8. 4× VEMD5510 (V(λ))",
            "full_name": "8. 4× Vishay VEMD5510FX01 — 4-Slit Differential FSS (V(λ) 540 nm)",
            "model_code": "FSS-4xVEMD5510-3D",
            "values": {
                "classification": "FSS (2-Axis Fine Sun Sensor, 4-Slit Knife-Edge, V(λ) Visible Band)",
                "detector": "4× Vishay VEMD5510FX01 (QFN 4.0×5.0×0.9 mm, 7.5 mm², AEC-Q101, ±65°)",
                "aperture": "4 chamfer-free chrome slits 2.00×4.80 mm at H_ap = 1.90 mm (1.80×3.00 mm zone)",
                "optics": "2-glass Ø34 mm stack: 1.5 mm KU-1 quartz mask + 2.5 mm cerium glass (no IR-cut needed)",
                "fov": "±25.1° × ±25.1° (clean chamfer-free linear zone, ±36° unvignetted cone)",
                "accuracy": "≤ 0.03° (~1.49″/LSB @ 16-bit), ratiometric knife-edge free of AM0 drift",
                "spectrum": "420–620 nm (540 nm V(λ) peak, IR-blind), I_ra = 0.7 µA @ 100 lx, C_D = 650/950 pF",
                "interface": "4× OPA388 TIA (Rf=3.30 kΩ, VR=0 V) + LPF + ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "6-wire shielded 2×3 cable (4× PD, COM, Pt1000)",
                "dimensions": "44 × 44 × 14.80 mm (flange 58×44 mm, 4.85 mm walls), ~45 g (Al 6061-T6)",
                "thermal": "−40…+110 °C, exposed cathode thermal pads (2×2 vias) + 0805 Pt1000",
                "radiation": "LEO ≤ 800 km, 5 yr; 4.85/4.0 mm Al + 2.5 mm cerium shield, passive head",
            },
        },
        {
            "idx": 8,
            "short_name": "9. NOIP1SN2000A (2D)",
            "full_name": "9. 1× onsemi NOIP1SN2000A-QTI (PYTHON 2000) — Digital 2D Coded-Mask DSS",
            "model_code": "DSS-NOIP1SN2000A-3D",
            "values": {
                "classification": "2D DSS (Ultra-Precision Digital CMOS with 5×5 Coded Aperture Mask)",
                "detector": "1× onsemi NOIP1SN2000A-QTI (1920×1200 mono CMOS, 4.8 µm, Global Shutter, LCC-84)",
                "aperture": "5×5 non-uniform Golomb coded mask (24× Ø80 µm + Ø110 µm fiducial), H_ap = 4.00 mm",
                "optics": "Ø30 mm stack: 3.0 mm cerium shield + 500–700 nm IR-cut + ND 3.0 mask (t_int=1 ms)",
                "fov": "±36.0° (X) × ±19.7° (Y) full 25-spot | ±42.1° × ±26.3° extended 9-spot",
                "accuracy": "~2.48″ (0.00069°, 1σ) via 25-spot averaged sub-pixel CoG (0.05 px / √25)",
                "spectrum": "400–1000 nm (QE 57% @ 550 nm), 10-bit on-chip ADC, 60 dB DR, 180–230 fps",
                "interface": "8/4/2/1× LVDS (720 Mbps) + SPI ≤10 MHz + 72 MHz osc + 3× LCL + ADS122C04 (Pt1000)",
                "harness": "Rear 40-pin differential mezzanine connector (100 Ω LVDS + SPI + 3× LCL + Pt1000)",
                "dimensions": "64 × 50 × 19.60 mm (monolithic Al 6061-T6, 5.8 mm walls + white bezel), ~98 g",
                "thermal": "−40…+85 °C (T_J), P = 0.37–1.45 W (50 mW stby), Tsensor (0.75 °C/LSB) + Pt1000",
                "radiation": "LEO ≤ 800 km, 5 yr; 3.0 mm cerium glass, 3-rail LCL sequencer (1.8→3.3→PIX >10 µs)",
            },
        },
    ],
    "DE": [
        {
            "idx": 0,
            "short_name": "1. 4× OPR2101 (4-Sp.)",
            "full_name": "1. 4× OPR2101 — 4-Spalt-Differenzial (Kreuz)",
            "model_code": "FSS-4xOPR2101-3D-A",
            "values": {
                "classification": "FSS (2-Achsen-Feinsonnensensor, Differenzial-Spalt)",
                "detector": "4× TT Electronics OPR2101 (7.24×6.35 mm Keramik, 6-Chip-Cluster 1-2-2-1)",
                "aperture": "4 Chrom-Quarz-Spalte 3.20×6.60 mm auf H_ap = 1.60 mm",
                "optics": "2 mm Cerglas (CMG/K508) + 500–700 nm Bandpassfilter",
                "fov": "±40.5° × ±40.5° (exakte stückweise-lineare Analysezone)",
                "accuracy": "≤ 0.05° (3σ), AM0- & TID-Drift ratiometrisch kompensiert",
                "spectrum": "400–1100 nm (Peak 880 nm), I_ph ≈ 0.24 mA (AM0), 16/24-Bit",
                "interface": "4× OPA388 TIA (Rf=1.0 kΩ, VR=0 V) + ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "6-adriger geschirmter 2×3-Kabelbaum (4× PD, COM, Pt1000)",
                "dimensions": "44 × 44 × 16.17 mm (Flansch 58×44 mm), ~48 g (Al-Mg6)",
                "thermal": "−60…+115 °C, integrierter 0805 Pt1000 auf Kreuzplatine",
                "radiation": "LEO ≤ 800 km, 5 Jahre; passiver Kopf (TIA/ADC im Fach)",
            },
        },
        {
            "idx": 1,
            "short_name": "2. 4× OPR2101 (Zentr.)",
            "full_name": "2. 4× OPR2101 — 6-Pixel-Schwerpunkt redundant (Kreuz)",
            "model_code": "FSS-4xOPR2101-3D-B",
            "values": {
                "classification": "FSS (2-Achsen-Feinsonnensensor mit 100% Redundanz)",
                "detector": "4× TT Electronics OPR2101 (24 unabhängige Si-PIN-Chips, 1.00 mm Pitch)",
                "aperture": "4 schmale Spalte 1.44×5.60 mm über 4 Reihen (A; F+B; E+C; D), H_ap = 1.60 mm",
                "optics": "2 mm strahlenhartes Cerglas + 500–700 nm Bandpassfilter",
                "fov": "±41.2° × ±41.2° (unabhängige X_PRI/RED- & Y_PRI/RED-Schwerpunkte)",
                "accuracy": "≤ 0.03° (3σ), Subpixel-Schwerpunktgewichtung über 4 Reihen",
                "spectrum": "400–1100 nm, 6 Kanäle/Cluster, selbstnormierend",
                "interface": "2× MUX8 -> OPA388 (TIA+TP) -> ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "28-Pin Ø6.4 mm geschirmter Kabelbaum (24 PD + 2× COM + 2× Pt1000)",
                "dimensions": "44 × 44 × 16.17 mm (einheitliches Kreuzgehäuse), ~52 g",
                "thermal": "−60…+115 °C, zwei redundante Pt1000-Sensoren (Primär/Backup)",
                "radiation": "LEO ≤ 800 km, 5 Jahre; galvanisch getrennte A/B-Kanäle",
            },
        },
        {
            "idx": 2,
            "short_name": "3. 4× VEML4031 (Pyr.)",
            "full_name": "3. 4× VEML4031X00/40311X00 — 4-seitige 45°-Pyramide (MSS)",
            "model_code": "MSS-4xVEML4031-Pyramid",
            "values": {
                "classification": "MSS (Digitaler Kosinus-Sonnensensor, 4× 45°-Flächen)",
                "detector": "2× Vishay VEML4031X00 (0x29) + 2× VEML40311X00 (0x10), 4.38×1.45 mm",
                "aperture": "4× 45°-Pyramidenflächen mit achteckigen Sensorfenstern",
                "optics": "4× Ø11×2 mm Cerfenster mit ND 0.25 Neutralfilter",
                "fov": "±45.0° × ±45.0° (linear S = tan(θ), Groberfassung ±60°)",
                "accuracy": "≤ 0.25° (ohne sichtbaren Erdalbedo-Fehler)",
                "spectrum": "Sichtbar + IR (ALS/IR, integrierter 16-Bit-ADC je Chip)",
                "interface": "2× isoliertes I²C (ISO1540) + 4× LCL (10 mA) + ADS122C04 (Pt1000)",
                "harness": "Geschirmtes Kabel (I²C_X, I²C_Y, 4× VDD_LCL, Pt1000)",
                "dimensions": "66 × 52 × 19.70 mm (CNC-Alu-Pyramide), ~78 g",
                "thermal": "−40…+105 °C (AEC-Q100), Pt1000 an der Pyramidenspitze",
                "radiation": "LEO ≤ 800 km, 5 Jahre; SEL-Latch-up-Schutz (4× LCL 10 mA / 200 ms)",
            },
        },
        {
            "idx": 3,
            "short_name": "4. Hamamatsu S5980",
            "full_name": "4. 1× Hamamatsu S5980 — 4-Quadranten-PIN-Fotodiode (FSS)",
            "model_code": "FSS-2Axis-QuadPIN",
            "values": {
                "classification": "FSS (Kompakter 2-Achsen-Quadranten-Feinsensor)",
                "detector": "1× Hamamatsu S5980 (Keramik-SMD, 4× 2.5×2.5 mm, 5×5 mm aktiv)",
                "aperture": "Quadratische Lochblende 2.50 × 2.50 mm bei H_ap = 2.00 mm",
                "optics": "Cerfenster + 500–700 nm Bandpassfilter (unterdrückt IR-Albedo)",
                "fov": "±32.0° × ±32.0° (lineare ratiometrische Zone S = ±1)",
                "accuracy": "≤ 0.04° (3σ), ratiometrische Quadranten-Auswertung (A+D vs B+C)",
                "spectrum": "320–1100 nm (Peak 960 nm), I_ph ≈ 0.90 mA/Quadrant (AM0)",
                "interface": "4× OPA388 TIA (Rf=1.0 kΩ, PGA 1×/2×) + ADS124S08 / 2× ADS122C04",
                "harness": "6-adriger geschirmter 2×3-Kabelbaum (QA..QD, Kathode, Pt1000)",
                "dimensions": "34 × 34 × 16.40 mm (Montageflansch 48×34 mm), ~28 g",
                "thermal": "−40…+100 °C, integrierter 0805 Pt1000 neben S5980-Keramik",
                "radiation": "LEO ≤ 800 km, 5 Jahre; minimaler Wirkungsquerschnitt, passiv",
            },
        },
        {
            "idx": 4,
            "short_name": "5. 1× FD-19KK (TO)",
            "full_name": "5. 1× FD-19KK (Gr. A/B) — 4-Quadranten-TO-Metallgehäuse (FSS)",
            "model_code": "FSS-FD19KK-3D",
            "values": {
                "classification": "FSS (Ultrafeiner schmalwinkliger hermetischer Quad-PIN)",
                "detector": "1× FD-19KK Gr. A/B (hermetisch Ø7.2 mm TO-Can, 4× 1.0×1.0 mm, Spalt 0.05 mm)",
                "aperture": "Quadratische Blende 1.00 × 1.00 mm in Ø24 mm Quarzmaske, H_ap = 2.00 mm",
                "optics": "Quarz-Chrommaske + weiße Thermokontrollblende (niedriges α_s/ε)",
                "fov": "±13.4° × ±13.4° (lineare Zone, totspaltkompensiert A_eff = 0.95 mm)",
                "accuracy": "≤ 0.015° (~0.79″/LSB bei 16-Bit), exakte Totspalt-Inversion",
                "spectrum": "400–1100 nm (Peak 850 nm), I_ph ≈ 0.14 mA (AM0), geringer Dunkelstrom",
                "interface": "4× OPA388 TIA (PGA 4×/8×) + ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "6-adriger geschirmter 2×3-Kabelbaum (K1..K4, K5 Kathode, Pt1000)",
                "dimensions": "34 × 34 × 22.75 mm (Kupfer-Kühlhülse + weiße Blende), ~44 g",
                "thermal": "−60…+60 °C (STRIKT ≤ +60 °C!), Cu-Kühlhülse + Pt1000 auf Ø20 mm PCB",
                "radiation": "LEO ≤ 800 km, 5 Jahre; hermetisches Metall-Glas-Gehäuse, passiv",
            },
        },
        {
            "idx": 5,
            "short_name": "6. TCD1254GFG (CCD)",
            "full_name": "6. 1× Toshiba TCD1254GFG — N-Spalt-Linear-CCD (2500 px, FSS)",
            "model_code": "FSS-TCD1254GFG-3D",
            "values": {
                "classification": "FSS (Hochpräziser digitaler 2-Achsen-N-Spalt-Linear-CCD)",
                "detector": "1× Toshiba TCD1254GFG (16-Pin GLCC, 2500 eff. px, 5.25 µm Pitch, 13.125 mm)",
                "aperture": "Chrom-N-Spaltmaske (2 parallel + 1× 45° diagonal, D0=3.20 mm, H_ap=4.50 mm)",
                "optics": "Quarz-Chrommaske + weiße Blende, elektronischer Shutter SH/ICG",
                "fov": "±32.9° (θX) × ±31.4° (θY) — simultane 3-Peak-Einzelzeilenauslesung",
                "accuracy": "≤ 0.0033° (~12″ Subpixel-Schwerpunkt über 3 Peaks P1, P2, P3)",
                "spectrum": "400–1000 nm, 2500 px, 1 MHz OS Analogvideo (Takt φM = 2 MHz)",
                "interface": "OPA350/OPA388 (OS-Puffer+TP) + 74HC04 + Schneller MCU-ADC + ADS124S08/122C04",
                "harness": "12-adriger geschirmter 2×6-Kabelbaum (OS, φM, ICG, SH, PWR, Pt1000, Heizer)",
                "dimensions": "44 × 36 × 20.20 mm (Al-Mg6 + weiße Blende), ~56 g",
                "thermal": "−25…+60 °C (Betrieb), Pt1000 + 1206 22-Ω-Schattenheizer (PWM < −15 °C)",
                "radiation": "LEO ≤ 800 km, 5 Jahre; Auto-Belichtung ICG kompensiert TID & Dunkelstrom",
            },
        },
        {
            "idx": 6,
            "short_name": "7. 4× AS7331-AQF (UV)",
            "full_name": "7. 4× ams OSRAM AS7331-AQF — Anti-Albedo-UV-Pyramide (45°, MSS)",
            "model_code": "MSS-4xAS7331-3D",
            "values": {
                "classification": "MSS (Digitaler Anti-Albedo-UV-Kosinussensor, 4× 45°-Flächen)",
                "detector": "4× ams OSRAM AS7331-AQF (OLGA-16, 3.0×2.0 mm, UVA/UVB/UVC)",
                "aperture": "4× 45°-Pyramidenflächen mit Ringblenden & Ø13×2 mm UV-Fenstern",
                "optics": "4× synthet. UV-Quarzglas KU-1/JGS1 (OHNE Cer! T_UVC ≥ 92%), 0% Albedo",
                "fov": "±45.0° × ±45.0° (Kosinuspyramide S = tan(θ), Groberfassung ±60°)",
                "accuracy": "≤ 0.15° (vollständig immun gegen 10–15° LEO-Erdalbedofehler!)",
                "spectrum": "UVC 240–280 nm (Ozon-Sperrschicht) + UVB/UVA, 16-Bit, GAIN 1–2048×",
                "interface": "Einzel-I²C 400 kHz (0x74..0x77, ohne MUX!) + ISO1540 + 4× LCL + ADS122C04",
                "harness": "Geschirmtes Kabel (1× I²C, SYN/READY, 4× VDD_LCL, Pt1000, REXT 3.3 MΩ)",
                "dimensions": "72 × 58 × 21.20 mm (CNC-Alu-Pyramide), ~92 g",
                "thermal": "−40…+125 °C (AEC-Q100 Grade 1), interner T-Sensor + Pt1000 an Spitze",
                "radiation": "LEO ≤ 800 km, 5 Jahre; reines KU-1 UV-stabil, 4× LCL SEL-Schutz",
            },
        },
        {
            "idx": 7,
            "short_name": "8. 4× VEMD5510 (V(λ))",
            "full_name": "8. 4× Vishay VEMD5510FX01 — 4-Schlitz-Differenzial-FSS (V(λ) 540 nm)",
            "model_code": "FSS-4xVEMD5510-3D",
            "values": {
                "classification": "FSS (2-Achs-Feinsonnensensor, 4-Schlitz-Schneide, V(λ) 540 nm)",
                "detector": "4× Vishay VEMD5510FX01 (QFN 4.0×5.0×0.9 mm, 7.5 mm², AEC-Q101, ±65°)",
                "aperture": "4 fasenfreie Chromschlitze 2.00×4.80 mm bei H_ap = 1.90 mm (1.80×3.00 mm)",
                "optics": "2-Glas-Stapel Ø34 mm: 1.5 mm KU-1-Maske + 2.5 mm Cer-Glas (ohne IR-Filter)",
                "fov": "±25.1° × ±25.1° (fasenfreie Linearzone, unvignettierter Kegel ±36°)",
                "accuracy": "≤ 0.03° (~1.49″/LSB bei 16-Bit), ratiometrische Auswertung ohne AM0-Drift",
                "spectrum": "420–620 nm (Peak 540 nm V(λ), IR-blind), I_ra = 0.7 µA @ 100 lx, C_D = 650/950 pF",
                "interface": "4× OPA388 TIA (Rf=3.30 kΩ, VR=0 V) + TPF + ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "6-adriger geschirmter 2×3-Kabelbaum (4× PD, COM, Pt1000)",
                "dimensions": "44 × 44 × 14.80 mm (Flansch 58×44 mm, 4.85 mm Wand), ~45 g (Al 6061-T6)",
                "thermal": "−40…+110 °C, Kathoden-Thermopads (2×2 Vias) + 0805 Pt1000",
                "radiation": "LEO ≤ 800 km, 5 J.; 4.85/4.0 mm Alu + 2.5 mm Cer-Schutz, passiver Kopf",
            },
        },
        {
            "idx": 8,
            "short_name": "9. NOIP1SN2000A (2D)",
            "full_name": "9. 1× onsemi NOIP1SN2000A-QTI (PYTHON 2000) — Digitaler 2D-Codemasken-DSS",
            "model_code": "DSS-NOIP1SN2000A-3D",
            "values": {
                "classification": "2D-DSS (Hochpräziser Digital-CMOS-Sensor mit 5×5-Codemaske)",
                "detector": "1× onsemi NOIP1SN2000A-QTI (1920×1200 Mono-CMOS, 4.8 µm, Global Shutter, LCC-84)",
                "aperture": "5×5 Golomb-Codemaske (24× Ø80 µm + Ø110 µm Fiducial), H_ap = 4.00 mm",
                "optics": "Ø30 mm Stapel: 3.0 mm Cer-Glas + 500–700 nm IR-Cut + ND 3.0 Maske (1 ms)",
                "fov": "±36.0° (X) × ±19.7° (Y) voll (25 Spots) | ±42.1° × ±26.3° erweitert (9 Spots)",
                "accuracy": "~2.48″ (0.00069°, 1σ) über 25-Spot-Subpixel-Zentroid (0.05 px / √25)",
                "spectrum": "400–1000 nm (QE 57% @ 550 nm), 10-Bit-ADC, 60 dB DR, 180–230 fps",
                "interface": "8/4/2/1× LVDS (720 Mbps) + SPI ≤10 MHz + 72 MHz + 3× LCL + ADS122C04 (Pt1000)",
                "harness": "40-Pin-Differenzial-Mezzanine-Stecker (100 Ω LVDS + SPI + 3× LCL + Pt1000)",
                "dimensions": "64 × 50 × 19.60 mm (Al 6061-T6 Monolith, 5.8 mm Wand + weiße Blende), ~98 g",
                "thermal": "−40…+85 °C (T_J), P = 0.37–1.45 W (50 mW Stby), Tsensor (0.75 °C/LSB) + Pt1000",
                "radiation": "LEO ≤ 800 km, 5 J.; 3.0 mm Cer-Glas, 3-Rail-LCL-Sequenzer (1.8→3.3→PIX >10 µs)",
            },
        },
    ],
    "FR": [
        {
            "idx": 0,
            "short_name": "1. 4× OPR2101 (4 f.)",
            "full_name": "1. 4× OPR2101 — 4 fentes différentielles (Croix)",
            "model_code": "FSS-4xOPR2101-3D-A",
            "values": {
                "classification": "FSS (Capteur solaire fin 2 axes, arête différentielle)",
                "detector": "4× TT Electronics OPR2101 (céramique 7.24×6.35 mm, grappe 6 puces 1-2-2-1)",
                "aperture": "4 fentes chrome-quartz 3.20×6.60 mm à H_ap = 1.60 mm",
                "optics": "Verre cérié 2 mm (CMG/K508) + filtre passe-bande 500–700 nm",
                "fov": "±40.5° × ±40.5° (zone analytique linéaire par morceaux)",
                "accuracy": "≤ 0.05° (3σ), dérives AM0 et TID annulées par ratiométrie",
                "spectrum": "400–1100 nm (pic 880 nm), I_ph ≈ 0.24 mA (AM0), 16/24 bits",
                "interface": "4× TIA OPA388 (Rf=1.0 kΩ, VR=0 V) + ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "Faisceau blindé 6 fils 2×3 (4× PD, COM, Pt1000)",
                "dimensions": "44 × 44 × 16.17 mm (bride 58×44 mm), ~48 g (Al-Mg6)",
                "thermal": "−60…+115 °C, sonde Pt1000 0805 intégrée sur carte en croix",
                "radiation": "LEO ≤ 800 km, 5 ans ; tête entièrement passive (TIA/CAN en baie)",
            },
        },
        {
            "idx": 1,
            "short_name": "2. 4× OPR2101 (Centr.)",
            "full_name": "2. 4× OPR2101 — Centroïde 6 pixels redondant (Croix)",
            "model_code": "FSS-4xOPR2101-3D-B",
            "values": {
                "classification": "FSS (Capteur fin 2 axes à redondance 100% chaude/froide)",
                "detector": "4× TT Electronics OPR2101 (24 puces Si PIN indépendantes, pas 1.00 mm)",
                "aperture": "4 fentes fines 1.44×5.60 mm sur 4 rangées (A; F+B; E+C; D), H_ap = 1.60 mm",
                "optics": "Fenêtre verre cérié 2 mm durci radiations + filtre 500–700 nm",
                "fov": "±41.2° × ±41.2° (centroïdes indépendants X_PRI/RED et Y_PRI/RED)",
                "accuracy": "≤ 0.03° (3σ), pondération centroïde sous-pixel sur 4 rangées",
                "spectrum": "400–1100 nm, 6 canaux par grappe, auto-normalisation",
                "interface": "2× MUX8 -> OPA388 (TIA+FPB) -> ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "Faisceau blindé 28 broches Ø6.4 mm (24 PD + 2× COM + 2× Pt1000)",
                "dimensions": "44 × 44 × 16.17 mm (boîtier croix unifié), ~52 g",
                "thermal": "−60…+115 °C, deux sondes Pt1000 redondantes (primaire/secours)",
                "radiation": "LEO ≤ 800 km, 5 ans ; voies analogiques A/B isolées",
            },
        },
        {
            "idx": 2,
            "short_name": "3. 4× VEML4031 (Pyr.)",
            "full_name": "3. 4× VEML4031X00/40311X00 — Pyramide 4 faces 45° (MSS)",
            "model_code": "MSS-4xVEML4031-Pyramid",
            "values": {
                "classification": "MSS (Capteur solaire numérique cosinus, 4 faces à 45°)",
                "detector": "2× Vishay VEML4031X00 (0x29) + 2× VEML40311X00 (0x10), 4.38×1.45 mm",
                "aperture": "4 faces pyramidales usinées à 45° avec fenêtres octogonales",
                "optics": "4× fenêtres cériées Ø11×2 mm avec atténuateur neutre ND 0.25",
                "fov": "±45.0° × ±45.0° (linéaire S = tan(θ), acquisition grossière ±60°)",
                "accuracy": "≤ 0.25° (hors erreur d'albédo terrestre dans le visible)",
                "spectrum": "Visible + IR (ALS/IR, CAN 16 bits intégré par capteur)",
                "interface": "Double I²C isolé (ISO1540) + 4× LCL (10 mA) + ADS122C04 (Pt1000)",
                "harness": "Câble blindé (I²C_X, I²C_Y, 4× VDD_LCL, Pt1000)",
                "dimensions": "66 × 52 × 19.70 mm (pyramide aluminium CNC), ~78 g",
                "thermal": "−40…+105 °C (AEC-Q100), sonde Pt1000 au sommet de la pyramide",
                "radiation": "LEO ≤ 800 km, 5 ans ; protection anti-SEL (4× LCL 10 mA / 200 ms)",
            },
        },
        {
            "idx": 3,
            "short_name": "4. Hamamatsu S5980",
            "full_name": "4. 1× Hamamatsu S5980 — Photodiode PIN 4 quadrants (FSS)",
            "model_code": "FSS-2Axis-QuadPIN",
            "values": {
                "classification": "FSS (Capteur solaire fin 2 axes compact à quadrants)",
                "detector": "1× Hamamatsu S5980 (SMD céramique, 4× 2.5×2.5 mm, 5×5 mm actifs)",
                "aperture": "Sténopé carré 2.50 × 2.50 mm à H_ap = 2.00 mm",
                "optics": "Fenêtre cériée + filtre 500–700 nm (atténue l'albédo IR)",
                "fov": "±32.0° × ±32.0° (zone linéaire ratiométrique S = ±1)",
                "accuracy": "≤ 0.04° (3σ), déplacement ratiométrique 4 quadrants (A+D vs B+C)",
                "spectrum": "320–1100 nm (pic 960 nm), I_ph ≈ 0.90 mA/quadrant (AM0)",
                "interface": "4× TIA OPA388 (Rf=1.0 kΩ, PGA 1×/2×) + ADS124S08 / 2× ADS122C04",
                "harness": "Faisceau blindé 6 fils 2×3 (QA..QD, Cathode, Pt1000)",
                "dimensions": "34 × 34 × 16.40 mm (bride de montage 48×34 mm), ~28 g",
                "thermal": "−40…+100 °C, Pt1000 0805 intégré à côté du S5980",
                "radiation": "LEO ≤ 800 km, 5 ans ; section efficace minimale, tête passive",
            },
        },
        {
            "idx": 4,
            "short_name": "5. 1× FD-19KK (TO)",
            "full_name": "5. 1× FD-19KK (gr. A/B) — 4 quadrants TO hermétique (FSS)",
            "model_code": "FSS-FD19KK-3D",
            "values": {
                "classification": "FSS (Capteur ultra-fin champ étroit Quad-PIN hermétique)",
                "detector": "1× FD-19KK gr. A/B (TO hermétique Ø7.2 mm, 4× 1.0×1.0 mm, fente 0.05 mm)",
                "aperture": "Sténopé carré 1.00 × 1.00 mm dans masque quartz Ø24 mm, H_ap = 2.00 mm",
                "optics": "Masque chrome sur quartz + capot thermique blanc faible α_s/ε",
                "fov": "±13.4° × ±13.4° (zone linéaire compensée zone morte A_eff = 0.95 mm)",
                "accuracy": "≤ 0.015° (~0.79″/LSB en 16 bits), inversion exacte de zone morte",
                "spectrum": "400–1100 nm (pic 850 nm), I_ph ≈ 0.14 mA (AM0), faible courant d'obscurité",
                "interface": "4× TIA OPA388 (PGA 4×/8×) + ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "Faisceau blindé 6 fils 2×3 (L1..L4, L5 cathode, Pt1000)",
                "dimensions": "34 × 34 × 22.75 mm (collet thermique Cu + capot blanc), ~44 g",
                "thermal": "−60…+60 °C (STRICT ≤ +60 °C !), collet Cu + Pt1000 sur PCB Ø20 mm",
                "radiation": "LEO ≤ 800 km, 5 ans ; boîtier métal-verre hermétique, tête passive",
            },
        },
        {
            "idx": 5,
            "short_name": "6. TCD1254GFG (CCD)",
            "full_name": "6. 1× Toshiba TCD1254GFG — CCD linéaire fente en N (2500 px, FSS)",
            "model_code": "FSS-TCD1254GFG-3D",
            "values": {
                "classification": "FSS (CCD linéaire 2 axes haute précision à fente en N)",
                "detector": "1× Toshiba TCD1254GFG (GLCC 16 br., 2500 px eff., pas 5.25 µm, 13.125 mm)",
                "aperture": "Masque chrome en N (2 parallèles + 1 diagonale 45°, D0=3.20 mm, H_ap=4.50 mm)",
                "optics": "Masque chrome quartz + capot blanc α_s/ε, obturateur électronique SH/ICG",
                "fov": "±32.9° (θX) × ±31.4° (θY) — lecture simultanée de 3 pics sur 1 ligne",
                "accuracy": "≤ 0.0033° (~12″ centroïde sous-pixel sur 3 pics P1, P2, P3)",
                "spectrum": "400–1000 nm, 2500 px, vidéo analogique OS 1 MHz (horloge φM = 2 MHz)",
                "interface": "OPA350/OPA388 (tampon OS+FPB) + 74HC04 + CAN MCU rapide + ADS124S08/122C04",
                "harness": "Faisceau blindé 12 fils 2×6 (OS, φM, ICG, SH, ALIM, Pt1000, Réchauffeur)",
                "dimensions": "44 × 36 × 20.20 mm (Al-Mg6 + capot blanc), ~56 g",
                "thermal": "−25…+60 °C (fonct.), Pt1000 + micro-réchauffeur 1206 22 Ω (PWM < −15 °C)",
                "radiation": "LEO ≤ 800 km, 5 ans ; auto-exposition ICG compense TID et courant noir",
            },
        },
        {
            "idx": 6,
            "short_name": "7. 4× AS7331-AQF (UV)",
            "full_name": "7. 4× ams OSRAM AS7331-AQF — Pyramide UV anti-albédo (45°, MSS)",
            "model_code": "MSS-4xAS7331-3D",
            "values": {
                "classification": "MSS (Capteur cosinus UV numérique anti-albédo, 4 faces 45°)",
                "detector": "4× ams OSRAM AS7331-AQF (OLGA-16, 3.0×2.0 mm, UVA/UVB/UVC)",
                "aperture": "4 faces 45° avec baffles circulaires et fenêtres UV Ø13×2 mm",
                "optics": "4× silice UV synthétique KU-1/JGS1 (SANS cérium ! T_UVC ≥ 92%), 0% albédo",
                "fov": "±45.0° × ±45.0° (pyramide cosinus S = tan(θ), acquisition ±60°)",
                "accuracy": "≤ 0.15° (insensible aux 10–15° d'erreur d'albédo terrestre LEO !)",
                "spectrum": "UVC 240–280 nm (bloqué par l'ozone) + UVB/UVA, 16 bits, GAIN 1–2048×",
                "interface": "Bus I²C unique 400 kHz (0x74..0x77, sans MUX !) + ISO1540 + 4× LCL + ADS122C04",
                "harness": "Câble blindé (1× I²C, SYN/READY, 4× VDD_LCL, Pt1000, REXT 3.3 MΩ)",
                "dimensions": "72 × 58 × 21.20 mm (pyramide aluminium CNC), ~92 g",
                "thermal": "−40…+125 °C (AEC-Q100 Grade 1), capteur T interne + Pt1000 au sommet",
                "radiation": "LEO ≤ 800 km, 5 ans ; silice KU-1 résistante UV, garde SEL 4× LCL",
            },
        },
        {
            "idx": 7,
            "short_name": "8. 4× VEMD5510 (V(λ))",
            "full_name": "8. 4× Vishay VEMD5510FX01 — FSS différentiel 4 fentes (V(λ) 540 nm)",
            "model_code": "FSS-4xVEMD5510-3D",
            "values": {
                "classification": "FSS (Capteur solaire fin 2 axes, 4 fentes, spectre V(λ) 540 nm)",
                "detector": "4× Vishay VEMD5510FX01 (QFN 4.0×5.0×0.9 mm, 7.5 mm², AEC-Q101, ±65°)",
                "aperture": "4 fentes sans chanfrein 2.00×4.80 mm à H_ap = 1.90 mm (zone 1.80×3.00 mm)",
                "optics": "Empilement 2 verres Ø34 mm : masque KU-1 1.5 mm + verre cérium 2.5 mm",
                "fov": "±25.1° × ±25.1° (zone linéaire sans chanfrein, cône utile ±36°)",
                "accuracy": "≤ 0.03° (~1.49″/LSB en 16 bits), inversion ratiométrique sans dérive AM0",
                "spectrum": "420–620 nm (pic 540 nm V(λ), sans IR), I_ra = 0.7 µA @ 100 lx, C_D = 650/950 pF",
                "interface": "4× TIA OPA388 (Rf=3.30 kΩ, VR=0 V) + FPB + ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "Faisceau blindé 6 fils 2×3 (4× PD, COM, Pt1000)",
                "dimensions": "44 × 44 × 14.80 mm (bride 58×44 mm, paroi 4.85 mm), ~45 g (Al 6061-T6)",
                "thermal": "−40…+110 °C, plages thermiques cathode (2×2 vias) + Pt1000 0805",
                "radiation": "LEO ≤ 800 km, 5 ans ; blindage 4.85/4.0 mm + cérium 2.5 mm, tête passive",
            },
        },
        {
            "idx": 8,
            "short_name": "9. NOIP1SN2000A (2D)",
            "full_name": "9. 1× onsemi NOIP1SN2000A-QTI (PYTHON 2000) — DSS numérique 2D (Masque 5×5)",
            "model_code": "DSS-NOIP1SN2000A-3D",
            "values": {
                "classification": "DSS 2D (Capteur CMOS numérique haute précision à masque codé 5×5)",
                "detector": "1× onsemi NOIP1SN2000A-QTI (CMOS mono 1920×1200, 4.8 µm, obtur. global, LCC-84)",
                "aperture": "Masque codé Golomb 5×5 (24× Ø80 µm + repère Ø110 µm), H_ap = 4.00 mm",
                "optics": "Pile Ø30 mm : verre cérium 3.0 mm + filtre IR-cut 500–700 nm + masque ND 3.0",
                "fov": "±36.0° (X) × ±19.7° (Y) complet (25 taches) | ±42.1° × ±26.3° étendu (9 taches)",
                "accuracy": "~2.48″ (0.00069°, 1σ) par centroïde moyenné sur 25 taches (0.05 px / √25)",
                "spectrum": "400–1000 nm (QE 57% @ 550 nm), CAN 10 bits intégré, 60 dB, 180–230 ips",
                "interface": "8/4/2/1× LVDS (720 Mbps) + SPI ≤10 MHz + 72 MHz + 3× LCL + ADS122C04 (Pt1000)",
                "harness": "Connecteur mezzanine différentiel 40 broches (LVDS 100 Ω + SPI + 3× LCL + Pt1000)",
                "dimensions": "64 × 50 × 19.60 mm (Al 6061-T6 monobloc, paroi 5.8 mm + baffle blanc), ~98 g",
                "thermal": "−40…+85 °C (T_J), P = 0.37–1.45 W (50 mW veille), Tsensor (0.75 °C/LSB) + Pt1000",
                "radiation": "LEO ≤ 800 km, 5 ans ; cérium 3.0 mm, séquenceur LCL (1.8→3.3→PIX >10 µs)",
            },
        },
    ],
    "IT": [
        {
            "idx": 0,
            "short_name": "1. 4× OPR2101 (4 f.)",
            "full_name": "1. 4× OPR2101 — 4 fenditure differenziali (Croce)",
            "model_code": "FSS-4xOPR2101-3D-A",
            "values": {
                "classification": "FSS (Sensore solare fine a 2 assi, fenditura differenziale)",
                "detector": "4× TT Electronics OPR2101 (ceramica 7.24×6.35 mm, cluster 6 die 1-2-2-1)",
                "aperture": "4 fenditure cromo-quarzo 3.20×6.60 mm a H_ap = 1.60 mm",
                "optics": "Vetro al cerio 2 mm (CMG/K508) + filtro passa-banda 500–700 nm",
                "fov": "±40.5° × ±40.5° (zona analitica lineare a tratti)",
                "accuracy": "≤ 0.05° (3σ), derive AM0 e TID compensate raziometricamente",
                "spectrum": "400–1100 nm (picco 880 nm), I_ph ≈ 0.24 mA (AM0), 16/24 bit",
                "interface": "4× TIA OPA388 (Rf=1.0 kΩ, VR=0 V) + ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "Cablaggio schermato 6 fili 2×3 (4× PD, COM, Pt1000)",
                "dimensions": "44 × 44 × 16.17 mm (flangia 58×44 mm), ~48 g (Al-Mg6)",
                "thermal": "−60…+115 °C, sonda Pt1000 0805 integrata su scheda a croce",
                "radiation": "LEO ≤ 800 km, 5 anni; testa passiva (TIA/ADC nel vano avionico)",
            },
        },
        {
            "idx": 1,
            "short_name": "2. 4× OPR2101 (Centr.)",
            "full_name": "2. 4× OPR2101 — Centroide 6 pixel ridondante (Croce)",
            "model_code": "FSS-4xOPR2101-3D-B",
            "values": {
                "classification": "FSS (Sensore fine 2 assi con ridondanza 100% calda/fredda)",
                "detector": "4× TT Electronics OPR2101 (24 die Si PIN indipendenti, passo 1.00 mm)",
                "aperture": "4 fenditure strette 1.44×5.60 mm su 4 file (A; F+B; E+C; D), H_ap = 1.60 mm",
                "optics": "Finestra vetro al cerio 2 mm anti-radiazioni + filtro 500–700 nm",
                "fov": "±41.2° × ±41.2° (centroidi indipendenti X_PRI/RED e Y_PRI/RED)",
                "accuracy": "≤ 0.03° (3σ), pesatura centroide sub-pixel su 4 file",
                "spectrum": "400–1100 nm, 6 canali per cluster, autonormalizzante",
                "interface": "2× MUX8 -> OPA388 (TIA+FPB) -> ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "Cablaggio schermato 28 pin Ø6.4 mm (24 PD + 2× COM + 2× Pt1000)",
                "dimensions": "44 × 44 × 16.17 mm (corpo a croce unificato), ~52 g",
                "thermal": "−60…+115 °C, due Pt1000 ridondanti (primario/riserva)",
                "radiation": "LEO ≤ 800 km, 5 anni; canali analogici A/B separati galvanicamente",
            },
        },
        {
            "idx": 2,
            "short_name": "3. 4× VEML4031 (Pir.)",
            "full_name": "3. 4× VEML4031X00/40311X00 — Piramide 4 facce 45° (MSS)",
            "model_code": "MSS-4xVEML4031-Pyramid",
            "values": {
                "classification": "MSS (Sensore solare digitale a coseno, 4 facce a 45°)",
                "detector": "2× Vishay VEML4031X00 (0x29) + 2× VEML40311X00 (0x10), 4.38×1.45 mm",
                "aperture": "4 facce piramidali lavorate a 45° con finestre ottagonali",
                "optics": "4× finestre al cerio Ø11×2 mm con attenuatore neutro ND 0.25",
                "fov": "±45.0° × ±45.0° (lineare S = tan(θ), acquisizione ±60°)",
                "accuracy": "≤ 0.25° (escluso errore albedo terrestre nel visibile)",
                "spectrum": "Visibile + IR (ALS/IR, ADC 16-bit integrato per sensore)",
                "interface": "Doppio I²C isolato (ISO1540) + 4× LCL (10 mA) + ADS122C04 (Pt1000)",
                "harness": "Cavo schermato (I²C_X, I²C_Y, 4× VDD_LCL, Pt1000)",
                "dimensions": "66 × 52 × 19.70 mm (piramide alluminio CNC), ~78 g",
                "thermal": "−40…+105 °C (AEC-Q100), Pt1000 sul vertice della piramide",
                "radiation": "LEO ≤ 800 km, 5 anni; protezione anti-SEL (4× LCL 10 mA / 200 ms)",
            },
        },
        {
            "idx": 3,
            "short_name": "4. Hamamatsu S5980",
            "full_name": "4. 1× Hamamatsu S5980 — Fotodiodo PIN 4 quadranti (FSS)",
            "model_code": "FSS-2Axis-QuadPIN",
            "values": {
                "classification": "FSS (Sensore solare fine 2 assi compatto a quadranti)",
                "detector": "1× Hamamatsu S5980 (SMD ceramico, 4× 2.5×2.5 mm, 5×5 mm attivi)",
                "aperture": "Foro quadrato 2.50 × 2.50 mm a H_ap = 2.00 mm",
                "optics": "Finestra al cerio + filtro 500–700 nm (attenua albedo IR)",
                "fov": "±32.0° × ±32.0° (zona lineare raziometrica S = ±1)",
                "accuracy": "≤ 0.04° (3σ), spostamento raziometrico a 4 quadranti (A+D vs B+C)",
                "spectrum": "320–1100 nm (picco 960 nm), I_ph ≈ 0.90 mA/quadrante (AM0)",
                "interface": "4× TIA OPA388 (Rf=1.0 kΩ, PGA 1×/2×) + ADS124S08 / 2× ADS122C04",
                "harness": "Cablaggio schermato 6 fili 2×3 (QA..QD, Catodo, Pt1000)",
                "dimensions": "34 × 34 × 16.40 mm (flangia di fissaggio 48×34 mm), ~28 g",
                "thermal": "−40…+100 °C, Pt1000 0805 integrato accanto al S5980",
                "radiation": "LEO ≤ 800 km, 5 anni; sezione d'urto minima, testa passiva",
            },
        },
        {
            "idx": 4,
            "short_name": "5. 1× FD-19KK (TO)",
            "full_name": "5. 1× FD-19KK (gr. A/B) — 4 quadranti ermetico TO-Can (FSS)",
            "model_code": "FSS-FD19KK-3D",
            "values": {
                "classification": "FSS (Sensore Quad-PIN ermetico ultrafine a campo stretto)",
                "detector": "1× FD-19KK gr. A/B (TO ermetico Ø7.2 mm, 4× 1.0×1.0 mm, gap 0.05 mm)",
                "aperture": "Foro quadrato 1.00 × 1.00 mm in maschera quarzo Ø24 mm, H_ap = 2.00 mm",
                "optics": "Maschera cromo-quarzo + coperchio bianco termico basso α_s/ε",
                "fov": "±13.4° × ±13.4° (zona lineare compensata gap morto A_eff = 0.95 mm)",
                "accuracy": "≤ 0.015° (~0.79″/LSB a 16 bit), formula inversa esatta gap morto",
                "spectrum": "400–1100 nm (picco 850 nm), I_ph ≈ 0.14 mA (AM0), bassa corrente di buio",
                "interface": "4× TIA OPA388 (PGA 4×/8×) + ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "Cablaggio schermato 6 fili 2×3 (L1..L4, L5 catodo, Pt1000)",
                "dimensions": "34 × 34 × 22.75 mm (bussola termica Cu + coperchio bianco), ~44 g",
                "thermal": "−60…+60 °C (RIGOROSO ≤ +60 °C!), bussola Cu + Pt1000 su PCB Ø20 mm",
                "radiation": "LEO ≤ 800 km, 5 anni; contenitore metallo-vetro ermetico, passivo",
            },
        },
        {
            "idx": 5,
            "short_name": "6. TCD1254GFG (CCD)",
            "full_name": "6. 1× Toshiba TCD1254GFG — CCD lineare fenditura a N (2500 px, FSS)",
            "model_code": "FSS-TCD1254GFG-3D",
            "values": {
                "classification": "FSS (CCD lineare 2 assi digitale ad alta precisione con fenditura a N)",
                "detector": "1× Toshiba TCD1254GFG (GLCC 16 pin, 2500 px eff., passo 5.25 µm, 13.125 mm)",
                "aperture": "Maschera cromo a N (2 parallele + 1 diagonale 45°, D0=3.20 mm, H_ap=4.50 mm)",
                "optics": "Maschera cromo-quarzo + coperchio bianco α_s/ε, otturatore SH/ICG",
                "fov": "±32.9° (θX) × ±31.4° (θY) — lettura simultanea di 3 picchi su 1 riga",
                "accuracy": "≤ 0.0033° (~12″ centroide sub-pixel sui 3 picchi P1, P2, P3)",
                "spectrum": "400–1000 nm, 2500 px, video analogico OS 1 MHz (clock φM = 2 MHz)",
                "interface": "OPA350/OPA388 (buffer OS+FPB) + 74HC04 + ADC MCU veloce + ADS124S08/122C04",
                "harness": "Cablaggio schermato 12 fili 2×6 (OS, φM, ICG, SH, ALIM, Pt1000, Riscald.)",
                "dimensions": "44 × 36 × 20.20 mm (Al-Mg6 + coperchio bianco), ~56 g",
                "thermal": "−25…+60 °C (oper.), Pt1000 + micro-riscaldatore 1206 22 Ω (PWM < −15 °C)",
                "radiation": "LEO ≤ 800 km, 5 anni; auto-esposizione ICG compensa TID e corrente di buio",
            },
        },
        {
            "idx": 6,
            "short_name": "7. 4× AS7331-AQF (UV)",
            "full_name": "7. 4× ams OSRAM AS7331-AQF — Piramide UV anti-albedo (45°, MSS)",
            "model_code": "MSS-4xAS7331-3D",
            "values": {
                "classification": "MSS (Sensore digitale UV a coseno anti-albedo, 4 facce 45°)",
                "detector": "4× ams OSRAM AS7331-AQF (OLGA-16, 3.0×2.0 mm, UVA/UVB/UVC)",
                "aperture": "4 facce a 45° con paraluce circolari e finestre UV Ø13×2 mm",
                "optics": "4× silice UV sintetica KU-1/JGS1 (SENZA cerio! T_UVC ≥ 92%), 0% albedo",
                "fov": "±45.0° × ±45.0° (piramide coseno S = tan(θ), acquisizione ±60°)",
                "accuracy": "≤ 0.15° (immune agli errori di albedo terrestre 10–15° in LEO!)",
                "spectrum": "UVC 240–280 nm (bloccato dall'ozono) + UVB/UVA, 16-bit, GAIN 1–2048×",
                "interface": "Bus I²C unico 400 kHz (0x74..0x77, senza MUX!) + ISO1540 + 4× LCL + ADS122C04",
                "harness": "Cavo schermato (1× I²C, SYN/READY, 4× VDD_LCL, Pt1000, REXT 3.3 MΩ)",
                "dimensions": "72 × 58 × 21.20 mm (piramide alluminio CNC), ~92 g",
                "thermal": "−40…+125 °C (AEC-Q100 Grade 1), sensore T interno + Pt1000 sul vertice",
                "radiation": "LEO ≤ 800 km, 5 anni; quarzo KU-1 anti-solarizzazione UV, 4× LCL SEL",
            },
        },
        {
            "idx": 7,
            "short_name": "8. 4× VEMD5510 (V(λ))",
            "full_name": "8. 4× Vishay VEMD5510FX01 — FSS differenziale 4 fenditure (V(λ) 540 nm)",
            "model_code": "FSS-4xVEMD5510-3D",
            "values": {
                "classification": "FSS (Sensore solare fine biassiale, 4 fenditure, banda V(λ) 540 nm)",
                "detector": "4× Vishay VEMD5510FX01 (QFN 4.0×5.0×0.9 mm, 7.5 mm², AEC-Q101, ±65°)",
                "aperture": "4 fenditure senza smusso 2.00×4.80 mm a H_ap = 1.90 mm (zona 1.80×3.00 mm)",
                "optics": "Stack 2 vetri Ø34 mm: maschera KU-1 1.5 mm + vetro al cerio 2.5 mm (senza IR-cut)",
                "fov": "±25.1° × ±25.1° (zona lineare pulita senza smusso, cono ±36°)",
                "accuracy": "≤ 0.03° (~1.49″/LSB a 16 bit), inversione raziometrica senza deriva AM0",
                "spectrum": "420–620 nm (picco 540 nm V(λ), cieco IR), I_ra = 0.7 µA @ 100 lx, C_D = 650/950 pF",
                "interface": "4× TIA OPA388 (Rf=3.30 kΩ, VR=0 V) + LPF + ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "Cablaggio schermato 6 fili 2×3 (4× PD, COM, Pt1000)",
                "dimensions": "44 × 44 × 14.80 mm (flangia 58×44 mm, parete 4.85 mm), ~45 g (Al 6061-T6)",
                "thermal": "−40…+110 °C, pad termici catodo (2×2 vias) + Pt1000 0805",
                "radiation": "LEO ≤ 800 km, 5 anni; pareti 4.85/4.0 mm + cerio 2.5 mm, testa passiva",
            },
        },
        {
            "idx": 8,
            "short_name": "9. NOIP1SN2000A (2D)",
            "full_name": "9. 1× onsemi NOIP1SN2000A-QTI (PYTHON 2000) — DSS digitale 2D (Maschera 5×5)",
            "model_code": "DSS-NOIP1SN2000A-3D",
            "values": {
                "classification": "DSS 2D (Sensore CMOS digitale alta precisione con maschera codificata 5×5)",
                "detector": "1× onsemi NOIP1SN2000A-QTI (CMOS mono 1920×1200, 4.8 µm, Global Shutter, LCC-84)",
                "aperture": "Maschera codificata Golomb 5×5 (24× Ø80 µm + Ø110 µm fiduciale), H_ap = 4.00 mm",
                "optics": "Stack Ø30 mm: vetro cerio 3.0 mm + filtro 500–700 nm + maschera ND 3.0 (1 ms)",
                "fov": "±36.0° (X) × ±19.7° (Y) completo (25 spot) | ±42.1° × ±26.3° esteso (9 spot)",
                "accuracy": "~2.48″ (0.00069°, 1σ) via centroide mediato su 25 spot (0.05 px / √25)",
                "spectrum": "400–1000 nm (QE 57% @ 550 nm), ADC 10 bit integrato, 60 dB, 180–230 fps",
                "interface": "8/4/2/1× LVDS (720 Mbps) + SPI ≤10 MHz + 72 MHz + 3× LCL + ADS122C04 (Pt1000)",
                "harness": "Connettore mezzanine differenziale 40 pin (LVDS 100 Ω + SPI + 3× LCL + Pt1000)",
                "dimensions": "64 × 50 × 19.60 mm (Al 6061-T6 monolitico, pareti 5.8 mm + baffle bianco), ~98 g",
                "thermal": "−40…+85 °C (T_J), P = 0.37–1.45 W (50 mW stby), Tsensor (0.75 °C/LSB) + Pt1000",
                "radiation": "LEO ≤ 800 km, 5 anni; cerio 3.0 mm, sequenziatore LCL (1.8→3.3→PIX >10 µs)",
            },
        },
    ],
    "ES": [
        {
            "idx": 0,
            "short_name": "1. 4× OPR2101 (4 r.)",
            "full_name": "1. 4× OPR2101 — 4 rendijas diferenciales (Cruz)",
            "model_code": "FSS-4xOPR2101-3D-A",
            "values": {
                "classification": "FSS (Sensor solar fino de 2 ejes, rendija diferencial)",
                "detector": "4× TT Electronics OPR2101 (cerámica 7.24×6.35 mm, clúster 6 chips 1-2-2-1)",
                "aperture": "4 rendijas cromo-cuarzo 3.20×6.60 mm a H_ap = 1.60 mm",
                "optics": "Vidrio de cerio 2 mm (CMG/K508) + filtro paso banda 500–700 nm",
                "fov": "±40.5° × ±40.5° (zona analítica lineal por tramos)",
                "accuracy": "≤ 0.05° (3σ), derivas AM0 y TID anuladas ratiométricamente",
                "spectrum": "400–1100 nm (pico 880 nm), I_ph ≈ 0.24 mA (AM0), 16/24 bits",
                "interface": "4× TIA OPA388 (Rf=1.0 kΩ, VR=0 V) + ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "Mazo apantallado de 6 hilos 2×3 (4× PD, COM, Pt1000)",
                "dimensions": "44 × 44 × 16.17 mm (brida 58×44 mm), ~48 g (Al-Mg6)",
                "thermal": "−60…+115 °C, sonda Pt1000 0805 integrada en placa en cruz",
                "radiation": "LEO ≤ 800 km, 5 años; cabezal pasivo (TIA/ADC en bahía)",
            },
        },
        {
            "idx": 1,
            "short_name": "2. 4× OPR2101 (Centr.)",
            "full_name": "2. 4× OPR2101 — Centroide 6 píxeles redundante (Cruz)",
            "model_code": "FSS-4xOPR2101-3D-B",
            "values": {
                "classification": "FSS (Sensor fino 2 ejes con redundancia 100% caliente/fría)",
                "detector": "4× TT Electronics OPR2101 (24 chips Si PIN independientes, paso 1.00 mm)",
                "aperture": "4 rendijas estrechas 1.44×5.60 mm sobre 4 filas (A; F+B; E+C; D), H_ap = 1.60 mm",
                "optics": "Ventana de vidrio de cerio 2 mm + filtro paso banda 500–700 nm",
                "fov": "±41.2° × ±41.2° (centroides independientes X_PRI/RED e Y_PRI/RED)",
                "accuracy": "≤ 0.03° (3σ), ponderación de centroide subpíxel en 4 filas",
                "spectrum": "400–1100 nm, 6 canales por clúster, autonormalizado",
                "interface": "2× MUX8 -> OPA388 (TIA+FPB) -> ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "Mazo apantallado 28 pines Ø6.4 mm (24 PD + 2× COM + 2× Pt1000)",
                "dimensions": "44 × 44 × 16.17 mm (carcasa en cruz unificada), ~52 g",
                "thermal": "−60…+115 °C, dos sondas Pt1000 redundantes (primaria/respaldo)",
                "radiation": "LEO ≤ 800 km, 5 años; canales analógicos A/B separados galvánicamente",
            },
        },
        {
            "idx": 2,
            "short_name": "3. 4× VEML4031 (Pir.)",
            "full_name": "3. 4× VEML4031X00/40311X00 — Pirámide 4 caras 45° (MSS)",
            "model_code": "MSS-4xVEML4031-Pyramid",
            "values": {
                "classification": "MSS (Sensor solar digital coseno, 4 caras inclinadas 45°)",
                "detector": "2× Vishay VEML4031X00 (0x29) + 2× VEML40311X00 (0x10), 4.38×1.45 mm",
                "aperture": "4 caras piramidales mecanizadas a 45° con ventanas octogonales",
                "optics": "4× ventanas de cerio Ø11×2 mm con atenuador neutro ND 0.25",
                "fov": "±45.0° × ±45.0° (lineal S = tan(θ), adquisición ±60°)",
                "accuracy": "≤ 0.25° (excluyendo error de albedo terrestre visible)",
                "spectrum": "Visible + IR (ALS/IR, ADC 16 bits integrado por chip)",
                "interface": "Doble I²C aislado (ISO1540) + 4× LCL (10 mA) + ADS122C04 (Pt1000)",
                "harness": "Cable apantallado (I²C_X, I²C_Y, 4× VDD_LCL, Pt1000)",
                "dimensions": "66 × 52 × 19.70 mm (pirámide aluminio CNC), ~78 g",
                "thermal": "−40…+105 °C (AEC-Q100), sonda Pt1000 en la cúspide",
                "radiation": "LEO ≤ 800 km, 5 años; protección anti-SEL (4× LCL 10 mA / 200 ms)",
            },
        },
        {
            "idx": 3,
            "short_name": "4. Hamamatsu S5980",
            "full_name": "4. 1× Hamamatsu S5980 — Fotodiodo PIN 4 cuadrantes (FSS)",
            "model_code": "FSS-2Axis-QuadPIN",
            "values": {
                "classification": "FSS (Sensor solar fino compacto de 2 ejes por cuadrantes)",
                "detector": "1× Hamamatsu S5980 (SMD cerámico, 4× 2.5×2.5 mm, 5×5 mm activos)",
                "aperture": "Orificio cuadrado 2.50 × 2.50 mm a H_ap = 2.00 mm",
                "optics": "Ventana de cerio + filtro 500–700 nm (suprime albedo IR)",
                "fov": "±32.0° × ±32.0° (zona lineal ratiométrica S = ±1)",
                "accuracy": "≤ 0.04° (3σ), desplazamiento ratiométrico 4 cuadrantes (A+D vs B+C)",
                "spectrum": "320–1100 nm (pico 960 nm), I_ph ≈ 0.90 mA/cuadrante (AM0)",
                "interface": "4× TIA OPA388 (Rf=1.0 kΩ, PGA 1×/2×) + ADS124S08 / 2× ADS122C04",
                "harness": "Mazo apantallado de 6 hilos 2×3 (QA..QD, Cátodo, Pt1000)",
                "dimensions": "34 × 34 × 16.40 mm (brida de montaje 48×34 mm), ~28 g",
                "thermal": "−40…+100 °C, Pt1000 0805 integrado junto al S5980",
                "radiation": "LEO ≤ 800 km, 5 años; sección eficaz mínima, cabezal pasivo",
            },
        },
        {
            "idx": 4,
            "short_name": "5. 1× FD-19KK (TO)",
            "full_name": "5. 1× FD-19KK (gr. A/B) — 4 cuadrantes hermético TO-Can (FSS)",
            "model_code": "FSS-FD19KK-3D",
            "values": {
                "classification": "FSS (Sensor Quad-PIN hermético ultrafino de campo estrecho)",
                "detector": "1× FD-19KK gr. A/B (TO hermético Ø7.2 mm, 4× 1.0×1.0 mm, brecha 0.05 mm)",
                "aperture": "Orificio cuadrado 1.00 × 1.00 mm en máscara cuarzo Ø24 mm, H_ap = 2.00 mm",
                "optics": "Máscara cromo-cuarzo + tapa térmica blanca bajo α_s/ε",
                "fov": "±13.4° × ±13.4° (zona lineal compensada zona muerta A_eff = 0.95 mm)",
                "accuracy": "≤ 0.015° (~0.79″/LSB en 16 bits), inversión exacta de zona muerta",
                "spectrum": "400–1100 nm (pico 850 nm), I_ph ≈ 0.14 mA (AM0), baja corriente oscura",
                "interface": "4× TIA OPA388 (PGA 4×/8×) + ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "Mazo apantallado de 6 hilos 2×3 (L1..L4, L5 cátodo, Pt1000)",
                "dimensions": "34 × 34 × 22.75 mm (casquillo térmico Cu + tapa blanca), ~44 g",
                "thermal": "−60…+60 °C (¡ESTRICTO ≤ +60 °C!), casquillo Cu + Pt1000 en PCB Ø20 mm",
                "radiation": "LEO ≤ 800 km, 5 años; encapsulado metal-vidrio hermético, pasivo",
            },
        },
        {
            "idx": 5,
            "short_name": "6. TCD1254GFG (CCD)",
            "full_name": "6. 1× Toshiba TCD1254GFG — CCD lineal rendija en N (2500 px, FSS)",
            "model_code": "FSS-TCD1254GFG-3D",
            "values": {
                "classification": "FSS (CCD lineal digital 2 ejes de alta precisión con rendija en N)",
                "detector": "1× Toshiba TCD1254GFG (GLCC 16 pin, 2500 px ef., paso 5.25 µm, 13.125 mm)",
                "aperture": "Máscara cromo en N (2 paralelas + 1 diagonal 45°, D0=3.20 mm, H_ap=4.50 mm)",
                "optics": "Máscara cromo-cuarzo + tapa blanca α_s/ε, obturador electrónico SH/ICG",
                "fov": "±32.9° (θX) × ±31.4° (θY) — lectura simultánea de 3 picos en 1 línea",
                "accuracy": "≤ 0.0033° (~12″ centroide subpíxel en 3 picos P1, P2, P3)",
                "spectrum": "400–1000 nm, 2500 px, vídeo analógico OS 1 MHz (reloj φM = 2 MHz)",
                "interface": "OPA350/OPA388 (buffer OS+FPB) + 74HC04 + ADC MCU rápido + ADS124S08/122C04",
                "harness": "Mazo apantallado 12 hilos 2×6 (OS, φM, ICG, SH, ALIM, Pt1000, Calefactor)",
                "dimensions": "44 × 36 × 20.20 mm (Al-Mg6 + tapa blanca), ~56 g",
                "thermal": "−25…+60 °C (oper.), Pt1000 + microcalefactor 1206 22 Ω (PWM < −15 °C)",
                "radiation": "LEO ≤ 800 km, 5 años; autoexposición ICG compensa TID y corriente oscura",
            },
        },
        {
            "idx": 6,
            "short_name": "7. 4× AS7331-AQF (UV)",
            "full_name": "7. 4× ams OSRAM AS7331-AQF — Pirámide UV anti-albedo (45°, MSS)",
            "model_code": "MSS-4xAS7331-3D",
            "values": {
                "classification": "MSS (Sensor digital UV coseno anti-albedo, 4 caras a 45°)",
                "detector": "4× ams OSRAM AS7331-AQF (OLGA-16, 3.0×2.0 mm, UVA/UVB/UVC)",
                "aperture": "4 caras 45° con deflectores circulares y ventanas UV Ø13×2 mm",
                "optics": "4× sílice UV sintética KU-1/JGS1 (¡SIN cerio! T_UVC ≥ 92%), 0% albedo",
                "fov": "±45.0° × ±45.0° (pirámide coseno S = tan(θ), adquisición ±60°)",
                "accuracy": "≤ 0.15° (¡inmune a errores de albedo terrestre de 10–15° en LEO!)",
                "spectrum": "UVC 240–280 nm (bloqueado por ozono) + UVB/UVA, 16-bit, GAIN 1–2048×",
                "interface": "Bus I²C único 400 kHz (0x74..0x77, ¡sin MUX!) + ISO1540 + 4× LCL + ADS122C04",
                "harness": "Cable apantallado (1× I²C, SYN/READY, 4× VDD_LCL, Pt1000, REXT 3.3 MΩ)",
                "dimensions": "72 × 58 × 21.20 mm (pirámide aluminio CNC), ~92 g",
                "thermal": "−40…+125 °C (AEC-Q100 Grade 1), sensor T interno + Pt1000 en cúspide",
                "radiation": "LEO ≤ 800 km, 5 años; KU-1 resistente a solarización UV, 4× LCL SEL",
            },
        },
        {
            "idx": 7,
            "short_name": "8. 4× VEMD5510 (V(λ))",
            "full_name": "8. 4× Vishay VEMD5510FX01 — FSS diferencial 4 ranuras (V(λ) 540 nm)",
            "model_code": "FSS-4xVEMD5510-3D",
            "values": {
                "classification": "FSS (Sensor solar fino biaxial, 4 ranuras, banda V(λ) 540 nm)",
                "detector": "4× Vishay VEMD5510FX01 (QFN 4.0×5.0×0.9 mm, 7.5 mm², AEC-Q101, ±65°)",
                "aperture": "4 ranuras sin chaflán 2.00×4.80 mm a H_ap = 1.90 mm (zona 1.80×3.00 mm)",
                "optics": "Pila 2 vidrios Ø34 mm: máscara KU-1 1.5 mm + vidrio cerio 2.5 mm (sin IR-cut)",
                "fov": "±25.1° × ±25.1° (zona lineal limpia sin chaflán, cono ±36°)",
                "accuracy": "≤ 0.03° (~1.49″/LSB en 16 bits), inversión ratiométrica sin deriva AM0",
                "spectrum": "420–620 nm (pico 540 nm V(λ), ciego IR), I_ra = 0.7 µA @ 100 lx, C_D = 650/950 pF",
                "interface": "4× TIA OPA388 (Rf=3.30 kΩ, VR=0 V) + FPB + ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "Arnés apantallado 6 hilos 2×3 (4× PD, COM, Pt1000)",
                "dimensions": "44 × 44 × 14.80 mm (brida 58×44 mm, pared 4.85 mm), ~45 g (Al 6061-T6)",
                "thermal": "−40…+110 °C, pads térmicos cátodo (2×2 vías) + Pt1000 0805",
                "radiation": "LEO ≤ 800 km, 5 años; paredes 4.85/4.0 mm + cerio 2.5 mm, cabeza pasiva",
            },
        },
        {
            "idx": 8,
            "short_name": "9. NOIP1SN2000A (2D)",
            "full_name": "9. 1× onsemi NOIP1SN2000A-QTI (PYTHON 2000) — DSS digital 2D (Máscara 5×5)",
            "model_code": "DSS-NOIP1SN2000A-3D",
            "values": {
                "classification": "DSS 2D (Sensor CMOS digital alta precisión con máscara codificada 5×5)",
                "detector": "1× onsemi NOIP1SN2000A-QTI (CMOS mono 1920×1200, 4.8 µm, Global Shutter, LCC-84)",
                "aperture": "Máscara codificada Golomb 5×5 (24× Ø80 µm + Ø110 µm fiducial), H_ap = 4.00 mm",
                "optics": "Pila Ø30 mm: vidrio cerio 3.0 mm + filtro 500–700 nm + máscara ND 3.0 (1 ms)",
                "fov": "±36.0° (X) × ±19.7° (Y) completo (25 puntos) | ±42.1° × ±26.3° extendido (9 puntos)",
                "accuracy": "~2.48″ (0.00069°, 1σ) por centroide promediado en 25 puntos (0.05 px / √25)",
                "spectrum": "400–1000 nm (QE 57% @ 550 nm), ADC 10 bits integrado, 60 dB, 180–230 fps",
                "interface": "8/4/2/1× LVDS (720 Mbps) + SPI ≤10 MHz + 72 MHz + 3× LCL + ADS122C04 (Pt1000)",
                "harness": "Conector mezzanine diferencial 40 pines (LVDS 100 Ω + SPI + 3× LCL + Pt1000)",
                "dimensions": "64 × 50 × 19.60 mm (Al 6061-T6 monolítico, paredes 5.8 mm + baffle blanco), ~98 g",
                "thermal": "−40…+85 °C (T_J), P = 0.37–1.45 W (50 mW stby), Tsensor (0.75 °C/LSB) + Pt1000",
                "radiation": "LEO ≤ 800 km, 5 años; cerio 3.0 mm, secuenciador LCL (1.8→3.3→PIX >10 µs)",
            },
        },
    ],
    "HE": [
        {
            "idx": 0,
            "short_name": "1. 4× OPR2101 (4 חריצים)",
            "full_name": "1. 4× OPR2101 — צלב דיפרנציאלי 4 חריצים (FSS)",
            "model_code": "FSS-4xOPR2101-3D-A",
            "values": {
                "classification": "FSS (חיישן שמש מדויק דו-צירי, קצה-סכין דיפרנציאלי)",
                "detector": "4× TT Electronics OPR2101 (קרמי 7.24×6.35 מ״מ, אשכול 6 אלמנטים 1-2-2-1)",
                "aperture": "4 חריצים 3.20×6.60 מ״מ במסכת כרום-קוורץ, H_ap = 1.60 מ״מ",
                "optics": "זכוכית צריום 2 מ״מ (CMG/K508) + מסנן פס 500–700 נ״מ",
                "fov": "±40.5° × ±40.5° (אזור ליניארי-למקוטעין אנליטי מדויק)",
                "accuracy": "≤ 0.05° (3σ), ביטול יחסי של סחיפת AM0 ו-TID",
                "spectrum": "400–1100 נ״מ (שיא 880 נ״מ), I_ph ≈ 0.24 mA (AM0), 16/24 ביט",
                "interface": "4× TIA OPA388 (Rf=1.0 kΩ, VR=0 V) + ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "צמה מסוככת 6 גידים 2×3 (4× PD, COM, Pt1000)",
                "dimensions": "44 × 44 × 16.17 מ״מ (אוגן 58×44 מ״מ), ~48 גרם (Al-Mg6)",
                "thermal": "−60…+115 °C, חיישן Pt1000 (0805) משובץ על הלוח הצולב",
                "radiation": "LEO ≤ 800 ק״מ, 5 שנים; ראש פסיבי מלא (TIA/ADC בתא הלוויין)",
            },
        },
        {
            "idx": 1,
            "short_name": "2. 4× OPR2101 (צנטרואיד)",
            "full_name": "2. 4× OPR2101 — צנטרואיד 6 פיקסלים ביתירות כפולה (צלב)",
            "model_code": "FSS-4xOPR2101-3D-B",
            "values": {
                "classification": "FSS (חיישן שמש מדויק דו-צירי עם יתירות חמה/קרה 100%)",
                "detector": "4× TT Electronics OPR2101 (24 גבישי Si PIN עצמאיים, פסיעה 1.00 מ״מ)",
                "aperture": "4 חריצים צרים 1.44×5.60 מ״מ מעל 4 שורות (A; F+B; E+C; D), H_ap = 1.60 מ״מ",
                "optics": "חלון צריום 2 מ״מ עמיד קרינה + מסנן פס 500–700 נ״מ",
                "fov": "±41.2° × ±41.2° (צנטרואידים עצמאיים X_PRI/RED ו-Y_PRI/RED)",
                "accuracy": "≤ 0.03° (3σ), שקלול תת-פיקסלי על 4 שורות",
                "spectrum": "400–1100 נ״מ, 6 ערוצים לאשכול, נרמול עצמי",
                "interface": "2× MUX8 → OPA388 (TIA+LPF) → ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "צמה מסוככת 28 פינים Ø6.4 מ״מ (24 PD + 2× COM + 2× Pt1000)",
                "dimensions": "44 × 44 × 16.17 מ״מ (מארז צלב מאוחד), ~52 גרם",
                "thermal": "−60…+115 °C, שני חיישני Pt1000 יתירים (ראשי/גיבוי)",
                "radiation": "LEO ≤ 800 ק״מ, 5 שנים; הפרדה גלוונית בין ערוצי A/B",
            },
        },
        {
            "idx": 2,
            "short_name": "3. 4× VEML4031 (פירמ.)",
            "full_name": "3. 4× VEML4031X00/40311X00 — פירמידת 4 פאות 45° (MSS)",
            "model_code": "MSS-4xVEML4031-Pyramid",
            "values": {
                "classification": "MSS (חיישן שמש קוסינוס דיגיטלי בינוני, 4 פאות 45°)",
                "detector": "2× Vishay VEML4031X00 (0x29) + 2× VEML40311X00 (0x10), 4.38×1.45 מ״מ",
                "aperture": "4 פאות פירמידה מוטות 45° מעובדות CNC עם חלונות מתומנים",
                "optics": "4× חלונות צריום Ø11×2 מ״מ עם מנחת ניטרלי ND 0.25",
                "fov": "±45.0° × ±45.0° (ליניארי S = tan(θ), לכידה גסה ±60°)",
                "accuracy": "≤ 0.25° (ללא שגיאת אלבדו כדור הארץ בתחום הנראה)",
                "spectrum": "נראה + IR (ALS/IR, ממיר ADC 16 ביט מובנה בכל חיישן)",
                "interface": "שני אפיקי I²C מבודדים (ISO1540) + 4× LCL (10 mA) + ADS122C04 (Pt1000)",
                "harness": "כבל מסוכך (I²C_X, I²C_Y, 4× VDD_LCL, Pt1000)",
                "dimensions": "66 × 52 × 19.70 מ״מ (פירמידת אלומיניום CNC), ~78 גרם",
                "thermal": "−40…+105 °C (AEC-Q100), חיישן Pt1000 בפסגת הפירמידה",
                "radiation": "LEO ≤ 800 ק״מ, 5 שנים; הגנת SEL (4× LCL 10 mA / 200 ms)",
            },
        },
        {
            "idx": 3,
            "short_name": "4. Hamamatsu S5980",
            "full_name": "4. 1× Hamamatsu S5980 — פוטודיודת PIN 4-רביעים (FSS)",
            "model_code": "FSS-2Axis-QuadPIN",
            "values": {
                "classification": "FSS (חיישן שמש מדויק קומפקטי דו-צירי 4-רביעים)",
                "detector": "1× Hamamatsu S5980 (SMD קרמי, 4× 2.5×2.5 מ״מ, שטח פעיל 5×5 מ״מ)",
                "aperture": "צמצם מרובע 2.50 × 2.50 מ״מ בגובה H_ap = 2.00 מ״מ",
                "optics": "חלון צריום + מסנן פס 500–700 נ״מ (מדכא אלבדו IR)",
                "fov": "±32.0° × ±32.0° (אזור יחסי ליניארי S = ±1)",
                "accuracy": "≤ 0.04° (3σ), חישוב הזזה יחסי (A+D מול B+C)",
                "spectrum": "320–1100 נ״מ (שיא 960 נ״מ), I_ph ≈ 0.90 mA לרביע (AM0)",
                "interface": "4× TIA OPA388 (Rf=1.0 kΩ, PGA 1×/2×) + ADS124S08 / 2× ADS122C04",
                "harness": "צמה מסוככת 6 גידים 2×3 (QA..QD, קתודה, Pt1000)",
                "dimensions": "34 × 34 × 16.40 מ״מ (אוגן הרכבה 48×34 מ״מ), ~28 גרם",
                "thermal": "−40…+100 °C, חיישן Pt1000 (0805) צמוד למצע S5980",
                "radiation": "LEO ≤ 800 ק״מ, 5 שנים; חתך מינימלי, ראש חיישן פסיבי",
            },
        },
        {
            "idx": 4,
            "short_name": "5. 1× FD-19KK (TO)",
            "full_name": "5. 1× FD-19KK (קבוצה A/B) — 4-רביעים הרמטי TO-Can (FSS)",
            "model_code": "FSS-FD19KK-3D",
            "values": {
                "classification": "FSS (חיישן אולטרה-מדויק בעל FOV צר במארז TO הרמטי)",
                "detector": "1× FD-19KK קב׳ A/B (TO הרמטי Ø7.2 מ״מ, 4× 1.0×1.0 מ״מ, מרווח 0.05 מ״מ)",
                "aperture": "פתח מרובע 1.00 × 1.00 מ״מ במסכת קוורץ Ø24 מ״מ, H_ap = 2.00 מ״מ",
                "optics": "מסכת כרום-קוורץ + מסגרת קדמית לבנה תרמית (α_s/ε נמוך)",
                "fov": "±13.4° × ±13.4° (אזור ליניארי, פיצוי אזור מת A_eff = 0.95 מ״מ)",
                "accuracy": "≤ 0.015° (~0.79″/LSB ב-16 ביט), נוסחה הפוכה מדויקת לאזור המת",
                "spectrum": "400–1100 נ״מ (שיא 850 נ״מ), I_ph ≈ 0.14 mA (AM0), זרם חושך נמוך",
                "interface": "4× TIA OPA388 (PGA 4×/8×) + ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "צמה מסוככת 6 גידים 2×3 (L1..L4, קתודה L5, Pt1000)",
                "dimensions": "34 × 34 × 22.75 מ״מ (שרוול תרמי נחושת + מסגרת לבנה), ~44 גרם",
                "thermal": "−60…+60 °C (קפדני ≤ +60 °C!), שרוול נחושת + Pt1000 על PCB Ø20 מ״מ",
                "radiation": "LEO ≤ 800 ק״מ, 5 שנים; מארז מתכת-זכוכית הרמטי, ראש פסיבי",
            },
        },
        {
            "idx": 5,
            "short_name": "6. TCD1254GFG (CCD)",
            "full_name": "6. 1× Toshiba TCD1254GFG — CCD ליניארי חריץ N (2500 px, FSS)",
            "model_code": "FSS-TCD1254GFG-3D",
            "values": {
                "classification": "FSS (חיישן שמש מדויק דיגיטלי דו-צירי CCD חריץ N)",
                "detector": "1× Toshiba TCD1254GFG (GLCC-16, 2500 px פעילים, פסיעה 5.25 µm, 13.125 מ״מ)",
                "aperture": "מסכת כרום חריץ N (2 מקבילים + 1 אלכסוני 45°, D0=3.20 מ״מ, H_ap=4.50 מ״מ)",
                "optics": "מסכת כרום-קוורץ + מכסה לבן תרמי (α_s/ε), תריס אלקטרוני SH/ICG",
                "fov": "±32.9° (θX) × ±31.4° (θY) — קריאה בו-זמנית של 3 שיאים בשורה אחת",
                "accuracy": "≤ 0.0033° (~12″ מרכז מסה תת-פיקסלי על 3 שיאים P1, P2, P3)",
                "spectrum": "400–1000 נ״מ, 2500 px, מוצא וידאו OS 1 MHz (שעון φM = 2 MHz)",
                "interface": "OPA350/OPA388 (באפר OS+LPF) + 74HC04 + ADC מהיר ב-MCU + ADS124S08/122C04",
                "harness": "צמה מסוככת 12 גידים 2×6 (OS, φM, ICG, SH, PWR, Pt1000, גוף חימום)",
                "dimensions": "44 × 36 × 20.20 מ״מ (Al-Mg6 + מגן שמש לבן), ~56 גרם",
                "thermal": "−25…+60 °C (עבודה), Pt1000 + מיקרו-מחמם 1206 22 Ω (PWM < −15 °C)",
                "radiation": "LEO ≤ 800 ק״מ, 5 שנים; חשיפה אוטומטית ICG מפצה על TID וזרם חושך",
            },
        },
        {
            "idx": 6,
            "short_name": "7. 4× AS7331-AQF (UV)",
            "full_name": "7. 4× ams OSRAM AS7331-AQF — פירמידת UV נוגדת אלבדו (45°, MSS)",
            "model_code": "MSS-4xAS7331-3D",
            "values": {
                "classification": "MSS (חיישן שמש UV דיגיטלי נוגד אלבדו, 4 פאות 45°)",
                "detector": "4× ams OSRAM AS7331-AQF (OLGA-16, 3.0×2.0 מ״מ, UVA/UVB/UVC)",
                "aperture": "4 פאות פירמידה 45°, מגני אור עגולים וחלונות UV Ø13×2 מ״מ",
                "optics": "4× קוורץ UV מותך KU-1/JGS1 (ללא צריום! T_UVC ≥ 92%), 0% אלבדו",
                "fov": "±45.0° × ±45.0° (פירמידת קוסינוס S = tan(θ), לכידה ±60°)",
                "accuracy": "≤ 0.15° (חסין משגיאות אלבדו של כדור הארץ ב-LEO של 10–15°!)",
                "spectrum": "UVC 240–280 נ״מ (מסך אוזון) + UVB/UVA, 16 ביט, GAIN 1–2048×",
                "interface": "אפיק I²C יחיד 400 kHz (0x74..0x77, ללא MUX!) + ISO1540 + 4× LCL + ADS122C04",
                "harness": "כבל מסוכך (1× I²C, SYN/READY, 4× VDD_LCL, Pt1000, REXT 3.3 MΩ)",
                "dimensions": "72 × 58 × 21.20 מ״מ (פירמידת אלומיניום CNC), ~92 גרם",
                "thermal": "−40…+125 °C (AEC-Q100 Grade 1), חיישן T פנימי + Pt1000 בפסגה",
                "radiation": "LEO ≤ 800 ק״מ, 5 שנים; KU-1 טהור עמיד לסולריזציית UV, 4× LCL SEL",
            },
        },
        {
            "idx": 7,
            "short_name": "8. 4× VEMD5510 (V(λ))",
            "full_name": "8. 4× Vishay VEMD5510FX01 — FSS דיפרנציאלי 4 חריצים (V(λ) 540 nm)",
            "model_code": "FSS-4xVEMD5510-3D",
            "values": {
                "classification": "FSS (חיישן שמש מדויק דו-צירי, 4 חריצים, תחום V(λ) 540 נ״מ)",
                "detector": "4× Vishay VEMD5510FX01 (QFN 4.0×5.0×0.9 מ״מ, 7.5 מ״מ², AEC-Q101, ±65°)",
                "aperture": "4 חריצים ללא פאזה 2.00×4.80 מ״מ בגובה H_ap = 1.90 מ״מ (אזור 1.80×3.00 מ״מ)",
                "optics": "מחסנית 2 זכוכיות Ø34 מ״מ: מסכת KU-1 1.5 מ״מ + זכוכית צריום 2.5 מ״מ (ללא IR-cut)",
                "fov": "±25.1° × ±25.1° (אזור ליניארי נקי ללא פאזה, קונוס ±36°)",
                "accuracy": "≤ 0.03° (~1.49″/LSB ב-16 ביט), היפוך יחסי ללא סחיפת AM0",
                "spectrum": "420–620 נ״מ (שיא 540 נ״מ V(λ), עיוור ל-IR), I_ra = 0.7 µA @ 100 lx, C_D = 650/950 pF",
                "interface": "4× TIA OPA388 (Rf=3.30 kΩ, VR=0 V) + LPF + ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "צמה מסוככת 6 גידים 2×3 (4× PD, COM, Pt1000)",
                "dimensions": "44 × 44 × 14.80 מ״מ (אוגן 58×44 מ״מ, דופן 4.85 מ״מ), ~45 גרם (Al 6061-T6)",
                "thermal": "−40…+110 °C, פדים תרמיים קתודה (2×2 vias) + Pt1000 0805",
                "radiation": "LEO ≤ 800 ק״מ, 5 שנים; דפנות 4.85/4.0 מ״מ + צריום 2.5 מ״מ, ראש פסיבי",
            },
        },
        {
            "idx": 8,
            "short_name": "9. NOIP1SN2000A (2D)",
            "full_name": "9. 1× onsemi NOIP1SN2000A-QTI (PYTHON 2000) — DSS דיגיטלי 2D (מסכת 5×5)",
            "model_code": "DSS-NOIP1SN2000A-3D",
            "values": {
                "classification": "DSS 2D (חיישן CMOS דיגיטלי מדויק עם מסכה מקודדת 5×5)",
                "detector": "1× onsemi NOIP1SN2000A-QTI (CMOS מונו 1920×1200, 4.8 µm, Global Shutter, LCC-84)",
                "aperture": "מסכה מקודדת Golomb 5×5 (24× Ø80 µm + Ø110 µm מרכזי), H_ap = 4.00 מ״מ",
                "optics": "מחסנית Ø30 מ״מ: זכוכית צריום 3.0 מ״מ + מסנן 500–700 נ״מ + מסכת ND 3.0 (1 ms)",
                "fov": "±36.0° (X) × ±19.7° (Y) מלא (25 כתמים) | ±42.1° × ±26.3° מורחב (9 כתמים)",
                "accuracy": "~2.48″ (0.00069°, 1σ) דרך מרכז מסה ממוצע על 25 כתמים (0.05 px / √25)",
                "spectrum": "400–1000 נ״מ (QE 57% @ 550 נ״מ), ADC 10 ביט משולב, 60 dB, 180–230 fps",
                "interface": "8/4/2/1× LVDS (720 Mbps) + SPI ≤10 MHz + 72 MHz + 3× LCL + ADS122C04 (Pt1000)",
                "harness": "מחבר מזנין דיפרנציאלי 40 פינים (LVDS 100 Ω + SPI + 3× LCL + Pt1000)",
                "dimensions": "64 × 50 × 19.60 מ״מ (Al 6061-T6 מונוליטי, דפנות 5.8 מ״מ + מגן לבן), ~98 גרם",
                "thermal": "−40…+85 °C (T_J), P = 0.37–1.45 W (50 mW stby), Tsensor (0.75 °C/LSB) + Pt1000",
                "radiation": "LEO ≤ 800 ק״מ, 5 שנים; צריום 3.0 מ״מ, רצף LCL (1.8→3.3→PIX >10 µs)",
            },
        },
    ],
    "PL": [
        {
            "idx": 0,
            "short_name": "1. 4× OPR2101 (4-szcz.)",
            "full_name": "1. 4× OPR2101 — 4-szczelinowy różnicowy (Krzyż, FSS)",
            "model_code": "FSS-4xOPR2101-3D-A",
            "values": {
                "classification": "FSS (precyzyjny dwuosiowy czujnik Słońca, nóż różnicowy)",
                "detector": "4× TT Electronics OPR2101 (ceramika 7.24×6.35 mm, klaster 6-el. 1-2-2-1)",
                "aperture": "4 szczeliny 3.20×6.60 mm w masce chrom-kwarc, H_ap = 1.60 mm",
                "optics": "Szkło cerowe 2 mm (CMG/K508) + filtr pasmowy 500–700 nm",
                "fov": "±40.5° × ±40.5° (dokładna strefa odcinkowo-liniowa)",
                "accuracy": "≤ 0.05° (3σ), kompensacja ilorazowa dryftu AM0 i TID",
                "spectrum": "400–1100 nm (szczyt 880 nm), I_ph ≈ 0.24 mA (AM0), 16/24-bit",
                "interface": "4× TIA OPA388 (Rf=1.0 kΩ, VR=0 V) + ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "Wiązka ekranowana 6 żył 2×3 (4× PD, COM, Pt1000)",
                "dimensions": "44 × 44 × 16.17 mm (kołnierz 58×44 mm), ~48 g (Al-Mg6)",
                "thermal": "−60…+115 °C, wbudowany czujnik Pt1000 (0805) na płytce krzyżowej",
                "radiation": "LEO ≤ 800 km, 5 lat; głowica pasywna (TIA/ADC w przedziale KA)",
            },
        },
        {
            "idx": 1,
            "short_name": "2. 4× OPR2101 (Centr.)",
            "full_name": "2. 4× OPR2101 — 6-pikselowy centroidalny (redundancja 2×)",
            "model_code": "FSS-4xOPR2101-3D-B",
            "values": {
                "classification": "FSS (precyzyjny dwuosiowy ze 100% redundancją gorącą/zimną)",
                "detector": "4× TT Electronics OPR2101 (24 niezależne struktury Si PIN, skok 1.00 mm)",
                "aperture": "4 wąskie szczeliny 1.44×5.60 mm nad 4 rzędami (A; F+B; E+C; D), H_ap = 1.60 mm",
                "optics": "Okno cerowe 2 mm (odp. na TID) + filtr pasmowy 500–700 nm",
                "fov": "±41.2° × ±41.2° (niezależne centroidy X_PRI/RED oraz Y_PRI/RED)",
                "accuracy": "≤ 0.03° (3σ), ważenie subpikselowe z 4 rzędów",
                "spectrum": "400–1100 nm, 6 kanałów na klaster, samonormalizacja",
                "interface": "2× MUX8 → OPA388 (TIA+LPF) → ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "Wiązka ekranowana 28 pin Ø6.4 mm (24 PD + 2× COM + 2× Pt1000)",
                "dimensions": "44 × 44 × 16.17 mm (zunifikowana obudowa krzyżowa), ~52 g",
                "thermal": "−60…+115 °C, dwa redundantne czujniki Pt1000 (główny/rezerwowy)",
                "radiation": "LEO ≤ 800 km, 5 lat; galwaniczna separacja torów A/B",
            },
        },
        {
            "idx": 2,
            "short_name": "3. 4× VEML4031 (Pir.)",
            "full_name": "3. 4× VEML4031X00/40311X00 — Piramida 4-ścienna 45° (MSS)",
            "model_code": "MSS-4xVEML4031-Pyramid",
            "values": {
                "classification": "MSS (cyfrowy kosinusowy czujnik średni, 4 ściany 45°)",
                "detector": "2× Vishay VEML4031X00 (0x29) + 2× VEML40311X00 (0x10), 4.38×1.45 mm",
                "aperture": "4 ściany piramidy 45° CNC z ośmiokątnymi okienkami czujników",
                "optics": "4× okna cerowe Ø11×2 mm z tłumikiem neutralnym ND 0.25",
                "fov": "±45.0° × ±45.0° (liniowy S = tan(θ), akwizycja zgrubna ±60°)",
                "accuracy": "≤ 0.25° (z wyłączeniem błędu albedo Ziemi w paśmie widzialnym)",
                "spectrum": "Widzialne + IR (ALS/IR, wbudowany 16-bit ADC w każdym układzie)",
                "interface": "Podwójna izolowana I²C (ISO1540) + 4× LCL (10 mA) + ADS122C04 (Pt1000)",
                "harness": "Kabel ekranowany (I²C_X, I²C_Y, 4× VDD_LCL, Pt1000)",
                "dimensions": "66 × 52 × 19.70 mm (piramida aluminiowa CNC), ~78 g",
                "thermal": "−40…+105 °C (AEC-Q100), czujnik Pt1000 w wierzchołku piramidy",
                "radiation": "LEO ≤ 800 km, 5 lat; ochrona SEL (4× LCL 10 mA / 200 ms)",
            },
        },
        {
            "idx": 3,
            "short_name": "4. Hamamatsu S5980",
            "full_name": "4. 1× Hamamatsu S5980 — Fotodioda PIN 4-kwadrantowa (FSS)",
            "model_code": "FSS-2Axis-QuadPIN",
            "values": {
                "classification": "FSS (kompaktowy dwuosiowy precyzyjny czujnik kwadrantowy)",
                "detector": "1× Hamamatsu S5980 (ceramika SMD, 4× 2.5×2.5 mm, pole aktywne 5×5 mm)",
                "aperture": "Kwadratowy otwór przysłony 2.50 × 2.50 mm na H_ap = 2.00 mm",
                "optics": "Okno cerowe + filtr pasmowy 500–700 nm (tłumi albedo IR)",
                "fov": "±32.0° × ±32.0° (liniowa strefa ilorazowa S = ±1)",
                "accuracy": "≤ 0.04° (3σ), ilorazowe przemieszczenie kwadrantów (A+D vs B+C)",
                "spectrum": "320–1100 nm (szczyt 960 nm), I_ph ≈ 0.90 mA/kwadrant (AM0)",
                "interface": "4× TIA OPA388 (Rf=1.0 kΩ, PGA 1×/2×) + ADS124S08 / 2× ADS122C04",
                "harness": "Wiązka ekranowana 6 żył 2×3 (QA..QD, katoda, Pt1000)",
                "dimensions": "34 × 34 × 16.40 mm (kołnierz montażowy 48×34 mm), ~28 g",
                "thermal": "−40…+100 °C, czujnik Pt1000 (0805) obok ceramiki S5980",
                "radiation": "LEO ≤ 800 km, 5 lat; minimalny przekrój, głowica pasywna",
            },
        },
        {
            "idx": 4,
            "short_name": "5. 1× FD-19KK (TO)",
            "full_name": "5. 1× FD-19KK (gr. A/B) — 4-kwadrantowa hermetyczna TO-Can (FSS)",
            "model_code": "FSS-FD19KK-3D",
            "values": {
                "classification": "FSS (ultraprecyzyjny wąskokątny hermetyczny czujnik Quad-PIN)",
                "detector": "1× FD-19KK gr. A/B (hermetyczna TO Ø7.2 mm, 4× 1.0×1.0 mm, szczelina 0.05 mm)",
                "aperture": "Kwadratowy otwór 1.00 × 1.00 mm w masce kwarcowej Ø24 mm, H_ap = 2.00 mm",
                "optics": "Maska chrom-kwarc + biała osłona termiczna o niskim α_s/ε",
                "fov": "±13.4° × ±13.4° (strefa liniowa, kompensacja szczeliny A_eff = 0.95 mm)",
                "accuracy": "≤ 0.015° (~0.79″/LSB przy 16 bit), dokładny wzór z korekcją szczeliny",
                "spectrum": "400–1100 nm (szczyt 850 nm), I_ph ≈ 0.14 mA (AM0), niski prąd ciemny",
                "interface": "4× TIA OPA388 (PGA 4×/8×) + ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "Wiązka ekranowana 6 żył 2×3 (L1..L4, katoda L5, Pt1000)",
                "dimensions": "34 × 34 × 22.75 mm (tuleja miedziana + biała osłona), ~44 g",
                "thermal": "−60…+60 °C (ŚCIŚLE ≤ +60 °C!), tuleja Cu + Pt1000 na PCB Ø20 mm",
                "radiation": "LEO ≤ 800 km, 5 lat; hermetyczna obudowa metal-szkło, głowica pasywna",
            },
        },
        {
            "idx": 5,
            "short_name": "6. TCD1254GFG (CCD)",
            "full_name": "6. 1× Toshiba TCD1254GFG — Liniowy CCD szczelina N (2500 px, FSS)",
            "model_code": "FSS-TCD1254GFG-3D",
            "values": {
                "classification": "FSS (cyfrowy precyzyjny czujnik 2-osiowy CCD ze szczeliną N)",
                "detector": "1× Toshiba TCD1254GFG (GLCC-16, 2500 px ef., skok 5.25 µm, 13.125 mm)",
                "aperture": "Maska chromowa szczelina N (2 równoległe + 1 skośna 45°, D0=3.20 mm, H_ap=4.50 mm)",
                "optics": "Maska chrom-kwarc + biała osłona termiczna (α_s/ε), migawka SH/ICG",
                "fov": "±32.9° (θX) × ±31.4° (θY) — jednoczesny odczyt 3 pików w 1 linii",
                "accuracy": "≤ 0.0033° (~12″ subpikselowy centroid 3 pików P1, P2, P3)",
                "spectrum": "400–1000 nm, 2500 px, wyjście wideo OS 1 MHz (zegar φM = 2 MHz)",
                "interface": "OPA350/OPA388 (bufor OS+LPF) + 74HC04 + szybki ADC MCU + ADS124S08/122C04",
                "harness": "Wiązka ekranowana 12 żył 2×6 (OS, φM, ICG, SH, PWR, Pt1000, grzałka)",
                "dimensions": "44 × 36 × 20.20 mm (Al-Mg6 + biała osłona słoneczna), ~56 g",
                "thermal": "−25…+60 °C (praca), Pt1000 + mikrogrzałka 1206 22 Ω (PWM < −15 °C)",
                "radiation": "LEO ≤ 800 km, 5 lat; autoekspozycja ICG kompensuje TID i prąd ciemny",
            },
        },
        {
            "idx": 6,
            "short_name": "7. 4× AS7331-AQF (UV)",
            "full_name": "7. 4× ams OSRAM AS7331-AQF — Piramida UV anty-albedo (45°, MSS)",
            "model_code": "MSS-4xAS7331-3D",
            "values": {
                "classification": "MSS (cyfrowy czujnik Słońca UV anty-albedo, 4 ściany 45°)",
                "detector": "4× ams OSRAM AS7331-AQF (OLGA-16, 3.0×2.0 mm, UVA/UVB/UVC)",
                "aperture": "4 ściany piramidy 45°, okrągłe osłony i okna UV Ø13×2 mm",
                "optics": "4× kwarc UV topiony KU-1/JGS1 (BEZ ceru! T_UVC ≥ 92%), 0% albedo",
                "fov": "±45.0° × ±45.0° (piramida kosinusowa S = tan(θ), akwizycja ±60°)",
                "accuracy": "≤ 0.15° (odporny na błędy albedo Ziemi na LEO rzędu 10–15°!)",
                "spectrum": "UVC 240–280 nm (ekran ozonowy) + UVB/UVA, 16 bit, GAIN 1–2048×",
                "interface": "Pojedyncza magistrala I²C 400 kHz (0x74..0x77, bez MUX!) + ISO1540 + 4× LCL + ADS122C04",
                "harness": "Kabel ekranowany (1× I²C, SYN/READY, 4× VDD_LCL, Pt1000, REXT 3.3 MΩ)",
                "dimensions": "72 × 58 × 21.20 mm (piramida aluminiowa CNC), ~92 g",
                "thermal": "−40…+125 °C (AEC-Q100 Grade 1), wewn. czujnik T + Pt1000 w wierzchołku",
                "radiation": "LEO ≤ 800 km, 5 lat; czysty KU-1 odporny na solaryzację UV, 4× LCL SEL",
            },
        },
        {
            "idx": 7,
            "short_name": "8. 4× VEMD5510 (V(λ))",
            "full_name": "8. 4× Vishay VEMD5510FX01 — 4-szczelinowy różnicowy FSS (V(λ) 540 nm)",
            "model_code": "FSS-4xVEMD5510-3D",
            "values": {
                "classification": "FSS (precyzyjny dwuosiowy, 4 szczeliny, pasmo V(λ) 540 nm)",
                "detector": "4× Vishay VEMD5510FX01 (QFN 4.0×5.0×0.9 mm, 7.5 mm², AEC-Q101, ±65°)",
                "aperture": "4 szczeliny bez fazy 2.00×4.80 mm na H_ap = 1.90 mm (strefa 1.80×3.00 mm)",
                "optics": "Stos 2 szkieł Ø34 mm: maska KU-1 1.5 mm + szkło cerowe 2.5 mm (bez IR-cut)",
                "fov": "±25.1° × ±25.1° (czysta strefa liniowa bez fazy, stożek ±36°)",
                "accuracy": "≤ 0.03° (~1.49″/LSB przy 16 bit), inwersja ilorazowa bez dryftu AM0",
                "spectrum": "420–620 nm (szczyt 540 nm V(λ), ślepy na IR), I_ra = 0.7 µA @ 100 lx, C_D = 650/950 pF",
                "interface": "4× TIA OPA388 (Rf=3.30 kΩ, VR=0 V) + LPF + ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "Wiązka ekranowana 6 żył 2×3 (4× PD, COM, Pt1000)",
                "dimensions": "44 × 44 × 14.80 mm (kołnierz 58×44 mm, ścianka 4.85 mm), ~45 g (Al 6061-T6)",
                "thermal": "−40…+110 °C, pady termiczne katody (2×2 przelotki) + Pt1000 0805",
                "radiation": "LEO ≤ 800 km, 5 lat; ścianki 4.85/4.0 mm + szkło cerowe 2.5 mm, głowica pasywna",
            },
        },
        {
            "idx": 8,
            "short_name": "9. NOIP1SN2000A (2D)",
            "full_name": "9. 1× onsemi NOIP1SN2000A-QTI (PYTHON 2000) — Cyfrowy 2D DSS (Maska 5×5)",
            "model_code": "DSS-NOIP1SN2000A-3D",
            "values": {
                "classification": "DSS 2D (precyzyjny cyfrowy czujnik CMOS z maską kodowaną 5×5)",
                "detector": "1× onsemi NOIP1SN2000A-QTI (CMOS mono 1920×1200, 4.8 µm, Global Shutter, LCC-84)",
                "aperture": "Maska kodowana Golomb 5×5 (24× Ø80 µm + Ø110 µm centralny), H_ap = 4.00 mm",
                "optics": "Stos Ø30 mm: szkło cerowe 3.0 mm + filtr 500–700 nm + maska ND 3.0 (1 ms)",
                "fov": "±36.0° (X) × ±19.7° (Y) pełny (25 plamek) | ±42.1° × ±26.3° rozszerzony (9 plamek)",
                "accuracy": "~2.48″ (0.00069°, 1σ) przez uśredniony centroid z 25 plamek (0.05 px / √25)",
                "spectrum": "400–1000 nm (QE 57% @ 550 nm), wbudowany ADC 10-bit, 60 dB, 180–230 fps",
                "interface": "8/4/2/1× LVDS (720 Mbps) + SPI ≤10 MHz + 72 MHz + 3× LCL + ADS122C04 (Pt1000)",
                "harness": "Złącze mezzanine różnicowe 40 pin (LVDS 100 Ω + SPI + 3× LCL + Pt1000)",
                "dimensions": "64 × 50 × 19.60 mm (Al 6061-T6 monolit, ścianki 5.8 mm + biały baffle), ~98 g",
                "thermal": "−40…+85 °C (T_J), P = 0.37–1.45 W (50 mW stby), Tsensor (0.75 °C/LSB) + Pt1000",
                "radiation": "LEO ≤ 800 km, 5 lat; szkło cerowe 3.0 mm, sekwencer LCL (1.8→3.3→PIX >10 µs)",
            },
        },
    ],
    "ZH": [
        {
            "idx": 0,
            "short_name": "1. 4× OPR2101 (四狭缝)",
            "full_name": "1. 4× OPR2101 — 四狭缝差分十字精太阳敏感器 (FSS)",
            "model_code": "FSS-4xOPR2101-3D-A",
            "values": {
                "classification": "FSS（双轴精密太阳敏感器，差分刀口式）",
                "detector": "4× TT Electronics OPR2101（陶瓷封装 7.24×6.35 mm，6元 1-2-2-1 阵列）",
                "aperture": "铬-石英掩模 4 条狭缝 3.20×6.60 mm，光阑高度 H_ap = 1.60 mm",
                "optics": "2 mm 掺铈抗辐照玻璃 (CMG/K508) + 500–700 nm 带通滤光片",
                "fov": "±40.5° × ±40.5°（精确分段线性解析区）",
                "accuracy": "≤ 0.05° (3σ)，比值解算自动抵消 AM0 与 TID 漂移",
                "spectrum": "400–1100 nm（峰值 880 nm），AM0 下 I_ph ≈ 0.24 mA，16/24 位",
                "interface": "4× OPA388 TIA (Rf=1.0 kΩ, VR=0 V) + ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "6 芯 2×3 屏蔽线束（4× PD, COM, Pt1000）",
                "dimensions": "44 × 44 × 16.17 mm（58×44 mm 法兰），约 48 g (Al-Mg6)",
                "thermal": "−60…+115 °C，十字主板内置 0805 Pt1000 铂电阻",
                "radiation": "LEO ≤ 800 km，5 年寿命；全无源探头（TIA/ADC 置于星内舱）",
            },
        },
        {
            "idx": 1,
            "short_name": "2. 4× OPR2101 (质心)",
            "full_name": "2. 4× OPR2101 — 6 像素质心双冗余精太敏 (十字)",
            "model_code": "FSS-4xOPR2101-3D-B",
            "values": {
                "classification": "FSS（100% 热/冷双冗余双轴精密太阳敏感器）",
                "detector": "4× TT Electronics OPR2101（24 个独立 Si PIN 芯片，间距 1.00 mm）",
                "aperture": "4 条窄狭缝 1.44×5.60 mm 覆盖 4 行（A; F+B; E+C; D），H_ap = 1.60 mm",
                "optics": "2 mm 抗辐照掺铈石英窗 + 500–700 nm 带通滤光片",
                "fov": "±41.2° × ±41.2°（独立主/备质心 X_PRI/RED 与 Y_PRI/RED）",
                "accuracy": "≤ 0.03° (3σ)，4 行亚像元加权质心解算",
                "spectrum": "400–1100 nm，每阵列 6 通道，自归一化抗衰减",
                "interface": "2× MUX8 → OPA388 (TIA+LPF) → ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "28 芯 Ø6.4 mm 屏蔽线束（24 PD + 2× COM + 2× Pt1000）",
                "dimensions": "44 × 44 × 16.17 mm（统一十字壳体），约 52 g",
                "thermal": "−60…+115 °C，双冗余 Pt1000 温度传感器（主/备）",
                "radiation": "LEO ≤ 800 km，5 年寿命；A/B 模拟总线电气隔离",
            },
        },
        {
            "idx": 2,
            "short_name": "3. 4× VEML4031 (金字塔)",
            "full_name": "3. 4× VEML4031X00/40311X00 — 四面 45° 数字金字塔 (MSS)",
            "model_code": "MSS-4xVEML4031-Pyramid",
            "values": {
                "classification": "MSS（数字余弦中等精度太阳敏感器，4 面 45°）",
                "detector": "2× Vishay VEML4031X00 (0x29) + 2× VEML40311X00 (0x10)，4.38×1.45 mm",
                "aperture": "4 个 CNC 加工 45° 金字塔斜面配八角光学窗口",
                "optics": "4× Ø11×2 mm 掺铈石英窗 + ND 0.25 中性衰减片",
                "fov": "±45.0° × ±45.0°（线性响应 S = tan(θ)，粗捕获 ±60°）",
                "accuracy": "≤ 0.25°（不含可见光波段地球反照误差）",
                "spectrum": "可见光 + 红外（ALS/IR，单芯片内置 16 位 ADC）",
                "interface": "双路隔离 I²C (ISO1540) + 4× LCL (10 mA) + ADS122C04 (Pt1000)",
                "harness": "屏蔽线缆（I²C_X, I²C_Y, 4× VDD_LCL, Pt1000）",
                "dimensions": "66 × 52 × 19.70 mm（CNC 铝合金金字塔），约 78 g",
                "thermal": "−40…+105 °C (AEC-Q100)，顶部中心配置 Pt1000",
                "radiation": "LEO ≤ 800 km，5 年；SEL 闩锁保护（4× LCL 10 mA / 200 ms）",
            },
        },
        {
            "idx": 3,
            "short_name": "4. Hamamatsu S5980",
            "full_name": "4. 1× Hamamatsu S5980 — 四象限 PIN 光电二极管 (FSS)",
            "model_code": "FSS-2Axis-QuadPIN",
            "values": {
                "classification": "FSS（紧凑型双轴四象限精太阳敏感器）",
                "detector": "1× Hamamatsu S5980（陶瓷 SMD，4× 2.5×2.5 mm，有效区 5×5 mm）",
                "aperture": "方形针孔光阑 2.50 × 2.50 mm，高度 H_ap = 2.00 mm",
                "optics": "掺铈窗口 + 500–700 nm 带通滤光片（抑制红外地球反照）",
                "fov": "±32.0° × ±32.0°（线性比值区 S = ±1）",
                "accuracy": "≤ 0.04° (3σ)，四象限比值位移法 (A+D 对 B+C)",
                "spectrum": "320–1100 nm（峰值 960 nm），单象限 I_ph ≈ 0.90 mA (AM0)",
                "interface": "4× OPA388 TIA (Rf=1.0 kΩ, PGA 1×/2×) + ADS124S08 / 2× ADS122C04",
                "harness": "6 芯 2×3 屏蔽线束（QA..QD, 共阴极, Pt1000）",
                "dimensions": "34 × 34 × 16.40 mm（48×34 mm 安装法兰），约 28 g",
                "thermal": "−40…+100 °C，紧邻 S5980 陶瓷体嵌入 0805 Pt1000",
                "radiation": "LEO ≤ 800 km，5 年；极小受照截面，全无源探头",
            },
        },
        {
            "idx": 4,
            "short_name": "5. 1× FD-19KK (TO)",
            "full_name": "5. 1× FD-19KK (A/B 级) — 气密 TO 封装四象限 PIN (FSS)",
            "model_code": "FSS-FD19KK-3D",
            "values": {
                "classification": "FSS（窄视场超高精度气密四象限 PIN 精太敏）",
                "detector": "1× FD-19KK A/B 级（气密 Ø7.2 mm TO 壳，4× 1.0×1.0 mm，0.05 mm 间隙）",
                "aperture": "Ø24 mm 石英掩模内 1.00 × 1.00 mm 方孔，H_ap = 2.00 mm",
                "optics": "铬-石英掩模 + 白色低 α_s/ε 热控前盖板",
                "fov": "±13.4° × ±13.4°（线性区，死区补偿有效边长 A_eff = 0.95 mm）",
                "accuracy": "≤ 0.015°（16 位约 0.79″/LSB），精确死区反演公式",
                "spectrum": "400–1100 nm（峰值 850 nm），I_ph ≈ 0.14 mA (AM0)，极低暗电流",
                "interface": "4× OPA388 TIA (PGA 4×/8×) + ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "6 芯 2×3 屏蔽线束（L1..L4, L5 阴极, Pt1000）",
                "dimensions": "34 × 34 × 22.75 mm（铜热沉套筒 + 白色前盖），约 44 g",
                "thermal": "−60…+60 °C（严格 ≤ +60 °C!），铜热沉套 + Ø20 mm PCB 上 Pt1000",
                "radiation": "LEO ≤ 800 km，5 年；金属-玻璃气密封装，全无源探头",
            },
        },
        {
            "idx": 5,
            "short_name": "6. TCD1254GFG (CCD)",
            "full_name": "6. 1× Toshiba TCD1254GFG — N 狭缝线阵 CCD 精太敏 (2500 px, FSS)",
            "model_code": "FSS-TCD1254GFG-3D",
            "values": {
                "classification": "FSS（单线阵 CCD N 型狭缝双轴数字精太阳敏感器）",
                "detector": "1× Toshiba TCD1254GFG（GLCC-16，2500 有效像元，5.25 µm 间距，13.125 mm）",
                "aperture": "N 型铬掩模（2 条平行缝 + 1 条 45° 斜缝，D0=3.20 mm，H_ap=4.50 mm）",
                "optics": "铬-石英掩模 + 白色热控盖板 (α_s/ε)，SH/ICG 电子快门",
                "fov": "±32.9° (θX) × ±31.4° (θY) — 单行同步读出三峰信号",
                "accuracy": "≤ 0.0033°（约 12″，P1/P2/P3 三峰亚像元质心解算）",
                "spectrum": "400–1000 nm，2500 像元，1 MHz OS 视频输出（φM = 2 MHz 时钟）",
                "interface": "OPA350/OPA388（OS 缓冲+LPF）+ 74HC04 + MCU 高速 ADC + ADS124S08/122C04",
                "harness": "12 芯 2×6 屏蔽线束（OS, φM, ICG, SH, PWR, Pt1000, 加热器）",
                "dimensions": "44 × 36 × 20.20 mm（Al-Mg6 + 白色防晒盖），约 56 g",
                "thermal": "−25…+60 °C（工作），Pt1000 + 1206 22 Ω 微加热器（PWM < −15 °C）",
                "radiation": "LEO ≤ 800 km，5 年；ICG 自动曝光补偿 TID 与暗电流漂移",
            },
        },
        {
            "idx": 6,
            "short_name": "7. 4× AS7331-AQF (UV)",
            "full_name": "7. 4× ams OSRAM AS7331-AQF — 抗反照紫外金字塔 (45°, MSS)",
            "model_code": "MSS-4xAS7331-3D",
            "values": {
                "classification": "MSS（数字抗地球反照紫外太阳敏感器，4 面 45°）",
                "detector": "4× ams OSRAM AS7331-AQF（OLGA-16，3.0×2.0 mm，UVA/UVB/UVC）",
                "aperture": "4 个 45° 金字塔面、圆形遮光罩与 Ø13×2 mm 紫外窗口",
                "optics": "4× KU-1/JGS1 紫外熔融石英（无掺铈! T_UVC ≥ 92%），0% 反照干扰",
                "fov": "±45.0° × ±45.0°（余弦金字塔 S = tan(θ)，捕获角 ±60°）",
                "accuracy": "≤ 0.15°（免疫 LEO 地球反照引起的 10–15° 误差!）",
                "spectrum": "UVC 240–280 nm（臭氧层屏蔽）+ UVB/UVA，16 位，GAIN 1–2048×",
                "interface": "单路 400 kHz I²C 总线（0x74..0x77，免 MUX!）+ ISO1540 + 4× LCL + ADS122C04",
                "harness": "屏蔽线缆（1× I²C, SYN/READY, 4× VDD_LCL, Pt1000, REXT 3.3 MΩ）",
                "dimensions": "72 × 58 × 21.20 mm（CNC 铝合金金字塔），约 92 g",
                "thermal": "−40…+125 °C（AEC-Q100 Grade 1），内置温度计 + 顶部 Pt1000",
                "radiation": "LEO ≤ 800 km，5 年；高纯 KU-1 抗紫外色心化，4× LCL 防 SEL",
            },
        },
        {
            "idx": 7,
            "short_name": "8. 4× VEMD5510 (V(λ))",
            "full_name": "8. 4× Vishay VEMD5510FX01 — 四狭缝差分精太敏 (V(λ) 540 nm)",
            "model_code": "FSS-4xVEMD5510-3D",
            "values": {
                "classification": "FSS（双轴四狭缝差分精太阳敏感器，V(λ) 540 nm 波段）",
                "detector": "4× Vishay VEMD5510FX01（QFN 4.0×5.0×0.9 mm，7.5 mm²，AEC-Q101，±65°）",
                "aperture": "4 条避倒角狭缝 2.00×4.80 mm，H_ap = 1.90 mm（洁净区 1.80×3.00 mm）",
                "optics": "Ø34 mm 双玻璃堆叠：1.5 mm KU-1 掩模 + 2.5 mm 掺铈玻璃（无需红外截止片）",
                "fov": "±25.1° × ±25.1°（无倒角洁净线性区，无渐晕视场锥 ±36°）",
                "accuracy": "≤ 0.03°（16 位约 1.49″/LSB），比值反演无 AM0 漂移",
                "spectrum": "420–620 nm（峰值 540 nm V(λ)，红外盲），I_ra = 0.7 µA @ 100 lx，C_D = 650/950 pF",
                "interface": "4× OPA388 TIA (Rf=3.30 kΩ, VR=0 V) + LPF + ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "6 芯 2×3 屏蔽线束（4× PD, COM, Pt1000）",
                "dimensions": "44 × 44 × 14.80 mm（58×44 mm 法兰，壁厚 4.85 mm），约 45 g (Al 6061-T6)",
                "thermal": "−40…+110 °C，阴极散热焊盘（2×2 过孔）+ 0805 Pt1000",
                "radiation": "LEO ≤ 800 km，5 年；4.85/4.0 mm 铝壁 + 2.5 mm 掺铈玻璃，全无源探头",
            },
        },
        {
            "idx": 8,
            "short_name": "9. NOIP1SN2000A (2D)",
            "full_name": "9. 1× onsemi NOIP1SN2000A-QTI (PYTHON 2000) — 数字 2D 精太敏 (5×5 编码掩模)",
            "model_code": "DSS-NOIP1SN2000A-3D",
            "values": {
                "classification": "DSS 2D（高精度数字 CMOS 太阳敏感器，5×5 编码针孔掩模）",
                "detector": "1× onsemi NOIP1SN2000A-QTI（单色 CMOS 1920×1200，4.8 µm，全局快门，LCC-84）",
                "aperture": "5×5 Golomb 编码掩模（24× Ø80 µm + Ø110 µm 中心基准孔），H_ap = 4.00 mm",
                "optics": "Ø30 mm 三片堆叠：3.0 mm 掺铈玻璃 + 500–700 nm 滤光片 + ND 3.0 掩模 (1 ms)",
                "fov": "±36.0° (X) × ±19.7° (Y) 完整（25 斑）| ±42.1° × ±26.3° 扩展（9 斑）",
                "accuracy": "~2.48″（0.00069°，1σ）经 25 斑质心平均解算（0.05 px / √25）",
                "spectrum": "400–1000 nm（550 nm 量子效率 57%），片上 10 位 ADC，60 dB，180–230 fps",
                "interface": "8/4/2/1× LVDS (720 Mbps) + SPI ≤10 MHz + 72 MHz + 3× LCL + ADS122C04 (Pt1000)",
                "harness": "40 芯差分板间连接器（100 Ω LVDS + SPI + 3× LCL + Pt1000）",
                "dimensions": "64 × 50 × 19.60 mm（Al 6061-T6 整体壳，壁厚 5.8 mm + 白色遮光罩），约 98 g",
                "thermal": "−40…+85 °C (T_J)，功耗 0.37–1.45 W (待机 50 mW)，片上温度计 (0.75 °C/LSB) + Pt1000",
                "radiation": "LEO ≤ 800 km，5 年；3.0 mm 掺铈玻璃，LCL 上电时序（1.8→3.3→PIX >10 µs）",
            },
        },
    ],
    "AR": [
        {
            "idx": 0,
            "short_name": "1. 4× OPR2101 (4 شقوق)",
            "full_name": "1. 4× OPR2101 — صليب تفاضلي بـ 4 شقوق (FSS)",
            "model_code": "FSS-4xOPR2101-3D-A",
            "values": {
                "classification": "FSS (مستشعر شمس دقيق ثنائي المحور، حافة تفاضلية)",
                "detector": "4× TT Electronics OPR2101 (سيراميك 7.24×6.35 مم، مصفوفة 6 عناصر 1-2-2-1)",
                "aperture": "4 شقوق 3.20×6.60 مم في قناع كروم-كوارتز، H_ap = 1.60 مم",
                "optics": "زجاج سيريوم 2 مم (CMG/K508) + مرشح نطاق 500–700 نانومتر",
                "fov": "±40.5° × ±40.5° (منطقة تحليلية خطية مجزأة دقيقة)",
                "accuracy": "≤ 0.05° (3σ)، إلغاء نسبي لانحراف AM0 وTID",
                "spectrum": "400–1100 نانومتر (ذروة 880 نانومتر)، I_ph ≈ 0.24 mA (AM0)، 16/24 بت",
                "interface": "4× TIA OPA388 (Rf=1.0 kΩ, VR=0 V) + ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "ضفيرة محمية 6 أسلاك 2×3 (4× PD, COM, Pt1000)",
                "dimensions": "44 × 44 × 16.17 مم (شفة 58×44 مم)، ~48 جم (Al-Mg6)",
                "thermal": "−60…+115 °C، مستشعر Pt1000 (0805) مدمج باللوحة المتقاطعة",
                "radiation": "LEO ≤ 800 كم، 5 سنوات؛ رأس سلبي كامل (TIA/ADC داخل مقصورة القمر)",
            },
        },
        {
            "idx": 1,
            "short_name": "2. 4× OPR2101 (مركزي)",
            "full_name": "2. 4× OPR2101 — مركز ثقل 6 بكسل باحتياطي مزدوج (صليب)",
            "model_code": "FSS-4xOPR2101-3D-B",
            "values": {
                "classification": "FSS (مستشعر شمس دقيق ثنائي المحور باحتياطي ساخن/بارد 100%)",
                "detector": "4× TT Electronics OPR2101 (24 شريحة Si PIN مستقلة، خطوة 1.00 مم)",
                "aperture": "4 شقوق ضيقة 1.44×5.60 مم فوق 4 صفوف (A; F+B; E+C; D)، H_ap = 1.60 مم",
                "optics": "نافذة سيريوم 2 مم مقاومة للإشعاع + مرشح نطاق 500–700 نانومتر",
                "fov": "±41.2° × ±41.2° (مراكز ثقل مستقلة X_PRI/RED وY_PRI/RED)",
                "accuracy": "≤ 0.03° (3σ)، ترجيح دون البكسل عبر 4 صفوف",
                "spectrum": "400–1100 نانومتر، 6 قنوات لكل مصفوفة، تطبيع ذاتي",
                "interface": "2× MUX8 → OPA388 (TIA+LPF) → ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "ضفيرة محمية 28 سن Ø6.4 مم (24 PD + 2× COM + 2× Pt1000)",
                "dimensions": "44 × 44 × 16.17 مم (هيكل متقاطع موحد)، ~52 جم",
                "thermal": "−60…+115 °C، مستشعرا Pt1000 احتياطيان (رئيسي/احتياطي)",
                "radiation": "LEO ≤ 800 كم، 5 سنوات؛ فصل غلفاني لقنوات A/B",
            },
        },
        {
            "idx": 2,
            "short_name": "3. 4× VEML4031 (هرم)",
            "full_name": "3. 4× VEML4031X00/40311X00 — هرم رباعي الأوجه 45° (MSS)",
            "model_code": "MSS-4xVEML4031-Pyramid",
            "values": {
                "classification": "MSS (مستشعر شمس رقمي متوسط بجيب التمام، 4 أوجه 45°)",
                "detector": "2× Vishay VEML4031X00 (0x29) + 2× VEML40311X00 (0x10)، 4.38×1.45 مم",
                "aperture": "4 أوجه هرمية CNC مائلة 45° بنوافذ مثمنة",
                "optics": "4× نوافذ سيريوم Ø11×2 مم مع مخفف محايد ND 0.25",
                "fov": "±45.0° × ±45.0° (خطي S = tan(θ)، التقاط خشن ±60°)",
                "accuracy": "≤ 0.25° (باستثناء خطأ انعكاس الأرض في النطاق المرئي)",
                "spectrum": "مرئي + IR (ALS/IR، محول ADC 16 بت مدمج بكل شريحة)",
                "interface": "ناقلان I²C معزولان (ISO1540) + 4× LCL (10 mA) + ADS122C04 (Pt1000)",
                "harness": "كابل محمي (I²C_X, I²C_Y, 4× VDD_LCL, Pt1000)",
                "dimensions": "66 × 52 × 19.70 مم (هرم ألمنيوم CNC)، ~78 جم",
                "thermal": "−40…+105 °C (AEC-Q100)، مستشعر Pt1000 في قمة الهرم",
                "radiation": "LEO ≤ 800 كم، 5 سنوات؛ حماية SEL (4× LCL 10 mA / 200 ms)",
            },
        },
        {
            "idx": 3,
            "short_name": "4. Hamamatsu S5980",
            "full_name": "4. 1× Hamamatsu S5980 — ثنائي PIN رباعي الأرباع (FSS)",
            "model_code": "FSS-2Axis-QuadPIN",
            "values": {
                "classification": "FSS (مستشعر شمس دقيق مدمج ثنائي المحور رباعي)",
                "detector": "1× Hamamatsu S5980 (سيراميك SMD، 4× 2.5×2.5 مم، مساحة فعالة 5×5 مم)",
                "aperture": "فتحة مربعة 2.50 × 2.50 مم عند H_ap = 2.00 مم",
                "optics": "نافذة سيريوم + مرشح نطاق 500–700 نانومتر (يكبح انعكاس IR)",
                "fov": "±32.0° × ±32.0° (منطقة نسبية خطية S = ±1)",
                "accuracy": "≤ 0.04° (3σ)، إزاحة نسبية للأرباع (A+D مقابل B+C)",
                "spectrum": "320–1100 نانومتر (ذروة 960 نانومتر)، I_ph ≈ 0.90 mA/ربع (AM0)",
                "interface": "4× TIA OPA388 (Rf=1.0 kΩ, PGA 1×/2×) + ADS124S08 / 2× ADS122C04",
                "harness": "ضفيرة محمية 6 أسلاك 2×3 (QA..QD، مهبط، Pt1000)",
                "dimensions": "34 × 34 × 16.40 مم (شفة تثبيت 48×34 مم)، ~28 جم",
                "thermal": "−40…+100 °C، مستشعر Pt1000 (0805) بجانب سيراميك S5980",
                "radiation": "LEO ≤ 800 كم، 5 سنوات؛ مقطع عرضي صغير جداً، رأس سلبي",
            },
        },
        {
            "idx": 4,
            "short_name": "5. 1× FD-19KK (TO)",
            "full_name": "5. 1× FD-19KK (فئة A/B) — رباعي PIN محكم TO-Can (FSS)",
            "model_code": "FSS-FD19KK-3D",
            "values": {
                "classification": "FSS (مستشعر فائق الدقة ضيق FOV بغلاف TO محكم)",
                "detector": "1× FD-19KK فئة A/B (غلاف TO Ø7.2 مم، 4× 1.0×1.0 مم، فجوة 0.05 مم)",
                "aperture": "ثقب مربع 1.00 × 1.00 مم في قناع كوارتز Ø24 مم، H_ap = 2.00 مم",
                "optics": "قناع كروم-كوارتز + إطار أمامي أبيض حراري منخفض α_s/ε",
                "fov": "±13.4° × ±13.4° (منطقة خطية، تعويض الفجوة الميتة A_eff = 0.95 مم)",
                "accuracy": "≤ 0.015° (~0.79″/LSB عند 16 بت)، معادلة عكسية دقيقة للفجوة الميتة",
                "spectrum": "400–1100 نانومتر (ذروة 850 نانومتر)، I_ph ≈ 0.14 mA (AM0)، تيار ظلام منخفض",
                "interface": "4× TIA OPA388 (PGA 4×/8×) + ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "ضفيرة محمية 6 أسلاك 2×3 (L1..L4، مهبط L5، Pt1000)",
                "dimensions": "34 × 34 × 22.75 مم (طوق نحاسي حراري + إطار أبيض)، ~44 جم",
                "thermal": "−60…+60 °C (صارم ≤ +60 °C!)، طوق نحاسي + Pt1000 على لوحة Ø20 مم",
                "radiation": "LEO ≤ 800 كم، 5 سنوات؛ غلاف معدن-زجاج محكم، رأس سلبي",
            },
        },
        {
            "idx": 5,
            "short_name": "6. TCD1254GFG (CCD)",
            "full_name": "6. 1× Toshiba TCD1254GFG — مستشعر CCD خطي بشق N (2500 px, FSS)",
            "model_code": "FSS-TCD1254GFG-3D",
            "values": {
                "classification": "FSS (مستشعر شمس دقيق رقمي ثنائي المحور CCD بشق N)",
                "detector": "1× Toshiba TCD1254GFG (GLCC-16، 2500 بكسل فعال، خطوة 5.25 µm، 13.125 مم)",
                "aperture": "قناع كروم بشق N (شقان متوازيان + شق مائل 45°، D0=3.20 مم، H_ap=4.50 مم)",
                "optics": "قناع كروم-كوارتز + غطاء أبيض حراري (α_s/ε)، غالق إلكتروني SH/ICG",
                "fov": "±32.9° (θX) × ±31.4° (θY) — قراءة متزامنة لـ 3 قمم في سطر واحد",
                "accuracy": "≤ 0.0033° (~12″ مركز ثقل دون البكسل للقمم P1, P2, P3)",
                "spectrum": "400–1000 نانومتر، 2500 بكسل، خرج فيديو OS 1 MHz (ساعة φM = 2 MHz)",
                "interface": "OPA350/OPA388 (عازل OS+LPF) + 74HC04 + ADC سريع MCU + ADS124S08/122C04",
                "harness": "ضفيرة محمية 12 سلكاً 2×6 (OS, φM, ICG, SH, PWR, Pt1000, سخان)",
                "dimensions": "44 × 36 × 20.20 مم (Al-Mg6 + غطاء شمسي أبيض)، ~56 جم",
                "thermal": "−25…+60 °C (تشغيل)، Pt1000 + سخان دقيق 1206 22 Ω (PWM < −15 °C)",
                "radiation": "LEO ≤ 800 كم، 5 سنوات؛ تعريض تلقائي ICG يعوض TID وتيار الظلام",
            },
        },
        {
            "idx": 6,
            "short_name": "7. 4× AS7331-AQF (UV)",
            "full_name": "7. 4× ams OSRAM AS7331-AQF — هرم UV مضاد للانعكاس (45°, MSS)",
            "model_code": "MSS-4xAS7331-3D",
            "values": {
                "classification": "MSS (مستشعر شمس UV رقمي مضاد للانعكاس الأرضي، 4 أوجه 45°)",
                "detector": "4× ams OSRAM AS7331-AQF (OLGA-16، 3.0×2.0 مم، UVA/UVB/UVC)",
                "aperture": "4 أوجه هرمية 45°، حواجب دائرية ونوافذ UV Ø13×2 مم",
                "optics": "4× كوارتز UV مصهور KU-1/JGS1 (بدون سيريوم! T_UVC ≥ 92%)، 0% انعكاس",
                "fov": "±45.0° × ±45.0° (هرم جيب التمام S = tan(θ)، التقاط ±60°)",
                "accuracy": "≤ 0.15° (محصن ضد أخطاء انعكاس الأرض في LEO البالغة 10–15°!)",
                "spectrum": "UVC 240–280 نانومتر (حجب الأوزون) + UVB/UVA، 16 بت، GAIN 1–2048×",
                "interface": "ناقل I²C واحد 400 kHz (0x74..0x77، بدون MUX!) + ISO1540 + 4× LCL + ADS122C04",
                "harness": "كابل محمي (1× I²C, SYN/READY, 4× VDD_LCL, Pt1000, REXT 3.3 MΩ)",
                "dimensions": "72 × 58 × 21.20 مم (هرم ألمنيوم CNC)، ~92 جم",
                "thermal": "−40…+125 °C (AEC-Q100 Grade 1)، مستشعر T داخلي + Pt1000 بالقمة",
                "radiation": "LEO ≤ 800 كم، 5 سنوات؛ كوارتز KU-1 نقي مقاوم للاسمرار UV، 4× LCL",
            },
        },
        {
            "idx": 7,
            "short_name": "8. 4× VEMD5510 (V(λ))",
            "full_name": "8. 4× Vishay VEMD5510FX01 — مستشعر FSS تفاضلي 4 شقوق (V(λ) 540 nm)",
            "model_code": "FSS-4xVEMD5510-3D",
            "values": {
                "classification": "FSS (مستشعر شمس دقيق ثنائي المحور، 4 شقوق، نطاق V(λ) 540 نانومتر)",
                "detector": "4× Vishay VEMD5510FX01 (QFN 4.0×5.0×0.9 مم، 7.5 مم²، AEC-Q101، ±65°)",
                "aperture": "4 شقوق بلا شطف 2.00×4.80 مم عند H_ap = 1.90 مم (منطقة 1.80×3.00 مم)",
                "optics": "مكدس زجاجين Ø34 مم: قناع KU-1 1.5 مم + زجاج سيريوم 2.5 مم (بدون IR-cut)",
                "fov": "±25.1° × ±25.1° (منطقة خطية نظيفة بلا شطف، مخروط ±36°)",
                "accuracy": "≤ 0.03° (~1.49″/LSB عند 16 بت)، استرجاع نسبي بدون انحراف AM0",
                "spectrum": "420–620 نانومتر (ذروة 540 نانومتر V(λ)، أعمى لـ IR)، I_ra = 0.7 µA @ 100 lx",
                "interface": "4× TIA OPA388 (Rf=3.30 kΩ, VR=0 V) + LPF + ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "ضفيرة محمية 6 أسلاك 2×3 (4× PD, COM, Pt1000)",
                "dimensions": "44 × 44 × 14.80 مم (شفة 58×44 مم، جدار 4.85 مم)، ~45 جم (Al 6061-T6)",
                "thermal": "−40…+110 °C، وسائد حرارية للمهبط (2×2 vías) + Pt1000 0805",
                "radiation": "LEO ≤ 800 كم، 5 سنوات؛ جدران 4.85/4.0 مم + سيريوم 2.5 مم، رأس سلبي",
            },
        },
        {
            "idx": 8,
            "short_name": "9. NOIP1SN2000A (2D)",
            "full_name": "9. 1× onsemi NOIP1SN2000A-QTI (PYTHON 2000) — مستشعر DSS رقمي 2D (قناع 5×5)",
            "model_code": "DSS-NOIP1SN2000A-3D",
            "values": {
                "classification": "DSS 2D (مستشعر CMOS رقمي عالي الدقة بقناع مشفّر 5×5)",
                "detector": "1× onsemi NOIP1SN2000A-QTI (CMOS أحادي 1920×1200، 4.8 µm، غالق شامل، LCC-84)",
                "aperture": "قناع مشفر Golomb 5×5 (24× Ø80 µm + Ø110 µm مركزي)، H_ap = 4.00 مم",
                "optics": "مكدس Ø30 مم: زجاج سيريوم 3.0 مم + مرشح 500–700 نانومتر + قناع ND 3.0 (1 ms)",
                "fov": "±36.0° (X) × ±19.7° (Y) كامل (25 بقعة) | ±42.1° × ±26.3° ممتد (9 بقع)",
                "accuracy": "~2.48″ (0.00069°, 1σ) بمتوسط مركز الثقل لـ 25 بقعة (0.05 px / √25)",
                "spectrum": "400–1000 نانومتر (QE 57% @ 550 نانومتر)، ADC 10 بت مدمج، 60 dB، 180–230 fps",
                "interface": "8/4/2/1× LVDS (720 Mbps) + SPI ≤10 MHz + 72 MHz + 3× LCL + ADS122C04 (Pt1000)",
                "harness": "موصل تفاضلي 40 سناً (LVDS 100 Ω + SPI + 3× LCL + Pt1000)",
                "dimensions": "64 × 50 × 19.60 مم (Al 6061-T6 أحادي، جدران 5.8 مم + حاجب أبيض)، ~98 جم",
                "thermal": "−40…+85 °C (T_J)، استهلاك 0.37–1.45 W (50 mW استعداد)، Tsensor + Pt1000",
                "radiation": "LEO ≤ 800 كم، 5 سنوات؛ سيريوم 3.0 مم، تسلسل LCL (1.8→3.3→PIX >10 µs)",
            },
        },
    ],
    "FA": [
        {
            "idx": 0,
            "short_name": "1. 4× OPR2101 (۴ شکاف)",
            "full_name": "1. 4× OPR2101 — صلیب تفاضلی ۴ شکافه (FSS)",
            "model_code": "FSS-4xOPR2101-3D-A",
            "values": {
                "classification": "FSS (حسگر خورشیدی دقیق دومحوره، لبه چاقویی تفاضلی)",
                "detector": "4× TT Electronics OPR2101 (سرامیکی 7.24×6.35 میلی‌متر، خوشه ۶ عنصری 1-2-2-1)",
                "aperture": "۴ شکاف 3.20×6.60 میلی‌متر در ماسک کروم-کوارتز، H_ap = 1.60 میلی‌متر",
                "optics": "شیشه سریم 2 میلی‌متر (CMG/K508) + فیلتر میان‌گذر 500–700 نانومتر",
                "fov": "±40.5° × ±40.5° (ناحیه تحلیلی تکه‌خطی دقیق)",
                "accuracy": "≤ 0.05° (3σ)، حذف نسبتی رانش AM0 و TID",
                "spectrum": "400–1100 نانومتر (قله 880 نانومتر)، I_ph ≈ 0.24 mA (AM0)، ۱۶/۲۴ بیت",
                "interface": "4× TIA OPA388 (Rf=1.0 kΩ, VR=0 V) + ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "دسته سیم شیلددار ۶ رشته 2×3 (4× PD, COM, Pt1000)",
                "dimensions": "44 × 44 × 16.17 میلی‌متر (فلنج 58×44 میلی‌متر)، ~48 گرم (Al-Mg6)",
                "thermal": "−60…+115 °C، سنسور Pt1000 (0805) روی برد صلیبی",
                "radiation": "LEO ≤ 800 کیلومتر، ۵ سال؛ هد کاملاً غیرفعال (TIA/ADC در محفظه ماهواره)",
            },
        },
        {
            "idx": 1,
            "short_name": "2. 4× OPR2101 (مرکز جرم)",
            "full_name": "2. 4× OPR2101 — مرکز جرم ۶ پیکسلی با افزونگی ۲× (صلیب)",
            "model_code": "FSS-4xOPR2101-3D-B",
            "values": {
                "classification": "FSS (حسگر خورشیدی دقیق دومحوره با افزونگی گرم/سرد ۱۰۰٪)",
                "detector": "4× TT Electronics OPR2101 (۲۴ دای مستقل Si PIN، گام 1.00 میلی‌متر)",
                "aperture": "۴ شکاف باریک 1.44×5.60 میلی‌متر روی ۴ ردیف (A; F+B; E+C; D)، H_ap = 1.60 میلی‌متر",
                "optics": "پنجره سریم 2 میلی‌متر مقاوم به تابش + فیلتر میان‌گذر 500–700 نانومتر",
                "fov": "±41.2° × ±41.2° (مراکز جرم مستقل X_PRI/RED و Y_PRI/RED)",
                "accuracy": "≤ 0.03° (3σ)، وزن‌دهی زیرپیکسلی روی ۴ ردیف",
                "spectrum": "400–1100 نانومتر، ۶ کانال در هر خوشه، خودنرمال‌شونده",
                "interface": "2× MUX8 ← OPA388 (TIA+LPF) ← ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "دسته سیم شیلددار ۲۸ پین Ø6.4 میلی‌متر (24 PD + 2× COM + 2× Pt1000)",
                "dimensions": "44 × 44 × 16.17 میلی‌متر (بدنه صلیبی یکپارچه)، ~52 گرم",
                "thermal": "−60…+115 °C، دو سنسور Pt1000 افزونه (اصلی/پشتیبان)",
                "radiation": "LEO ≤ 800 کیلومتر، ۵ سال؛ جداسازی گالوانیکی کانال‌های A/B",
            },
        },
        {
            "idx": 2,
            "short_name": "3. 4× VEML4031 (هرم)",
            "full_name": "3. 4× VEML4031X00/40311X00 — هرم ۴ وجهی 45° (MSS)",
            "model_code": "MSS-4xVEML4031-Pyramid",
            "values": {
                "classification": "MSS (حسگر خورشیدی کسینوسی دیجیتال متوسط، ۴ وجه 45°)",
                "detector": "2× Vishay VEML4031X00 (0x29) + 2× VEML40311X00 (0x10)، 4.38×1.45 میلی‌متر",
                "aperture": "۴ وجه هرمی CNC با شیب 45° و پنجره‌های هشت‌ضلعی",
                "optics": "4× پنجره سریم Ø11×2 میلی‌متر با تضعیف‌کننده خنثی ND 0.25",
                "fov": "±45.0° × ±45.0° (خطی S = tan(θ)، اکتساب درشت ±60°)",
                "accuracy": "≤ 0.25° (بدون احتساب خطای آلبدوی زمین در باند مرئی)",
                "spectrum": "مرئی + IR (ALS/IR، مبدل ADC ۱۶ بیتی داخلی در هر تراشه)",
                "interface": "دو گذرگاه I²C ایزوله (ISO1540) + 4× LCL (10 mA) + ADS122C04 (Pt1000)",
                "harness": "کابل شیلددار (I²C_X, I²C_Y, 4× VDD_LCL, Pt1000)",
                "dimensions": "66 × 52 × 19.70 میلی‌متر (هرم آلومینیومی CNC)، ~78 گرم",
                "thermal": "−40…+105 °C (AEC-Q100)، سنسور Pt1000 در رأس هرم",
                "radiation": "LEO ≤ 800 کیلومتر، ۵ سال؛ حفاظت SEL (4× LCL 10 mA / 200 ms)",
            },
        },
        {
            "idx": 3,
            "short_name": "4. Hamamatsu S5980",
            "full_name": "4. 1× Hamamatsu S5980 — فتودیود PIN چهارربعی (FSS)",
            "model_code": "FSS-2Axis-QuadPIN",
            "values": {
                "classification": "FSS (حسگر خورشیدی دقیق فشرده دومحوره چهارربعی)",
                "detector": "1× Hamamatsu S5980 (سرامیکی SMD، 4× 2.5×2.5 میلی‌متر، ناحیه فعال 5×5 میلی‌متر)",
                "aperture": "روزنه سوزنی مربعی 2.50 × 2.50 میلی‌متر در H_ap = 2.00 میلی‌متر",
                "optics": "پنجره سریم + فیلتر میان‌گذر 500–700 نانومتر (تضعیف آلبدو IR)",
                "fov": "±32.0° × ±32.0° (ناحیه نسبتی خطی S = ±1)",
                "accuracy": "≤ 0.04° (3σ)، جابه‌جایی نسبتی چهارربع (A+D در برابر B+C)",
                "spectrum": "320–1100 نانومتر (قله 960 نانومتر)، I_ph ≈ 0.90 mA/ربع (AM0)",
                "interface": "4× TIA OPA388 (Rf=1.0 kΩ, PGA 1×/2×) + ADS124S08 / 2× ADS122C04",
                "harness": "دسته سیم شیلددار ۶ رشته 2×3 (QA..QD، کاتد، Pt1000)",
                "dimensions": "34 × 34 × 16.40 میلی‌متر (فلنج نصب 48×34 میلی‌متر)، ~28 گرم",
                "thermal": "−40…+100 °C، سنسور Pt1000 (0805) در کنار بدنه سرامیکی S5980",
                "radiation": "LEO ≤ 800 کیلومتر، ۵ سال؛ سطح مقطع کمینه، هد غیرفعال",
            },
        },
        {
            "idx": 4,
            "short_name": "5. 1× FD-19KK (TO)",
            "full_name": "5. 1× FD-19KK (گروه A/B) — چهارربعی هرمتیک TO-Can (FSS)",
            "model_code": "FSS-FD19KK-3D",
            "values": {
                "classification": "FSS (حسگر فوق‌دقیق با FOV باریک در محفظه TO هرمتیک)",
                "detector": "1× FD-19KK گروه A/B (TO هرمتیک Ø7.2 میلی‌متر، 4× 1.0×1.0 میلی‌متر، شکاف 0.05 میلی‌متر)",
                "aperture": "روزنه مربعی 1.00 × 1.00 میلی‌متر در ماسک کوارتز Ø24 میلی‌متر، H_ap = 2.00 میلی‌متر",
                "optics": "ماسک کروم-کوارتز + قاب جلویی سفید کنترل حرارتی کم‌α_s/ε",
                "fov": "±13.4° × ±13.4° (ناحیه خطی، جبران شکاف مرده A_eff = 0.95 میلی‌متر)",
                "accuracy": "≤ 0.015° (~0.79″/LSB در ۱۶ بیت)، فرمول معکوس دقیق شکاف مرده",
                "spectrum": "400–1100 نانومتر (قله 850 نانومتر)، I_ph ≈ 0.14 mA (AM0)، جریان تاریکی پایین",
                "interface": "4× TIA OPA388 (PGA 4×/8×) + ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "دسته سیم شیلددار ۶ رشته 2×3 (L1..L4، کاتد L5، Pt1000)",
                "dimensions": "34 × 34 × 22.75 میلی‌متر (کلت حرارتی مس + قاب سفید)، ~44 گرم",
                "thermal": "−60…+60 °C (اکیداً ≤ +60 °C!)، کلت مسی + Pt1000 روی PCB Ø20 میلی‌متر",
                "radiation": "LEO ≤ 800 کیلومتر، ۵ سال؛ محفظه فلز-شیشه هرمتیک، هد غیرفعال",
            },
        },
        {
            "idx": 5,
            "short_name": "6. TCD1254GFG (CCD)",
            "full_name": "6. 1× Toshiba TCD1254GFG — حسگر CCD خطی شکاف N (2500 px, FSS)",
            "model_code": "FSS-TCD1254GFG-3D",
            "values": {
                "classification": "FSS (حسگر خورشیدی دقیق دیجیتال دومحوره CCD با شکاف N)",
                "detector": "1× Toshiba TCD1254GFG (GLCC-16، 2500 پیکسل فعال، گام 5.25 µm، 13.125 میلی‌متر)",
                "aperture": "ماسک کروم شکاف N (۲ شکاف موازی + ۱ مورب 45°، D0=3.20 میلی‌متر، H_ap=4.50 میلی‌متر)",
                "optics": "ماسک کروم-کوارتز + پوشش سفید حرارتی (α_s/ε)، شاتر الکترونیکی SH/ICG",
                "fov": "±32.9° (θX) × ±31.4° (θY) — خوانش همزمان ۳ قله در یک خط",
                "accuracy": "≤ 0.0033° (~12″ مرکز جرم زیرپیکسلی روی ۳ قله P1, P2, P3)",
                "spectrum": "400–1000 نانومتر، 2500 پیکسل، خروجی ویدیو OS 1 MHz (ساعت φM = 2 MHz)",
                "interface": "OPA350/OPA388 (بافر OS+LPF) + 74HC04 + ADC سریع MCU + ADS124S08/122C04",
                "harness": "دسته سیم شیلددار ۱۲ رشته 2×6 (OS, φM, ICG, SH, PWR, Pt1000, هیتر)",
                "dimensions": "44 × 36 × 20.20 میلی‌متر (Al-Mg6 + آفتاب‌گیر سفید)، ~56 گرم",
                "thermal": "−25…+60 °C (کاری)، Pt1000 + میکروهیتر 1206 22 Ω (PWM < −15 °C)",
                "radiation": "LEO ≤ 800 کیلومتر، ۵ سال؛ نوردهی خودکار ICG اثر TID و جریان تاریکی را جبران می‌کند",
            },
        },
        {
            "idx": 6,
            "short_name": "7. 4× AS7331-AQF (UV)",
            "full_name": "7. 4× ams OSRAM AS7331-AQF — هرم UV ضدآلبدو (45°, MSS)",
            "model_code": "MSS-4xAS7331-3D",
            "values": {
                "classification": "MSS (حسگر خورشیدی UV دیجیتال ضدآلبدو، ۴ وجه 45°)",
                "detector": "4× ams OSRAM AS7331-AQF (OLGA-16، 3.0×2.0 میلی‌متر، UVA/UVB/UVC)",
                "aperture": "۴ وجه هرمی 45°، آفتاب‌گیرهای دایره‌ای و پنجره‌های UV Ø13×2 میلی‌متر",
                "optics": "4× کوارتز UV ذوبی KU-1/JGS1 (بدون سریم! T_UVC ≥ 92%)، 0% آلبدو",
                "fov": "±45.0° × ±45.0° (هرم کسینوسی S = tan(θ)، اکتساب ±60°)",
                "accuracy": "≤ 0.15° (مصون در برابر خطای ۱۰–۱۵° آلبدوی زمین در مدار LEO!)",
                "spectrum": "UVC 240–280 نانومتر (حجاب اوزون) + UVB/UVA، ۱۶ بیتی، GAIN 1–2048×",
                "interface": "گذرگاه واحد I²C 400 kHz (0x74..0x77 بدون MUX!) + ISO1540 + 4× LCL + ADS122C04",
                "harness": "کابل شیلددار (1× I²C, SYN/READY, 4× VDD_LCL, Pt1000, REXT 3.3 MΩ)",
                "dimensions": "72 × 58 × 21.20 میلی‌متر (هرم آلومینیومی CNC)، ~92 گرم",
                "thermal": "−40…+125 °C (AEC-Q100 Grade 1)، دماسنج داخلی + Pt1000 در رأس",
                "radiation": "LEO ≤ 800 کیلومتر، ۵ سال؛ کوارتز خالص KU-1 مقاوم به سولاریزاسیون UV، 4× LCL",
            },
        },
        {
            "idx": 7,
            "short_name": "8. 4× VEMD5510 (V(λ))",
            "full_name": "8. 4× Vishay VEMD5510FX01 — حسگر FSS تفاضلی ۴ شکافه (V(λ) 540 nm)",
            "model_code": "FSS-4xVEMD5510-3D",
            "values": {
                "classification": "FSS (حسگر خورشیدی دقیق دومحوره، ۴ شکاف، باند V(λ) 540 نانومتر)",
                "detector": "4× Vishay VEMD5510FX01 (QFN 4.0×5.0×0.9 میلی‌متر، 7.5 mm²، AEC-Q101، ±65°)",
                "aperture": "۴ شکاف بدون پخ 2.00×4.80 میلی‌متر در H_ap = 1.90 میلی‌متر (ناحیه 1.80×3.00 میلی‌متر)",
                "optics": "پشته دو شیشه Ø34 میلی‌متر: ماسک KU-1 1.5 میلی‌متر + شیشه سریم 2.5 میلی‌متر (بدون IR-cut)",
                "fov": "±25.1° × ±25.1° (ناحیه خطی تمیز بدون پخ، مخروط ±36°)",
                "accuracy": "≤ 0.03° (~1.49″/LSB در ۱۶ بیت)، بازیابی نسبتی بدون رانش AM0",
                "spectrum": "420–620 نانومتر (قله 540 نانومتر V(λ)، کور به IR)، I_ra = 0.7 µA @ 100 lx",
                "interface": "4× TIA OPA388 (Rf=3.30 kΩ, VR=0 V) + LPF + ADS124S08 (SPI) / 2× ADS122C04 (I²C)",
                "harness": "دسته سیم شیلددار ۶ رشته 2×3 (4× PD, COM, Pt1000)",
                "dimensions": "44 × 44 × 14.80 میلی‌متر (فلنج 58×44 میلی‌متر، دیواره 4.85 میلی‌متر)، ~45 گرم",
                "thermal": "−40…+110 °C، پدهای حرارتی کاتد (2×2 via) + سنسور Pt1000 0805",
                "radiation": "LEO ≤ 800 کیلومتر، ۵ سال؛ دیواره‌های 4.85/4.0 میلی‌متر + سریم 2.5 میلی‌متر، هد غیرفعال",
            },
        },
        {
            "idx": 8,
            "short_name": "9. NOIP1SN2000A (2D)",
            "full_name": "9. 1× onsemi NOIP1SN2000A-QTI (PYTHON 2000) — حسگر DSS دیجیتال 2D (ماسک 5×5)",
            "model_code": "DSS-NOIP1SN2000A-3D",
            "values": {
                "classification": "DSS 2D (حسگر CMOS دیجیتال فوق‌دقیق با ماسک کدگذاری‌شده 5×5)",
                "detector": "1× onsemi NOIP1SN2000A-QTI (CMOS تک‌رنگ 1920×1200، 4.8 µm، شاتر سراسری، LCC-84)",
                "aperture": "ماسک کدگذاری‌شده Golomb 5×5 (24× Ø80 µm + Ø110 µm مرکزی)، H_ap = 4.00 میلی‌متر",
                "optics": "پشته Ø30 میلی‌متر: شیشه سریم 3.0 میلی‌متر + فیلتر 500–700 نانومتر + ماسک ND 3.0 (1 ms)",
                "fov": "±36.0° (X) × ±19.7° (Y) کامل (۲۵ لکه) | ±42.1° × ±26.3° گسترده (۹ لکه)",
                "accuracy": "~2.48″ (0.00069°, 1σ) با میانگین مرکز جرم ۲۵ لکه (0.05 px / √25)",
                "spectrum": "400–1000 نانومتر (QE 57% @ 550 نانومتر)، ADC ۱۰ بیتی داخلی، 60 dB، 180–230 fps",
                "interface": "8/4/2/1× LVDS (720 Mbps) + SPI ≤10 MHz + 72 MHz + 3× LCL + ADS122C04 (Pt1000)",
                "harness": "کانکتور تفاضلی ۴۰ پین (LVDS 100 Ω + SPI + 3× LCL + Pt1000)",
                "dimensions": "64 × 50 × 19.60 میلی‌متر (Al 6061-T6 یکپارچه، دیواره 5.8 میلی‌متر + بافل سفید)، ~98 گرم",
                "thermal": "−40…+85 °C (T_J)، توان 0.37–1.45 W (50 mW آماده‌باش)، Tsensor (0.75 °C/LSB) + Pt1000",
                "radiation": "LEO ≤ 800 کیلومتر، ۵ سال؛ سریم 3.0 میلی‌متر، توالی LCL (1.8→3.3→PIX >10 µs)",
            },
        },
    ],
}


def get_sensor_tech_specs(lang):
    """Return (row_keys, specs_list) for any of the 11 supported languages."""
    key = lang if lang in SPEC_ROW_KEYS else "EN"
    return SPEC_ROW_KEYS[key], SENSOR_TECH_SPECS[key]


# =============================================================================
# FULL ENGINEERING PDF REPORT EXPORTER (SUMMARY, SPECS, 3D, WIRING, E3, CODE)
# =============================================================================
PDF_I18N = {
    "RU": {
        "sub": "Автор: {author} ({e1}, {e2}) | Версия {ver} | Стр. {page}",
        "p1_title": "ОТЧЁТ СИМУЛЯЦИИ СОЛНЕЧНЫХ ДАТЧИКОВ КА (НОО ≤ 800 км, САС 5 ЛЕТ)",
        "sec1": "1. ТЕКУЩЕЕ СОСТОЯНИЕ СИМУЛЯЦИИ",
        "lbl_ts": "Дата / время расчёта:",
        "lbl_sensor": "Выбранный датчик:",
        "lbl_true": "Заданные углы Солнца:",
        "lbl_calc": "Вычисленные углы:",
        "lbl_norm": "Нормированный отклик:",
        "sec2": "2. ПОКАЗАНИЯ КАНАЛОВ ДАТЧИКА (ТЕЛЕМЕТРИЯ)",
        "sec3": "3. СВОДНЫЕ ПАРАМЕТРЫ ВСЕХ 9 АРХИТЕКТУР (НОО ≤ 800 км, 5 ЛЕТ)",
        "arch_notes": [
            ("1) 4× OPR2101 — 4-щелевая дифференциальная (FSS-4xOPR2101-3D-A):", "Корпус 44×44×16.17 мм, 2D-кластер 1-2-2-1, щели 3.20×6.60 мм на H_ap=1.60 мм. FOV ±40.5°, 4 канала ТИУ + Pt1000."),
            ("2) 4× OPR2101 — 6-пиксельная центроидная (FSS-4xOPR2101-3D-B):", "Корпус 44×44×16.17 мм, щели 1.44×5.60 мм над 4 рядами кластера (шаг 1.00 мм). FOV ±41.2°, 100% резерв, 28 конт."),
            ("3) 4× VEML4031X00/40311X00 — 4-гранная пирамида (α = 45°, MSS):", "Основание 66×52×19.70 мм, цериевые стёкла Ø11×2 мм (ND 0.25). FOV ±45°, 2× I²C (0x29/0x10), 4× LCL, S = tan(θ)."),
            ("4) 1× Hamamatsu S5980 — 4-квадрантный фотодиод (FSS_2Axis_QuadPIN):", "Корпус 34×34×16.40 мм, окно 2.50×2.50 мм на H_ap=2.00 мм, 4 квадранта. Линейный FOV ±32.0°, фильтр 500–700 нм."),
            ("5) 1× ФД-19КК (гр. А/Б) — 4-квадрантный металлостеклянный (FSS-FD19KK):", "Корпус 34×34×22.75 мм, 4 квадр. 1.0×1.0 мм (зазор 0.05), окно 1.0×1.0 на H=2.0 мм. FOV ±13.4° (~0.8″/LSB), T ≤ +60°C."),
            ("6) 1× Toshiba TCD1254GFG — N-щелевой линейный ПЗС (FSS-TCD1254GFG):", "2500 пикс. (шаг 5.25 мкм, L=13.125 мм), маска N на H_ap=4.50 мм (D0=3.20 мм). FOV ±31.4° (~12″), OPA350 + подогрев."),
            ("7) 4× ams OSRAM AS7331-AQF — антиальбедная УФ-пирамида (MSS-4xAS7331):", "Пирамида 45°, кварц КУ-1 (без Ce!), диапазон UVC 240–280 нм (нулевое альбедо Земли). FOV ±45°, 1× I²C (0x74..0x77)."),
            ("8) 4× Vishay VEMD5510FX01 — 4-щелевой дифференциальный ТСД (V(λ)) (FSS-4xVEMD5510-3D):", "44 × 44 × 14.80 мм (фланец 58×44 мм, стенка 4.85 мм), ~45 г (АМг6); 4 щели 2.00×4.80 мм без фаски на H_ap = 1.90 мм (чистая зона 1.80×3.00 мм); FOV ±25.1° × ±25.1° (чистая линейная зона без фаски, конус бленды ±36°); ≤ 0.03° (~1.49″/LSB при 16-бит), логометрическая инверсия без дрейфа AM0."),
            ("9) 1× onsemi NOIP1SN2000A-QTI (PYTHON 2000) — Цифровой 2D ТСД (5×5 маска) (DSS-NOIP1SN2000A-3D):", "64 × 50 × 19.60 мм (монолит АМг6, стенки 5.8 мм + белая бленда), ~98 г; Неравномерная кодовая маска 5×5 (24× Ø80 мкм + центр Ø110 мкм), H_ap = 4.00 мм; FOV ±36.0° (X) × ±19.7° (Y) — все 25 пятен | ±42.1° × ±26.3° (расшир. 9 пятен); ~2.48″ (0.00069°, 1σ) по усреднённому центроиду 25 пятен (0.05 пикс / √25)."),
        ],
        "specs_title": "ТЕХНИЧЕСКИЕ ХАРАКТЕРИСТИКИ СОЛНЕЧНЫХ ДАТЧИКОВ (МОДЕЛИ {range})",
        "param_col": "Параметр",
        "m3d_14": "3D МОДЕЛИ ДАТЧИКОВ (1–4) И ВЕКТОР ПАДЕНИЯ СОЛНЕЧНЫХ ЛУЧЕЙ",
        "wire_14": "СХЕМЫ ПОДКЛЮЧЕНИЯ И ЖГУТОВ (АРХИТЕКТУРЫ 1–4)",
        "e3_title": "ЭЛЕКТРИЧЕСКАЯ ПРИНЦИПИАЛЬНАЯ СХЕМА (Э3) — {chip}",
        "bom_hdr": "СПЕЦИФИКАЦИЯ КОМПОНЕНТОВ И ИНТЕРФЕЙСА (Э3)",
        "notes_hdr": "ПРИМЕЧАНИЯ:",
        "code_title": "КОД ВЫЧИСЛЕНИЯ УГЛОВ СОЛНЦА (ВСЕ 9 ДАТЧИКОВ)",
        "code_cont": "МАТЕМАТИЧЕСКИЕ МОДЕЛИ И КОД ВЫЧИСЛЕНИЯ УГЛОВ СОЛНЦА (ПРОДОЛЖЕНИЕ)",
        "m3d_58": "3D МОДЕЛИ ДАТЧИКОВ (5–8: ФД-19КК, TCD1254GFG, AS7331-AQF, VEMD5510)",
        "m3d_9": "3D МОДЕЛЬ ДАТЧИКА (9: ЦИФРОВОЙ 2D ТСД NOIP1SN2000A-QTI)",
        "wire_58": "СХЕМЫ ПОДКЛЮЧЕНИЯ И ЖГУТОВ (АРХИТЕКТУРЫ 5–8)",
        "wire_9": "СХЕМА ПОДКЛЮЧЕНИЯ И ЖГУТА (АРХИТЕКТУРА 9: NOIP1SN2000A-QTI)",
    },
    "EN": {
        "sub": "Author: {author} ({e1}, {e2}) | Version {ver} | Page {page}",
        "p1_title": "SPACECRAFT SUN SENSOR SIMULATION REPORT (LEO <= 800 km, 5-YEAR MISSION)",
        "sec1": "1. CURRENT SIMULATION STATE",
        "lbl_ts": "Timestamp:",
        "lbl_sensor": "Selected Sensor:",
        "lbl_true": "True Sun Angles:",
        "lbl_calc": "Computed Angles:",
        "lbl_norm": "Normalized Response:",
        "sec2": "2. SENSOR CHANNEL TELEMETRY",
        "sec3": "3. SUMMARY OF ALL 9 ARCHITECTURES (LEO ≤ 800 km, 5 YEARS)",
        "arch_notes": [
            ("1) 4× OPR2101 — 4-Slit Differential Knife-Edge (FSS-4xOPR2101-3D-A):", "44×44×16.17 mm body, 1-2-2-1 cluster, 3.20×6.60 mm slits at H_ap=1.60 mm. Linear FOV ±40.5°, 4 TIA channels + Pt1000."),
            ("2) 4× OPR2101 — 6-Pixel Centroid Redundant (FSS-4xOPR2101-3D-B):", "44×44×16.17 mm body, 1.44×5.60 mm slits over 4 cluster rows (1.00 mm pitch). FOV ±41.2°, 2× redundancy, 28-pin."),
            ("3) 4× VEML4031X00/40311X00 — 4-Sided Pyramid (45°, MSS):", "66×52×19.70 mm base, Ø11×2 mm Cerium ND 0.25 windows. FOV ±45°, dual I²C (0x29/0x10), 4× LCL, S = tan(θ)."),
            ("4) 1× Hamamatsu S5980 — 4-Quadrant PIN Photodiode (FSS):", "34×34×16.40 mm body, 2.50×2.50 mm pinhole at H_ap=2.00 mm. Linear FOV ±32.0°, 500–700 nm bandpass filter."),
            ("5) 1× FD-19KK (gr. A/B) — 4-Quadrant Hermetic TO-Can PIN (FSS):", "34×34×22.75 mm white body, 1.0×1.0 mm quads (0.05 gap), 1.0×1.0 pinhole at H=2.0 mm. FOV ±13.4° (~0.8″/LSB), T≤+60°C."),
            ("6) 1× Toshiba TCD1254GFG — N-Slit 2-Axis Linear CCD (FSS):", "2500 px (5.25 µm pitch, 13.125 mm), chrome N-slit at H_ap=4.50 mm (D0=3.20 mm). FOV ±31.4° (~12″), OPA350 + heater."),
            ("7) 4× ams OSRAM AS7331-AQF — Anti-Albedo UV 4-Sided Pyramid (MSS):", "45° pyramid, KU-1 UV fused silica (NO Ce!), UVC 240–280 nm (zero LEO Earth albedo). FOV ±45°, Single I²C 0x74..0x77."),
            ("8) 4× Vishay VEMD5510FX01 — 4-Slit Differential FSS (V(λ) 540 nm) (FSS-4xVEMD5510-3D):", "44 × 44 × 14.80 mm (flange 58×44 mm, 4.85 mm walls), ~45 g (Al 6061-T6); 4 chamfer-free chrome slits 2.00×4.80 mm at H_ap = 1.90 mm (1.80×3.00 mm zone); FOV ±25.1° × ±25.1° (clean chamfer-free linear zone, ±36° unvignetted cone); ≤ 0.03° (~1.49″/LSB @ 16-bit), ratiometric knife-edge free of AM0 drift."),
            ("9) 1× onsemi NOIP1SN2000A-QTI (PYTHON 2000) — Digital 2D Coded-Mask DSS (DSS-NOIP1SN2000A-3D):", "64 × 50 × 19.60 mm (monolithic Al 6061-T6, 5.8 mm walls + white bezel), ~98 g; 5×5 non-uniform Golomb coded mask (24× Ø80 µm + Ø110 µm fiducial), H_ap = 4.00 mm; FOV ±36.0° (X) × ±19.7° (Y) full 25-spot | ±42.1° × ±26.3° extended 9-spot; ~2.48″ (0.00069°, 1σ) via 25-spot averaged sub-pixel CoG (0.05 px / √25)."),
        ],
        "specs_title": "SUN SENSOR TECHNICAL SPECIFICATIONS TABLE (SENSORS {range})",
        "param_col": "Parameter",
        "m3d_14": "3D SENSOR GEOMETRIC MODELS (1–4) & INCIDENT SOLAR RAY VECTORS",
        "wire_14": "WIRING & HARNESS SCHEMATICS (ARCHITECTURES 1–4)",
        "e3_title": "ELECTRICAL CIRCUIT SCHEMATIC (E3) — {chip}",
        "bom_hdr": "COMPONENT BOM & INTERFACE SPECIFICATION (E3)",
        "notes_hdr": "DESIGN NOTES:",
        "code_title": "SUN ANGLE CALCULATION SOURCE CODE (ALL 9 SENSORS)",
        "code_cont": "MATHEMATICAL MODELS & SUN ANGLE CALCULATION SOURCE CODE (CONT.)",
        "m3d_58": "3D SENSOR GEOMETRIC MODELS (5–8: FD-19KK, TCD1254GFG, AS7331-AQF, VEMD5510)",
        "m3d_9": "3D SENSOR GEOMETRIC MODEL (9: DIGITAL 2D DSS NOIP1SN2000A-QTI)",
        "wire_58": "WIRING & HARNESS SCHEMATICS (ARCHITECTURES 5–8)",
        "wire_9": "WIRING & HARNESS SCHEMATIC (ARCHITECTURE 9: NOIP1SN2000A-QTI)",
    },
    "DE": {
        "sub": "Autor: {author} ({e1}, {e2}) | Version {ver} | Seite {page}",
        "p1_title": "SIMULATIONSBERICHT SONNENSENSOREN (LEO <= 800 km, 5 JAHRE)",
        "sec1": "1. AKTUELLER SIMULATIONSZUSTAND",
        "lbl_ts": "Zeitstempel:",
        "lbl_sensor": "Ausgewählter Sensor:",
        "lbl_true": "Wahre Sonnenwinkel:",
        "lbl_calc": "Berechnete Winkel:",
        "lbl_norm": "Normierte Antwort:",
        "sec2": "2. SENSORKANAL-TELEMETRIE",
        "sec3": "3. ÜBERSICHT ALLER 9 ARCHITEKTUREN (LEO ≤ 800 km, 5 JAHRE)",
        "arch_notes": [
            ("1) 4× OPR2101 — 4-Spalt-Differenzial (FSS-4xOPR2101-3D-A):", "Gehäuse 44×44×16.17 mm, 1-2-2-1-Cluster, Spalte 3.20×6.60 mm bei H_ap=1.60 mm. FOV ±40.5°, 4 TIA-Kanäle + Pt1000."),
            ("2) 4× OPR2101 — 6-Pixel-Schwerpunkt redundant (FSS-4xOPR2101-3D-B):", "Gehäuse 44×44×16.17 mm, Spalte 1.44×5.60 mm über 4 Reihen (1.00 mm Raster). FOV ±41.2°, 2× Redundanz, 28-Pin."),
            ("3) 4× VEML4031X00/40311X00 — 4-seitige Pyramide (45°, MSS):", "Basis 66×52×19.70 mm, Ø11×2 mm Cer-ND-0.25-Fenster. FOV ±45°, 2× I²C (0x29/0x10), 4× LCL, S = tan(θ)."),
            ("4) 1× Hamamatsu S5980 — 4-Quadranten-PIN-Fotodiode (FSS):", "Gehäuse 34×34×16.40 mm, Blende 2.50×2.50 mm bei H_ap=2.00 mm. Linear-FOV ±32.0°, Bandpassfilter 500–700 nm."),
            ("5) 1× FD-19KK (Gr. A/B) — Hermetische 4-Quadranten-TO-PIN (FSS):", "Gehäuse 34×34×22.75 mm, 1.0×1.0 mm Quadr. (0.05 Spalt), Blende 1.0×1.0 bei H=2.0 mm. FOV ±13.4°, T≤+60°C."),
            ("6) 1× Toshiba TCD1254GFG — N-Spalt-Linear-CCD (FSS):", "2500 Px (5.25 µm Raster, 13.125 mm), Chrom-N-Spalt bei H_ap=4.50 mm (D0=3.20 mm). FOV ±31.4° (~12″), OPA350 + Heizung."),
            ("7) 4× ams OSRAM AS7331-AQF — Anti-Albedo-UV-Pyramide (MSS):", "45°-Pyramide, KU-1-UV-Quarz (ohne Ce!), UVC 240–280 nm (null Erdalbedo). FOV ±45°, Einzel-I²C 0x74..0x77."),
            ("8) 4× Vishay VEMD5510FX01 — 4-Schlitz-Differenzial-FSS (V(λ) 540 nm) (FSS-4xVEMD5510-3D):", "44 × 44 × 14.80 mm (Flansch 58×44 mm, 4.85 mm Wand), ~45 g (Al 6061-T6); 4 fasenfreie Chromschlitze 2.00×4.80 mm bei H_ap = 1.90 mm (1.80×3.00 mm); FOV ±25.1° × ±25.1° (fasenfreie Linearzone, unvignettierter Kegel ±36°); ≤ 0.03° (~1.49″/LSB bei 16-Bit), ratiometrische Auswertung ohne AM0-Drift."),
            ("9) 1× onsemi NOIP1SN2000A-QTI (PYTHON 2000) — Digitaler 2D-Codemasken-DSS (DSS-NOIP1SN2000A-3D):", "64 × 50 × 19.60 mm (Al 6061-T6 Monolith, 5.8 mm Wand + weiße Blende), ~98 g; 5×5 Golomb-Codemaske (24× Ø80 µm + Ø110 µm Fiducial), H_ap = 4.00 mm; FOV ±36.0° (X) × ±19.7° (Y) voll (25 Spots) | ±42.1° × ±26.3° erweitert (9 Spots); ~2.48″ (0.00069°, 1σ) über 25-Spot-Subpixel-Zentroid (0.05 px / √25)."),
        ],
        "specs_title": "TECHNISCHE DATEN DER SONNENSENSOREN (MODELLE {range})",
        "param_col": "Parameter",
        "m3d_14": "3D-SENSORMODELLE (1–4) & EINFALLENDE SONNENSTRAHLEN",
        "wire_14": "ANSCHLUSS- & KABELBAUMPLÄNE (ARCHITEKTUREN 1–4)",
        "e3_title": "ELEKTRISCHER SCHALTPLAN (E3) — {chip}",
        "bom_hdr": "STÜCKLISTE & SCHNITTSTELLENSPEZIFIKATION (E3)",
        "notes_hdr": "ENTWURFSHINWEISE:",
        "code_title": "QUELLCODE ZUR SONNENWINKELBERECHNUNG (ALLE 9 SENSOREN)",
        "code_cont": "MATHEMATISCHE MODELLE & QUELLCODE SONNENWINKELBERECHNUNG (FORTS.)",
        "m3d_58": "3D-SENSORMODELLE (5–8: FD-19KK, TCD1254GFG, AS7331-AQF, VEMD5510)",
        "m3d_9": "3D-SENSORMODELL (9: DIGITALER 2D DSS NOIP1SN2000A-QTI)",
        "wire_58": "ANSCHLUSS- & KABELBAUMPLÄNE (ARCHITEKTUREN 5–8)",
        "wire_9": "ANSCHLUSS- & KABELBAUMPLAN (ARCHITEKTUR 9: NOIP1SN2000A-QTI)",
    },
    "FR": {
        "sub": "Auteur : {author} ({e1}, {e2}) | Version {ver} | Page {page}",
        "p1_title": "RAPPORT DE SIMULATION CAPTEURS SOLAIRES (LEO <= 800 km, 5 ANS)",
        "sec1": "1. ÉTAT ACTUEL DE LA SIMULATION",
        "lbl_ts": "Horodatage :",
        "lbl_sensor": "Capteur sélectionné :",
        "lbl_true": "Angles solaires vrais :",
        "lbl_calc": "Angles calculés :",
        "lbl_norm": "Réponse normalisée :",
        "sec2": "2. TÉLÉMÉTRIE DES CANAUX DU CAPTEUR",
        "sec3": "3. SYNTHÈSE DES 9 ARCHITECTURES (LEO ≤ 800 km, 5 ANS)",
        "arch_notes": [
            ("1) 4× OPR2101 — 4 fentes différentielles (FSS-4xOPR2101-3D-A) :", "Boîtier 44×44×16.17 mm, cluster 1-2-2-1, fentes 3.20×6.60 mm à H_ap=1.60 mm. FOV ±40.5°, 4 TIA + Pt1000."),
            ("2) 4× OPR2101 — Centroïde 6 pixels redondant (FSS-4xOPR2101-3D-B) :", "Boîtier 44×44×16.17 mm, fentes 1.44×5.60 mm sur 4 rangées (pas 1.00 mm). FOV ±41.2°, redondance 2×, 28 br."),
            ("3) 4× VEML4031X00/40311X00 — Pyramide 4 faces (45°, MSS) :", "Base 66×52×19.70 mm, hublots cérium Ø11×2 mm ND 0.25. FOV ±45°, 2× I²C (0x29/0x10), 4× LCL, S = tan(θ)."),
            ("4) 1× Hamamatsu S5980 — Photodiode PIN 4 quadrants (FSS) :", "Boîtier 34×34×16.40 mm, sténopé 2.50×2.50 mm à H_ap=2.00 mm. FOV linéaire ±32.0°, filtre 500–700 nm."),
            ("5) 1× FD-19KK (gr. A/B) — PIN 4 quadrants TO hermétique (FSS) :", "Boîtier 34×34×22.75 mm, 4 quad. 1.0×1.0 mm (écart 0.05), sténopé 1.0×1.0 à H=2.0 mm. FOV ±13.4°, T≤+60°C."),
            ("6) 1× Toshiba TCD1254GFG — CCD linéaire fente en N (FSS) :", "2500 px (pas 5.25 µm, 13.125 mm), masque N à H_ap=4.50 mm (D0=3.20 mm). FOV ±31.4° (~12″), OPA350 + chauffage."),
            ("7) 4× ams OSRAM AS7331-AQF — Pyramide UV anti-albédo (MSS) :", "Pyramide 45°, silice UV KU-1 (sans Ce !), UVC 240–280 nm (albédo terrestre nul). FOV ±45°, 1× I²C 0x74..0x77."),
            ("8) 4× Vishay VEMD5510FX01 — FSS différentiel 4 fentes (V(λ) 540 nm) (FSS-4xVEMD5510-3D):", "44 × 44 × 14.80 mm (bride 58×44 mm, paroi 4.85 mm), ~45 g (Al 6061-T6); 4 fentes sans chanfrein 2.00×4.80 mm à H_ap = 1.90 mm (zone 1.80×3.00 mm); FOV ±25.1° × ±25.1° (zone linéaire sans chanfrein, cône utile ±36°); ≤ 0.03° (~1.49″/LSB en 16 bits), inversion ratiométrique sans dérive AM0."),
            ("9) 1× onsemi NOIP1SN2000A-QTI (PYTHON 2000) — DSS numérique 2D (Masque 5×5) (DSS-NOIP1SN2000A-3D):", "64 × 50 × 19.60 mm (Al 6061-T6 monobloc, paroi 5.8 mm + baffle blanc), ~98 g; Masque codé Golomb 5×5 (24× Ø80 µm + repère Ø110 µm), H_ap = 4.00 mm; FOV ±36.0° (X) × ±19.7° (Y) complet (25 taches) | ±42.1° × ±26.3° étendu (9 taches); ~2.48″ (0.00069°, 1σ) par centroïde moyenné sur 25 taches (0.05 px / √25)."),
        ],
        "specs_title": "CARACTÉRISTIQUES TECHNIQUES DES CAPTEURS SOLAIRES (MODÈLES {range})",
        "param_col": "Paramètre",
        "m3d_14": "MODÈLES 3D DES CAPTEURS (1–4) ET RAYONS SOLAIRES INCIDENTS",
        "wire_14": "SCHÉMAS DE CÂBLAGE ET FAISCEAUX (ARCHITECTURES 1–4)",
        "e3_title": "SCHÉMA ÉLECTRIQUE DE PRINCIPE (E3) — {chip}",
        "bom_hdr": "NOMENCLATURE ET SPÉCIFICATION D'INTERFACE (E3)",
        "notes_hdr": "NOTES DE CONCEPTION :",
        "code_title": "CODE DE CALCUL D’ANGLE SOLAIRE (TOUS LES 9 CAPTEURS)",
        "code_cont": "MODÈLES MATHÉMATIQUES ET CODE DE CALCUL D'ANGLE SOLAIRE (SUITE)",
        "m3d_58": "MODÈLES 3D DES CAPTEURS (5–8 : FD-19KK, TCD1254GFG, AS7331-AQF, VEMD5510)",
        "m3d_9": "MODÈLE 3D DU CAPTEUR (9 : DSS NUMÉRIQUE 2D NOIP1SN2000A-QTI)",
        "wire_58": "SCHÉMAS DE CÂBLAGE ET FAISCEAUX (ARCHITECTURES 5–8)",
        "wire_9": "SCHÉMA DE CÂBLAGE ET FAISCEAU (ARCHITECTURE 9 : NOIP1SN2000A-QTI)",
    },
    "IT": {
        "sub": "Autore: {author} ({e1}, {e2}) | Versione {ver} | Pag. {page}",
        "p1_title": "REPORT SIMULAZIONE SENSORI SOLARI (LEO <= 800 km, 5 ANNI)",
        "sec1": "1. STATO ATTUALE DELLA SIMULAZIONE",
        "lbl_ts": "Data / Ora:",
        "lbl_sensor": "Sensore selezionato:",
        "lbl_true": "Angoli solari reali:",
        "lbl_calc": "Angoli calcolati:",
        "lbl_norm": "Risposta normalizzata:",
        "sec2": "2. TELEMETRIA CANALI SENSORE",
        "sec3": "3. RIEPILOGO DELLE 9 ARCHITETTURE (LEO ≤ 800 km, 5 ANNI)",
        "arch_notes": [
            ("1) 4× OPR2101 — 4 fenditure differenziali (FSS-4xOPR2101-3D-A):", "Corpo 44×44×16.17 mm, cluster 1-2-2-1, fenditure 3.20×6.60 mm a H_ap=1.60 mm. FOV ±40.5°, 4 TIA + Pt1000."),
            ("2) 4× OPR2101 — Centroide 6 pixel ridondante (FSS-4xOPR2101-3D-B):", "Corpo 44×44×16.17 mm, fenditure 1.44×5.60 mm su 4 file (passo 1.00 mm). FOV ±41.2°, ridondanza 2×, 28 pin."),
            ("3) 4× VEML4031X00/40311X00 — Piramide 4 facce (45°, MSS):", "Base 66×52×19.70 mm, finestre cerio Ø11×2 mm ND 0.25. FOV ±45°, 2× I²C (0x29/0x10), 4× LCL, S = tan(θ)."),
            ("4) 1× Hamamatsu S5980 — Fotodiodo PIN 4 quadranti (FSS):", "Corpo 34×34×16.40 mm, foro 2.50×2.50 mm a H_ap=2.00 mm. FOV lineare ±32.0°, filtro 500–700 nm."),
            ("5) 1× FD-19KK (gr. A/B) — PIN 4 quadranti TO ermetico (FSS):", "Corpo 34×34×22.75 mm, 4 quad. 1.0×1.0 mm (gap 0.05), foro 1.0×1.0 a H=2.0 mm. FOV ±13.4°, T≤+60°C."),
            ("6) 1× Toshiba TCD1254GFG — CCD lineare fenditura a N (FSS):", "2500 px (passo 5.25 µm, 13.125 mm), maschera N a H_ap=4.50 mm (D0=3.20 mm). FOV ±31.4° (~12″), OPA350 + riscaldatore."),
            ("7) 4× ams OSRAM AS7331-AQF — Piramide UV anti-albedo (MSS):", "Piramide 45°, silice UV KU-1 (senza Ce!), UVC 240–280 nm (albedo terrestre zero). FOV ±45°, I²C singolo 0x74..0x77."),
            ("8) 4× Vishay VEMD5510FX01 — FSS differenziale 4 fenditure (V(λ) 540 nm) (FSS-4xVEMD5510-3D):", "44 × 44 × 14.80 mm (flangia 58×44 mm, parete 4.85 mm), ~45 g (Al 6061-T6); 4 fenditure senza smusso 2.00×4.80 mm a H_ap = 1.90 mm (zona 1.80×3.00 mm); FOV ±25.1° × ±25.1° (zona lineare pulita senza smusso, cono ±36°); ≤ 0.03° (~1.49″/LSB a 16 bit), inversione raziometrica senza deriva AM0."),
            ("9) 1× onsemi NOIP1SN2000A-QTI (PYTHON 2000) — DSS digitale 2D (Maschera 5×5) (DSS-NOIP1SN2000A-3D):", "64 × 50 × 19.60 mm (Al 6061-T6 monolitico, pareti 5.8 mm + baffle bianco), ~98 g; Maschera codificata Golomb 5×5 (24× Ø80 µm + Ø110 µm fiduciale), H_ap = 4.00 mm; FOV ±36.0° (X) × ±19.7° (Y) completo (25 spot) | ±42.1° × ±26.3° esteso (9 spot); ~2.48″ (0.00069°, 1σ) via centroide mediato su 25 spot (0.05 px / √25)."),
        ],
        "specs_title": "SPECIFICHE TECNICHE DEI SENSORI SOLARI (MODELLI {range})",
        "param_col": "Parametro",
        "m3d_14": "MODELLI 3D DEI SENSORI (1–4) E RAGGI SOLARI INCIDENTI",
        "wire_14": "SCHEMI DI CABLAGGIO (ARCHITETTURE 1–4)",
        "e3_title": "SCHEMA ELETTRICO DI PRINCIPIO (E3) — {chip}",
        "bom_hdr": "DISTINTA COMPONENTI E SPECIFICA INTERFACCIA (E3)",
        "notes_hdr": "NOTE DI PROGETTO:",
        "code_title": "CODICE CALCOLO ANGOLI SOLARI (TUTTI I 9 SENSORI)",
        "code_cont": "MODELLI MATEMATICI E CODICE CALCOLO ANGOLI SOLARI (CONT.)",
        "m3d_58": "MODELLI 3D DEI SENSORI (5–8: FD-19KK, TCD1254GFG, AS7331-AQF, VEMD5510)",
        "m3d_9": "MODELLO 3D DEL SENSORE (9: DSS DIGITALE 2D NOIP1SN2000A-QTI)",
        "wire_58": "SCHEMI DI CABLAGGIO (ARCHITETTURE 5–8)",
        "wire_9": "SCHEMA DI CABLAGGIO (ARCHITETTURA 9: NOIP1SN2000A-QTI)",
    },
    "ES": {
        "sub": "Autor: {author} ({e1}, {e2}) | Versión {ver} | Pág. {page}",
        "p1_title": "INFORME DE SIMULACIÓN SENSORES SOLARES (LEO <= 800 km, 5 AÑOS)",
        "sec1": "1. ESTADO ACTUAL DE LA SIMULACIÓN",
        "lbl_ts": "Fecha y hora:",
        "lbl_sensor": "Sensor seleccionado:",
        "lbl_true": "Ángulos solares reales:",
        "lbl_calc": "Ángulos calculados:",
        "lbl_norm": "Respuesta normalizada:",
        "sec2": "2. TELEMETRÍA DE CANALES DEL SENSOR",
        "sec3": "3. RESUMEN DE LAS 9 ARQUITECTURAS (LEO ≤ 800 km, 5 AÑOS)",
        "arch_notes": [
            ("1) 4× OPR2101 — 4 rendijas diferenciales (FSS-4xOPR2101-3D-A):", "Cuerpo 44×44×16.17 mm, clúster 1-2-2-1, rendijas 3.20×6.60 mm a H_ap=1.60 mm. FOV ±40.5°, 4 TIA + Pt1000."),
            ("2) 4× OPR2101 — Centroide 6 píxeles redundante (FSS-4xOPR2101-3D-B):", "Cuerpo 44×44×16.17 mm, rendijas 1.44×5.60 mm en 4 filas (paso 1.00 mm). FOV ±41.2°, redundancia 2×, 28 pines."),
            ("3) 4× VEML4031X00/40311X00 — Pirámide 4 caras (45°, MSS):", "Base 66×52×19.70 mm, ventanas cerio Ø11×2 mm ND 0.25. FOV ±45°, 2× I²C (0x29/0x10), 4× LCL, S = tan(θ)."),
            ("4) 1× Hamamatsu S5980 — Fotodiodo PIN 4 cuadrantes (FSS):", "Cuerpo 34×34×16.40 mm, apertura 2.50×2.50 mm a H_ap=2.00 mm. FOV lineal ±32.0°, filtro 500–700 nm."),
            ("5) 1× FD-19KK (gr. A/B) — PIN 4 cuadrantes TO hermético (FSS):", "Cuerpo 34×34×22.75 mm, 4 cuad. 1.0×1.0 mm (brecha 0.05), apertura 1.0×1.0 a H=2.0 mm. FOV ±13.4°, T≤+60°C."),
            ("6) 1× Toshiba TCD1254GFG — CCD lineal rendija en N (FSS):", "2500 px (paso 5.25 µm, 13.125 mm), máscara N a H_ap=4.50 mm (D0=3.20 mm). FOV ±31.4° (~12″), OPA350 + calefactor."),
            ("7) 4× ams OSRAM AS7331-AQF — Pirámide UV antialbedo (MSS):", "Pirámide 45°, sílice UV KU-1 (¡sin Ce!), UVC 240–280 nm (albedo terrestre nulo). FOV ±45°, I²C único 0x74..0x77."),
            ("8) 4× Vishay VEMD5510FX01 — FSS diferencial 4 ranuras (V(λ) 540 nm) (FSS-4xVEMD5510-3D):", "44 × 44 × 14.80 mm (brida 58×44 mm, pared 4.85 mm), ~45 g (Al 6061-T6); 4 ranuras sin chaflán 2.00×4.80 mm a H_ap = 1.90 mm (zona 1.80×3.00 mm); FOV ±25.1° × ±25.1° (zona lineal limpia sin chaflán, cono ±36°); ≤ 0.03° (~1.49″/LSB en 16 bits), inversión ratiométrica sin deriva AM0."),
            ("9) 1× onsemi NOIP1SN2000A-QTI (PYTHON 2000) — DSS digital 2D (Máscara 5×5) (DSS-NOIP1SN2000A-3D):", "64 × 50 × 19.60 mm (Al 6061-T6 monolítico, paredes 5.8 mm + baffle blanco), ~98 g; Máscara codificada Golomb 5×5 (24× Ø80 µm + Ø110 µm fiducial), H_ap = 4.00 mm; FOV ±36.0° (X) × ±19.7° (Y) completo (25 puntos) | ±42.1° × ±26.3° extendido (9 puntos); ~2.48″ (0.00069°, 1σ) por centroide promediado en 25 puntos (0.05 px / √25)."),
        ],
        "specs_title": "ESPECIFICACIONES TÉCNICAS DE SENSORES SOLARES (MODELOS {range})",
        "param_col": "Parámetro",
        "m3d_14": "MODELOS 3D DE SENSORES (1–4) Y RAYOS SOLARES INCIDENTES",
        "wire_14": "ESQUEMAS DE CABLEADO Y ARNESES (ARQUITECTURAS 1–4)",
        "e3_title": "ESQUEMA ELÉCTRICO DE PRINCIPIO (E3) — {chip}",
        "bom_hdr": "LISTA DE COMPONENTES Y ESPECIFICACIÓN DE INTERFAZ (E3)",
        "notes_hdr": "NOTAS DE DISEÑO:",
        "code_title": "CÓDIGO DE CÁLCULO SOLAR (TODOS LOS 9 SENSORES)",
        "code_cont": "MODELOS MATEMÁTICOS Y CÓDIGO DE CÁLCULO SOLAR (CONT.)",
        "m3d_58": "MODELOS 3D DE SENSORES (5–8: FD-19KK, TCD1254GFG, AS7331-AQF, VEMD5510)",
        "m3d_9": "MODELO 3D DEL SENSOR (9: DSS DIGITAL 2D NOIP1SN2000A-QTI)",
        "wire_58": "ESQUEMAS DE CABLEADO Y ARNESES (ARQUITECTURAS 5–8)",
        "wire_9": "ESQUEMA DE CABLEADO Y ARNÉS (ARQUITECTURA 9: NOIP1SN2000A-QTI)",
    },
    "HE": {
        "sub": "מחבר: {author} ({e1}, {e2}) | גרסה {ver} | עמ׳ {page}",
        "p1_title": "דוח סימולציית חיישני שמש ללוויינים (LEO <= 800 ק״מ, 5 שנים)",
        "sec1": "1. מצב הסימולציה הנוכחי",
        "lbl_ts": "תאריך / שעה:",
        "lbl_sensor": "חיישן נבחר:",
        "lbl_true": "זוויות שמש אמיתיות:",
        "lbl_calc": "זוויות מחושבות:",
        "lbl_norm": "תגובה מנורמלת:",
        "sec2": "2. טלמטריית ערוצי החיישן",
        "sec3": "3. סיכום כל 9 הארכיטקטורות (LEO ≤ 800 km, 5 שנים)",
        "arch_notes": [
            ("1) 4× OPR2101 — 4 חריצים דיפרנציאלי (FSS-4xOPR2101-3D-A):", "מארז 44×44×16.17 מ״מ, אשכול 1-2-2-1, חריצים 3.20×6.60 מ״מ ב-H_ap=1.60 מ״מ. FOV ±40.5°, 4× TIA + Pt1000."),
            ("2) 4× OPR2101 — צנטרואיד 6 פיקסלים יתירי (FSS-4xOPR2101-3D-B):", "מארז 44×44×16.17 מ״מ, חריצים 1.44×5.60 מ״מ על 4 שורות (פסיעה 1.00 מ״מ). FOV ±41.2°, יתירות 2×, 28 פינים."),
            ("3) 4× VEML4031X00/40311X00 — פירמידת 4 פאות (45°, MSS):", "בסיס 66×52×19.70 מ״מ, חלונות צריום Ø11×2 מ״מ ND 0.25. FOV ±45°, 2× I²C (0x29/0x10), 4× LCL, S = tan(θ)."),
            ("4) 1× Hamamatsu S5980 — פוטודיודת PIN 4-רביעים (FSS):", "מארז 34×34×16.40 מ״מ, פתח 2.50×2.50 מ״מ ב-H_ap=2.00 מ״מ. FOV ליניארי ±32.0°, מסנן 500–700 נ״מ."),
            ("5) 1× FD-19KK (קב׳ A/B) — 4-רביעים TO הרמטי (FSS):", "מארז 34×34×22.75 מ״מ, 4 רביעים 1.0×1.0 מ״מ (מרווח 0.05), פתח 1.0×1.0 ב-H=2.0 מ״מ. FOV ±13.4°, T≤+60°C."),
            ("6) 1× Toshiba TCD1254GFG — CCD ליניארי חריץ N (FSS):", "2500 px (פסיעה 5.25 µm, 13.125 מ״מ), מסכת N ב-H_ap=4.50 מ״מ (D0=3.20 מ״מ). FOV ±31.4° (~12″), OPA350 + מחמם."),
            ("7) 4× ams OSRAM AS7331-AQF — פירמידת UV נוגדת אלבדו (MSS):", "פירמידה 45°, קוורץ KU-1 (ללא Ce!), תחום UVC 240–280 נ״מ (0% אלבדו כדור הארץ). FOV ±45°, I²C יחיד 0x74..0x77."),
            ("8) 4× Vishay VEMD5510FX01 — FSS דיפרנציאלי 4 חריצים (V(λ) 540 nm) (FSS-4xVEMD5510-3D):", "44 × 44 × 14.80 מ״מ (אוגן 58×44 מ״מ, דופן 4.85 מ״מ), ~45 גרם (Al 6061-T6); 4 חריצים ללא פאזה 2.00×4.80 מ״מ בגובה H_ap = 1.90 מ״מ (אזור 1.80×3.00 מ״מ); FOV ±25.1° × ±25.1° (אזור ליניארי נקי ללא פאזה, קונוס ±36°); ≤ 0.03° (~1.49″/LSB ב-16 ביט), היפוך יחסי ללא סחיפת AM0."),
            ("9) 1× onsemi NOIP1SN2000A-QTI (PYTHON 2000) — DSS דיגיטלי 2D (מסכת 5×5) (DSS-NOIP1SN2000A-3D):", "64 × 50 × 19.60 מ״מ (Al 6061-T6 מונוליטי, דפנות 5.8 מ״מ + מגן לבן), ~98 גרם; מסכה מקודדת Golomb 5×5 (24× Ø80 µm + Ø110 µm מרכזי), H_ap = 4.00 מ״מ; FOV ±36.0° (X) × ±19.7° (Y) מלא (25 כתמים) | ±42.1° × ±26.3° מורחב (9 כתמים); ~2.48″ (0.00069°, 1σ) דרך מרכז מסה ממוצע על 25 כתמים (0.05 px / √25)."),
        ],
        "specs_title": "טבלת מפרט טכני של חיישני שמש (דגמים {range})",
        "param_col": "פרמטר",
        "m3d_14": "מודלי תלת-ממד של חיישנים (1–4) ווקטורי קרני שמש",
        "wire_14": "סכימות חיווט וצמות (ארכיטקטורות 1–4)",
        "e3_title": "סכמה חשמלית עקרונית (E3) — {chip}",
        "bom_hdr": "רשימת רכיבים ומפרט ממשק (E3)",
        "notes_hdr": "הערות תכנון:",
        "code_title": "קוד חישוב זוויות שמש (כל 9 החיישנים)",
        "code_cont": "מודלים מתמטיים וקוד חישוב זוויות שמש (המשך)",
        "m3d_58": "מודלי תלת-ממד של חיישנים (5–8: FD-19KK, TCD1254GFG, AS7331-AQF, VEMD5510)",
        "m3d_9": "מודל תלת-ממד של חיישן (9: DSS דיגיטלי 2D NOIP1SN2000A-QTI)",
        "wire_58": "סכימות חיווט וצמות (ארכיטקטורות 5–8)",
        "wire_9": "סכימת חיווט וצמה (ארכיטקטורה 9: NOIP1SN2000A-QTI)",
    },
    "PL": {
        "sub": "Autor: {author} ({e1}, {e2}) | Wersja {ver} | Str. {page}",
        "p1_title": "RAPORT SYMULACJI CZUJNIKÓW SŁOŃCA (LEO <= 800 km, 5 LAT)",
        "sec1": "1. BIEŻĄCY STAN SYMULACJI",
        "lbl_ts": "Data / godzina:",
        "lbl_sensor": "Wybrany czujnik:",
        "lbl_true": "Zadane kąty Słońca:",
        "lbl_calc": "Obliczone kąty:",
        "lbl_norm": "Odpowiedź znorm.:",
        "sec2": "2. TELEMETRIA KANAŁÓW CZUJNIKA",
        "sec3": "3. PODSUMOWANIE 9 ARCHITEKTUR (LEO ≤ 800 km, 5 LAT)",
        "arch_notes": [
            ("1) 4× OPR2101 — 4-szczelinowy różnicowy (FSS-4xOPR2101-3D-A):", "Obudowa 44×44×16.17 mm, klaster 1-2-2-1, szczeliny 3.20×6.60 mm na H_ap=1.60 mm. FOV ±40.5°, 4× TIA + Pt1000."),
            ("2) 4× OPR2101 — 6-pikselowy centroidalny (FSS-4xOPR2101-3D-B):", "Obudowa 44×44×16.17 mm, szczeliny 1.44×5.60 mm nad 4 rzędami (skok 1.00 mm). FOV ±41.2°, redund. 2×, 28 pin."),
            ("3) 4× VEML4031X00/40311X00 — Piramida 4-ścienna (45°, MSS):", "Podstawa 66×52×19.70 mm, okna cerowe Ø11×2 mm ND 0.25. FOV ±45°, 2× I²C (0x29/0x10), 4× LCL, S = tan(θ)."),
            ("4) 1× Hamamatsu S5980 — Fotodioda PIN 4-kwadrantowa (FSS):", "Obudowa 34×34×16.40 mm, otwór 2.50×2.50 mm na H_ap=2.00 mm. FOV liniowe ±32.0°, filtr 500–700 nm."),
            ("5) 1× FD-19KK (gr. A/B) — 4-kwadr. hermetyczna TO (FSS):", "Obudowa 34×34×22.75 mm, 4 kwadr. 1.0×1.0 mm (szczelina 0.05), otwór 1.0×1.0 na H=2.0 mm. FOV ±13.4°, T≤+60°C."),
            ("6) 1× Toshiba TCD1254GFG — Liniowy CCD ze szczeliną N (FSS):", "2500 px (skok 5.25 µm, 13.125 mm), maska N na H_ap=4.50 mm (D0=3.20 mm). FOV ±31.4° (~12″), OPA350 + grzałka."),
            ("7) 4× ams OSRAM AS7331-AQF — Piramida UV anty-albedo (MSS):", "Piramida 45°, kwarc KU-1 (bez Ce!), pasmo UVC 240–280 nm (zerowe albedo Ziemi). FOV ±45°, 1× I²C 0x74..0x77."),
            ("8) 4× Vishay VEMD5510FX01 — 4-szczelinowy różnicowy FSS (V(λ) 540 nm) (FSS-4xVEMD5510-3D):", "44 × 44 × 14.80 mm (kołnierz 58×44 mm, ścianka 4.85 mm), ~45 g (Al 6061-T6); 4 szczeliny bez fazy 2.00×4.80 mm na H_ap = 1.90 mm (strefa 1.80×3.00 mm); FOV ±25.1° × ±25.1° (czysta strefa liniowa bez fazy, stożek ±36°); ≤ 0.03° (~1.49″/LSB przy 16 bit), inwersja ilorazowa bez dryftu AM0."),
            ("9) 1× onsemi NOIP1SN2000A-QTI (PYTHON 2000) — Cyfrowy 2D DSS (Maska 5×5) (DSS-NOIP1SN2000A-3D):", "64 × 50 × 19.60 mm (Al 6061-T6 monolit, ścianki 5.8 mm + biały baffle), ~98 g; Maska kodowana Golomb 5×5 (24× Ø80 µm + Ø110 µm centralny), H_ap = 4.00 mm; FOV ±36.0° (X) × ±19.7° (Y) pełny (25 plamek) | ±42.1° × ±26.3° rozszerzony (9 plamek); ~2.48″ (0.00069°, 1σ) przez uśredniony centroid z 25 plamek (0.05 px / √25)."),
        ],
        "specs_title": "SPECYFIKACJA TECHNICZNA CZUJNIKÓW SŁOŃCA (MODELE {range})",
        "param_col": "Parametr",
        "m3d_14": "MODELE 3D CZUJNIKÓW (1–4) I WEKTORY PROMIENI SŁONECZNYCH",
        "wire_14": "SCHEMATY POŁĄCZEŃ I WIĄZEK (ARCHITEKTURY 1–4)",
        "e3_title": "SCHEMAT ELEKTRYCZNY IDEOWY (E3) — {chip}",
        "bom_hdr": "WYKAZ KOMPONENTÓW I SPECYFIKACJA INTERFEJSU (E3)",
        "notes_hdr": "UWAGI PROJEKTOWE:",
        "code_title": "KOD OBLICZANIA KĄTÓW SŁOŃCA (WSZYSTKIE 9 CZUJNIKÓW)",
        "code_cont": "MODELE MATEMATYCZNE I KOD OBLICZANIA KĄTÓW (CD.)",
        "m3d_58": "MODELE 3D CZUJNIKÓW (5–8: FD-19KK, TCD1254GFG, AS7331-AQF, VEMD5510)",
        "m3d_9": "MODEL 3D CZUJNIKA (9: CYFROWY 2D DSS NOIP1SN2000A-QTI)",
        "wire_58": "SCHEMATY POŁĄCZEŃ I WIĄZEK (ARCHITEKTURY 5–8)",
        "wire_9": "SCHEMAT POŁĄCZEŃ I WIĄZKI (ARCHITEKTURA 9: NOIP1SN2000A-QTI)",
    },
    "ZH": {
        "sub": "作者: {author} ({e1}, {e2}) | 版本 {ver} | 第 {page} 页",
        "p1_title": "航天器太阳敏感器仿真报告（LEO <= 800 km，5 年寿命）",
        "sec1": "1. 当前仿真状态",
        "lbl_ts": "时间戳:",
        "lbl_sensor": "选定敏感器:",
        "lbl_true": "真实太阳角:",
        "lbl_calc": "解算太阳角:",
        "lbl_norm": "归一化响应:",
        "sec2": "2. 敏感器通道遥测数据",
        "sec3": "3. 全部 9 种架构汇总 (LEO ≤ 800 km, 5年)",
        "arch_notes": [
            ("1) 4× OPR2101 — 四狭缝差分十字 (FSS-4xOPR2101-3D-A):", "壳体 44×44×16.17 mm，1-2-2-1 阵列，狭缝 3.20×6.60 mm @ H_ap=1.60 mm。FOV ±40.5°，4× TIA + Pt1000。"),
            ("2) 4× OPR2101 — 6 像素质心双冗余 (FSS-4xOPR2101-3D-B):", "壳体 44×44×16.17 mm，狭缝 1.44×5.60 mm 覆 4 行（1.00 mm 间距）。FOV ±41.2°，2× 冗余，28 芯。"),
            ("3) 4× VEML4031X00/40311X00 — 四面 45° 金字塔 (MSS):", "底座 66×52×19.70 mm，Ø11×2 mm 掺铈窗 ND 0.25。FOV ±45°，双 I²C (0x29/0x10)，4× LCL，S = tan(θ)。"),
            ("4) 1× Hamamatsu S5980 — 四象限 PIN 光电二极管 (FSS):", "壳体 34×34×16.40 mm，方孔 2.50×2.50 mm @ H_ap=2.00 mm。线性 FOV ±32.0°，500–700 nm 带通滤光。"),
            ("5) 1× FD-19KK (A/B 级) — 气密 TO 封装四象限 (FSS):", "壳体 34×34×22.75 mm，4 象限 1.0×1.0 mm (0.05 隙)，方孔 1.0×1.0 @ H=2.0 mm。FOV ±13.4°，T≤+60°C。"),
            ("6) 1× Toshiba TCD1254GFG — N 狭缝线阵 CCD (FSS):", "2500 px（5.25 µm 间距，13.125 mm），N 掩模 @ H_ap=4.50 mm (D0=3.20 mm)。FOV ±31.4° (~12″)，OPA350 + 加热器。"),
            ("7) 4× ams OSRAM AS7331-AQF — 抗反照紫外金字塔 (MSS):", "45° 金字塔，KU-1 紫外石英（无 Ce!），UVC 240–280 nm（零地球反照）。FOV ±45°，单路 I²C 0x74..0x77。"),
            ("8) 4× Vishay VEMD5510FX01 — 四狭缝差分精太敏 (V(λ) 540 nm) (FSS-4xVEMD5510-3D):", "44 × 44 × 14.80 mm（58×44 mm 法兰，壁厚 4.85 mm），约 45 g (Al 6061-T6); 4 条避倒角狭缝 2.00×4.80 mm，H_ap = 1.90 mm（洁净区 1.80×3.00 mm）; FOV ±25.1° × ±25.1°（无倒角洁净线性区，无渐晕视场锥 ±36°）; ≤ 0.03°（16 位约 1.49″/LSB），比值反演无 AM0 漂移."),
            ("9) 1× onsemi NOIP1SN2000A-QTI (PYTHON 2000) — 数字 2D 精太敏 (5×5 编码掩模) (DSS-NOIP1SN2000A-3D):", "64 × 50 × 19.60 mm（Al 6061-T6 整体壳，壁厚 5.8 mm + 白色遮光罩），约 98 g; 5×5 Golomb 编码掩模（24× Ø80 µm + Ø110 µm 中心基准孔），H_ap = 4.00 mm; FOV ±36.0° (X) × ±19.7° (Y) 完整（25 斑）| ±42.1° × ±26.3° 扩展（9 斑）; ~2.48″（0.00069°，1σ）经 25 斑质心平均解算（0.05 px / √25）."),
        ],
        "specs_title": "太阳敏感器技术规格参数表（型号 {range}）",
        "param_col": "参数",
        "m3d_14": "3D 敏感器几何模型 (1–4) 与入射太阳光线矢量",
        "wire_14": "电气接线与线束示意图 (架构 1–4)",
        "e3_title": "电气原理图 (E3) — {chip}",
        "bom_hdr": "元器件清单与接口规范 (E3)",
        "notes_hdr": "设计要点:",
        "code_title": "太阳角解算源代码 (全部 9 种敏感器)",
        "code_cont": "数学模型与太阳角解算源码（续）",
        "m3d_58": "3D 敏感器几何模型 (5–8: FD-19KK, TCD1254GFG, AS7331-AQF, VEMD5510)",
        "m3d_9": "3D 敏感器几何模型 (9: 数字 2D 精太敏 NOIP1SN2000A-QTI)",
        "wire_58": "电气接线与线束示意图 (架构 5–8)",
        "wire_9": "电气接线与线束示意图 (架构 9: NOIP1SN2000A-QTI)",
    },
    "AR": {
        "sub": "المؤلف: {author} ({e1}, {e2}) | الإصدار {ver} | ص {page}",
        "p1_title": "تقرير محاكاة مستشعرات الشمس للأقمار الصناعية (LEO <= 800 كم، 5 سنوات)",
        "sec1": "1. حالة المحاكاة الحالية",
        "lbl_ts": "التاريخ / الوقت:",
        "lbl_sensor": "المستشعر المحدد:",
        "lbl_true": "زوايا الشمس الحقيقية:",
        "lbl_calc": "الزوايا المحسوبة:",
        "lbl_norm": "الاستجابة المعيارية:",
        "sec2": "2. قياس قنوات المستشعر (التليمترية)",
        "sec3": "3. ملخص المعماريات التسع (LEO ≤ 800 km، 5 سنوات)",
        "arch_notes": [
            ("1) 4× OPR2101 — صليب تفاضلي 4 شقوق (FSS-4xOPR2101-3D-A):", "هيكل 44×44×16.17 مم، مصفوفة 1-2-2-1، شقوق 3.20×6.60 مم عند H_ap=1.60 مم. FOV ±40.5°، 4× TIA + Pt1000."),
            ("2) 4× OPR2101 — مركز ثقل 6 بكسل احتياطي (FSS-4xOPR2101-3D-B):", "هيكل 44×44×16.17 مم، شقوق 1.44×5.60 مم فوق 4 صفوف (خطوة 1.00 مم). FOV ±41.2°، احتياطي 2×، 28 سناً."),
            ("3) 4× VEML4031X00/40311X00 — هرم 4 أوجه (45°, MSS):", "قاعدة 66×52×19.70 مم، نوافذ سيريوم Ø11×2 مم ND 0.25. FOV ±45°، 2× I²C (0x29/0x10)، 4× LCL، S = tan(θ)."),
            ("4) 1× Hamamatsu S5980 — ثنائي PIN رباعي الأرباع (FSS):", "هيكل 34×34×16.40 مم، فتحة 2.50×2.50 مم عند H_ap=2.00 مم. FOV خطي ±32.0°، مرشح 500–700 نانومتر."),
            ("5) 1× FD-19KK (فئة A/B) — رباعي TO محكم (FSS):", "هيكل 34×34×22.75 مم، 4 أرباع 1.0×1.0 مم (فجوة 0.05)، فتحة 1.0×1.0 عند H=2.0 مم. FOV ±13.4°، T≤+60°C."),
            ("6) 1× Toshiba TCD1254GFG — CCD خطي بشق N (FSS):", "2500 px (خطوة 5.25 µm، 13.125 مم)، قناع N عند H_ap=4.50 مم (D0=3.20 مم). FOV ±31.4° (~12″)، OPA350 + سخان."),
            ("7) 4× ams OSRAM AS7331-AQF — هرم UV مضاد للانعكاس (MSS):", "هرم 45°، كوارتز KU-1 (بدون Ce!)، UVC 240–280 نانومتر (0% انعكاس أرضي). FOV ±45°، I²C واحد 0x74..0x77."),
            ("8) 4× Vishay VEMD5510FX01 — مستشعر FSS تفاضلي 4 شقوق (V(λ) 540 nm) (FSS-4xVEMD5510-3D):", "44 × 44 × 14.80 مم (شفة 58×44 مم، جدار 4.85 مم)، ~45 جم (Al 6061-T6); 4 شقوق بلا شطف 2.00×4.80 مم عند H_ap = 1.90 مم (منطقة 1.80×3.00 مم); FOV ±25.1° × ±25.1° (منطقة خطية نظيفة بلا شطف، مخروط ±36°); ≤ 0.03° (~1.49″/LSB عند 16 بت)، استرجاع نسبي بدون انحراف AM0."),
            ("9) 1× onsemi NOIP1SN2000A-QTI (PYTHON 2000) — مستشعر DSS رقمي 2D (قناع 5×5) (DSS-NOIP1SN2000A-3D):", "64 × 50 × 19.60 مم (Al 6061-T6 أحادي، جدران 5.8 مم + حاجب أبيض)، ~98 جم; قناع مشفر Golomb 5×5 (24× Ø80 µm + Ø110 µm مركزي)، H_ap = 4.00 مم; FOV ±36.0° (X) × ±19.7° (Y) كامل (25 بقعة) | ±42.1° × ±26.3° ممتد (9 بقع); ~2.48″ (0.00069°, 1σ) بمتوسط مركز الثقل لـ 25 بقعة (0.05 px / √25)."),
        ],
        "specs_title": "جدول المواصفات الفنية لمستشعرات الشمس (النماذج {range})",
        "param_col": "المعامل",
        "m3d_14": "النماذج ثلاثية الأبعاد للمستشعرات (1–4) وأشعة الشمس",
        "wire_14": "مخططات التوصيل والكابلات (المعماريات 1–4)",
        "e3_title": "المخطط الكهربائي التفصيلي (E3) — {chip}",
        "bom_hdr": "قائمة المكونات ومواصفات الواجهة (E3)",
        "notes_hdr": "ملاحظات التصميم:",
        "code_title": "شيفرة حساب زوايا الشمس (جميع المستشعرات الـ 9)",
        "code_cont": "النماذج الرياضية وشيفرة حساب زوايا الشمس (تابع)",
        "m3d_58": "النماذج ثلاثية الأبعاد للمستشعرات (5–8: FD-19KK, TCD1254GFG, AS7331-AQF, VEMD5510)",
        "m3d_9": "النموذج ثلاثي الأبعاد للمستشعر (9: مستشعر DSS رقمي 2D NOIP1SN2000A-QTI)",
        "wire_58": "مخططات التوصيل والكابلات (المعماريات 5–8)",
        "wire_9": "مخطط التوصيل والكابل (المعمارية 9: NOIP1SN2000A-QTI)",
    },
    "FA": {
        "sub": "نویسنده: {author} ({e1}, {e2}) | نسخه {ver} | صفحه {page}",
        "p1_title": "گزارش شبیه‌سازی حسگرهای خورشیدی ماهواره (LEO <= 800 کیلومتر، ۵ سال)",
        "sec1": "1. وضعیت فعلی شبیه‌سازی",
        "lbl_ts": "تاریخ / زمان:",
        "lbl_sensor": "حسگر انتخاب‌شده:",
        "lbl_true": "زوایای واقعی خورشید:",
        "lbl_calc": "زوایای محاسبه‌شده:",
        "lbl_norm": "پاسخ نرمال‌شده:",
        "sec2": "2. تله‌متری کانال‌های حسگر",
        "sec3": "3. خلاصه هر ۹ معماری (LEO ≤ 800 km، ۵ سال)",
        "arch_notes": [
            ("1) 4× OPR2101 — صلیب تفاضلی ۴ شکافه (FSS-4xOPR2101-3D-A):", "بدنه 44×44×16.17 mm، خوشه 1-2-2-1، شکاف‌ها 3.20×6.60 mm در H_ap=1.60 mm. FOV ±40.5°، 4× TIA + Pt1000."),
            ("2) 4× OPR2101 — مرکز جرم ۶ پیکسلی افزونه (FSS-4xOPR2101-3D-B):", "بدنه 44×44×16.17 mm، شکاف‌ها 1.44×5.60 mm روی ۴ ردیف (گام 1.00 mm). FOV ±41.2°، افزونگی ۲×، ۲۸ پین."),
            ("3) 4× VEML4031X00/40311X00 — هرم ۴ وجهی (45°, MSS):", "پایه 66×52×19.70 mm، پنجره سریم Ø11×2 mm ND 0.25. FOV ±45°، 2× I²C (0x29/0x10)، 4× LCL، S = tan(θ)."),
            ("4) 1× Hamamatsu S5980 — فتودیود PIN چهارربعی (FSS):", "بدنه 34×34×16.40 mm، روزنه 2.50×2.50 mm در H_ap=2.00 mm. FOV خطی ±32.0°، فیلتر 500–700 نانومتر."),
            ("5) 1× FD-19KK (گروه A/B) — چهارربعی TO هرمتیک (FSS):", "بدنه 34×34×22.75 mm، ۴ ربع 1.0×1.0 mm (شکاف 0.05)، روزنه 1.0×1.0 در H=2.0 mm. FOV ±13.4°، T≤+60°C."),
            ("6) 1× Toshiba TCD1254GFG — CCD خطی شکاف N (FSS):", "2500 px (گام 5.25 µm، 13.125 mm)، ماسک N در H_ap=4.50 mm (D0=3.20 mm). FOV ±31.4° (~12″)، OPA350 + هیتر."),
            ("7) 4× ams OSRAM AS7331-AQF — هرم UV ضدآلبدو (MSS):", "هرم 45°، کوارتز KU-1 (بدون Ce!)، UVC 240–280 نانومتر (آلبدوی زمین صفر). FOV ±45°، 1× I²C 0x74..0x77."),
            ("8) 4× Vishay VEMD5510FX01 — حسگر FSS تفاضلی ۴ شکافه (V(λ) 540 nm) (FSS-4xVEMD5510-3D):", "44 × 44 × 14.80 میلی‌متر (فلنج 58×44 میلی‌متر، دیواره 4.85 میلی‌متر)، ~45 گرم; ۴ شکاف بدون پخ 2.00×4.80 میلی‌متر در H_ap = 1.90 میلی‌متر (ناحیه 1.80×3.00 میلی‌متر); FOV ±25.1° × ±25.1° (ناحیه خطی تمیز بدون پخ، مخروط ±36°); ≤ 0.03° (~1.49″/LSB در ۱۶ بیت)، بازیابی نسبتی بدون رانش AM0."),
            ("9) 1× onsemi NOIP1SN2000A-QTI (PYTHON 2000) — حسگر DSS دیجیتال 2D (ماسک 5×5) (DSS-NOIP1SN2000A-3D):", "64 × 50 × 19.60 میلی‌متر (Al 6061-T6 یکپارچه، دیواره 5.8 میلی‌متر + بافل سفید)، ~98 گرم; ماسک کدگذاری‌شده Golomb 5×5 (24× Ø80 µm + Ø110 µm مرکزی)، H_ap = 4.00 میلی‌متر; FOV ±36.0° (X) × ±19.7° (Y) کامل (۲۵ لکه) | ±42.1° × ±26.3° گسترده (۹ لکه); ~2.48″ (0.00069°, 1σ) با میانگین مرکز جرم ۲۵ لکه (0.05 px / √25)."),
        ],
        "specs_title": "جدول مشخصات فنی حسگرهای خورشیدی (مدل‌های {range})",
        "param_col": "پارامتر",
        "m3d_14": "مدل‌های سه‌بعدی حسگرها (۱–۴) و بردار پرتوهای خورشید",
        "wire_14": "نقشه‌های سیم‌کشی و دسته‌سیم (معماری‌های ۱–۴)",
        "e3_title": "شماتیک مدار الکتریکی (E3) — {chip}",
        "bom_hdr": "فهرست قطعات و مشخصات رابط (E3)",
        "notes_hdr": "نکات طراحی:",
        "code_title": "کد محاسبه زوایای خورشید (هر ۹ حسگر)",
        "code_cont": "مدل‌های ریاضی و کد محاسبه زوایای خورشید (ادامه)",
        "m3d_58": "مدل‌های سه‌بعدی حسگرها (۵–۸: FD-19KK, TCD1254GFG, AS7331-AQF, VEMD5510)",
        "m3d_9": "مدل سه‌بعدی حسگر (۹: حسگر DSS دیجیتال 2D NOIP1SN2000A-QTI)",
        "wire_58": "نقشه‌های سیم‌کشی و دسته‌سیم (معماری‌های ۵–۸)",
        "wire_9": "نقشه سیم‌کشی و دسته‌سیم (معماری ۹: NOIP1SN2000A-QTI)",
    },
}


def export_full_pdf_report(pdf_path, active_idx, tx_deg, ty_deg, flux_wm2, temp_c, lang, adc_interface="SPI", theme="dark"):
    ttf = _find_system_ttf(lang)
    if ttf is None:
        raise RuntimeError("No TrueType font (.ttf) found on system for Unicode PDF generation.")

    is_ru = (lang == "RU")
    pi = PDF_I18N.get(lang, PDF_I18N["EN"])
    p = THEMES.get(theme, THEMES["dark"])
    rgb = PdfDrawAdapter._hex_to_rgb
    pdf = VectorUnicodePDF(ttf, page_bg_hex=p["bg_main"])

    def draw_page_header(title_str, page_num):
        pdf.fill_rgb(*rgb(p["bg_panel"]))
        pdf.stroke_rgb(*rgb(p["border_yellow"]))
        pdf.line_w(1.5)
        pdf.rect(24, 18, 547, 46, fill=True, stroke=True)
        pdf.fill_rgb(*rgb(p["fg_yellow"]))
        pdf.text(34, 38, title_str, size=11.5)
        pdf.fill_rgb(*rgb(p["fg_dim"]))
        sub = pi["sub"].format(author=APP_AUTHOR, e1=APP_EMAIL_1, e2=APP_EMAIL_2, ver=APP_VERSION, page=page_num)
        pdf.text(34, 54, sub, size=8.4)

    def draw_3d_quad_page(page_num, title_str, boxes):
        pdf.new_page()
        draw_page_header(title_str, page_num)
        for s_i, bx, by, bw, bh in boxes:
            pdf.fill_rgb(*rgb(p["bg_canvas"]))
            pdf.stroke_rgb(*rgb(p["border_yellow"]))
            pdf.line_w(1.0)
            pdf.rect(bx, by, bw, bh, fill=True, stroke=True)
            pdf.fill_rgb(*rgb(p["fg_yellow"]))
            hdr_lines = pdf.wrap_text(TEXTS[lang]["sensors"][s_i], bw - 14, size=8.0)
            pdf.text(bx + 7, by + 15, hdr_lines[0], size=8.0)
            if len(hdr_lines) > 1:
                pdf.text(bx + 7, by + 25, hdr_lines[1], size=7.6)

            prims = build_3d_scene_primitives(s_i, tx_deg, ty_deg, show_lid=True)
            cx2, cy2 = bx + bw * 0.50, by + bh * 0.67
            sc = 2.5 if s_i in (2, 6, 8) else 2.85
            render_items = prepare_3d_render_list(prims, 35.0, 26.0, sc, cx2, cy2, min_sun_r=4.8)

            # Clip strictly inside the 3D viewport box so long solar rays never bleed out
            pdf.save_state()
            pdf.clip_rect(bx + 2, by + 28, bw - 4, bh - 30)
            for it in render_items:
                if it[1] == "poly":
                    _, _, pts2, fcol, ecol, lw = it
                    has_fill = bool(fcol)
                    if has_fill:
                        pdf.fill_rgb(*rgb(_adapt_theme_fill(fcol, theme)))
                    pdf.stroke_rgb(*rgb(_adapt_theme_stroke(ecol, theme)))
                    pdf.line_w(lw * 0.55)
                    pdf.polygon(pts2, fill=has_fill, stroke=True)
                elif it[1] == "line":
                    _, _, q1, q2, lcol, lw = it
                    pdf.stroke_rgb(*rgb(_adapt_theme_stroke(lcol, theme)))
                    pdf.line_w(lw * 0.72)
                    pdf.line(q1[0], q1[1], q2[0], q2[1])
                elif it[1] == "sun":
                    _, _, qs, r2 = it
                    pdf.fill_rgb(*rgb(p["sun_fill"]))
                    pdf.stroke_rgb(*rgb(p["fg_red"]))
                    pdf.line_w(1.2)
                    pdf.circle(qs[0], qs[1], max(4.8, r2), fill=True, stroke=True)
            pdf.restore_state()

    # -------------------------------------------------------------------------
    # PAGE 1: SIMULATION SUMMARY, TELEMETRY & ALL 7 ARCHITECTURES OVERVIEW
    # -------------------------------------------------------------------------
    pdf.new_page()
    draw_page_header(pi["p1_title"], 1)

    sim = simulate_sensor(active_idx, tx_deg, ty_deg, flux_wm2, temp_c)
    s_name = TEXTS[lang]["sensors"][active_idx]

    pdf.fill_rgb(*rgb(p["bg_panel"]))
    pdf.stroke_rgb(*rgb(p["border_red"]))
    pdf.line_w(1.0)
    pdf.rect(24, 72, 547, 146, fill=True, stroke=True)
    pdf.fill_rgb(*rgb(p["fg_yellow"]))
    pdf.text(34, 88, pi["sec1"], size=10.0)
    pdf.fill_rgb(*rgb(p["fg_primary"]))
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines_p1 = [
        f"{pi['lbl_ts']} {now_str}",
        f"{pi['lbl_sensor']} {s_name}",
        f"{pi['lbl_true']} θX = {tx_deg:+.2f}°,   θY = {ty_deg:+.2f}°   |   E = {flux_wm2:.0f} W/m², T = {temp_c:+.1f} °C",
        f"{pi['lbl_calc']} θX_calc = {sim['tx_calc']:+.3f}°,   θY_calc = {sim['ty_calc']:+.3f}°   |   Δθ = ({sim['tx_calc']-tx_deg:+.3f}°, {sim['ty_calc']-ty_deg:+.3f}°)",
        f"{pi['lbl_norm']} SX = {sim['sx']:+.4f},   SY = {sim['sy']:+.4f}   |   FOV: {sim['status']} (±{sim['fov_limit']:.1f}°)",
    ]
    y_cur = 106
    for ln in lines_p1:
        for wln in pdf.wrap_text(ln, 524, size=8.8):
            pdf.text(36, y_cur, wln, size=8.8)
            y_cur += 16

    pdf.fill_rgb(*rgb(p["bg_panel"]))
    pdf.stroke_rgb(*rgb(p["border_yellow"]))
    pdf.rect(24, 226, 547, 152, fill=True, stroke=True)
    pdf.fill_rgb(*rgb(p["fg_yellow"]))
    pdf.text(34, 242, pi["sec2"], size=10.0)
    y_ch = 260
    ch_step = 16 if len(sim["channels"]) > 5 else 20
    for ch_lbl, val_str, adc_cnt, _ in sim["channels"]:
        pdf.fill_rgb(*rgb(p["fg_primary"]))
        pdf.text(36, y_ch, f"• {ch_lbl:<22} :  {val_str:<24}  |  ADC 16-bit = {adc_cnt:5d}", size=8.5)
        y_ch += ch_step

    pdf.fill_rgb(*rgb(p["bg_panel"]))
    pdf.stroke_rgb(*rgb(p["border_white"]))
    pdf.rect(24, 386, 547, 438, fill=True, stroke=True)
    pdf.fill_rgb(*rgb(p["fg_yellow"]))
    pdf.text(34, 403, pi["sec3"], size=10.0)

    arch_notes = pi["arch_notes"]
    y_a = 418
    for t1, t2 in arch_notes:
        pdf.fill_rgb(*rgb(p["fg_yellow"]))
        pdf.text(34, y_a, t1, size=7.8)
        pdf.fill_rgb(*rgb(p["tbl_cell_fg"]))
        y_line = y_a + 11
        for wln in pdf.wrap_text(t2, 518, size=7.2)[:2]:
            pdf.text(42, y_line, wln, size=7.2)
            y_line += 9.5
        y_a += 44

    # -------------------------------------------------------------------------
    # PAGE 2 & PAGE 3: TECHNICAL SPECIFICATIONS TABLE FOR ALL 7 SUN SENSORS
    # -------------------------------------------------------------------------
    def draw_specs_table_page(page_num, sensor_indices):
        pdf.new_page()
        row_keys, all_specs = get_sensor_tech_specs(lang)
        subset = [all_specs[i] for i in sensor_indices]
        range_tag = f"{sensor_indices[0] + 1}–{sensor_indices[-1] + 1}"
        draw_page_header(pi["specs_title"].format(range=range_tag), page_num)
        tx0, ty0, tw = 24.0, 74.0, 547.0
        param_w = 104.0
        val_w = (tw - param_w) / len(subset)
        hdr_h = 34.0
        row_h = 59.0

        # Header row
        pdf.fill_rgb(*rgb(p["tbl_hdr"]))
        pdf.stroke_rgb(*rgb(p["border_yellow"]))
        pdf.line_w(1.0)
        pdf.rect(tx0, ty0, tw, hdr_h, fill=True, stroke=True)
        pdf.fill_rgb(*rgb(p["fg_yellow"]))
        pdf.text(tx0 + 6, ty0 + 20, pi["param_col"], size=7.8)

        for ci, sp in enumerate(subset):
            cx = tx0 + param_w + ci * val_w
            if sp["idx"] == active_idx:
                pdf.fill_rgb(*rgb(p["tbl_cur_hdr"]))
                pdf.rect(cx + 0.5, ty0 + 0.5, val_w - 1.0, hdr_h - 1.0, fill=True, stroke=False)
            pdf.stroke_rgb(*rgb(p["border_white"]))
            pdf.line_w(0.6)
            pdf.line(cx, ty0, cx, ty0 + hdr_h)
            pdf.fill_rgb(*rgb(p["fg_yellow"])) if sp["idx"] == active_idx else pdf.fill_rgb(*rgb(p["fg_primary"]))
            s_lines = pdf.wrap_text(sp["short_name"], val_w - 10, size=7.2)
            pdf.text(cx + 5, ty0 + 14, s_lines[0], size=7.2)
            pdf.fill_rgb(*rgb(p["fg_dim"]))
            pdf.text(cx + 5, ty0 + 26, sp["model_code"][:22], size=6.2)

        # Data rows
        for ri, (rk_id, rk_lbl) in enumerate(row_keys):
            ry = ty0 + hdr_h + ri * row_h
            pdf.fill_rgb(*rgb(p["tbl_row0"] if ri % 2 == 0 else p["tbl_row1"]))
            pdf.rect(tx0, ry, tw, row_h, fill=True, stroke=False)

            pdf.fill_rgb(*rgb(p["fg_yellow"]))
            for li, ln in enumerate(pdf.wrap_text(rk_lbl, param_w - 10, size=6.9)[:3]):
                pdf.text(tx0 + 5, ry + 13 + li * 10.5, ln, size=6.9)

            for ci, sp in enumerate(subset):
                cx = tx0 + param_w + ci * val_w
                if sp["idx"] == active_idx:
                    pdf.fill_rgb(*rgb(p["tbl_cur_row0"] if ri % 2 == 0 else p["tbl_cur_row1"]))
                    pdf.rect(cx, ry, val_w, row_h, fill=True, stroke=False)
                pdf.stroke_rgb(*rgb(p["telem_border"]))
                pdf.line_w(0.5)
                pdf.line(cx, ry, cx, ry + row_h)

                pdf.fill_rgb(*rgb(p["fg_primary"])) if sp["idx"] == active_idx else pdf.fill_rgb(*rgb(p["tbl_cell_fg"]))
                val_lines = pdf.wrap_text(sp["values"][rk_id], val_w - 10, size=6.5)
                for vi, vln in enumerate(val_lines[:5]):
                    pdf.text(cx + 5, ry + 12 + vi * 9.5, vln, size=6.5)

            pdf.stroke_rgb(*rgb(p["telem_border"]))
            pdf.line_w(0.5)
            pdf.line(tx0, ry + row_h, tx0 + tw, ry + row_h)

        # Outer accent frame
        pdf.stroke_rgb(*rgb(p["border_yellow"]))
        pdf.line_w(1.0)
        pdf.rect(tx0, ty0, tw, hdr_h + len(row_keys) * row_h, fill=False, stroke=True)

    draw_specs_table_page(2, (0, 1, 2))
    draw_specs_table_page(3, (3, 4, 5))
    draw_specs_table_page(4, (6, 7, 8))

    # -------------------------------------------------------------------------
    # PAGES 5, 6 & 7: VECTOR 3D MODELS OF ALL 9 SUN SENSORS (CLIPPED CLEANLY)
    # -------------------------------------------------------------------------
    draw_3d_quad_page(
        5,
        pi["m3d_14"],
        [
            (0, 24,  76,  266, 358),
            (1, 305, 76,  266, 358),
            (2, 24,  450, 266, 358),
            (3, 305, 450, 266, 358),
        ],
    )
    draw_3d_quad_page(
        6,
        pi["m3d_58"],
        [
            (4, 24,  76,  266, 358),
            (5, 305, 76,  266, 358),
            (6, 24,  450, 266, 358),
            (7, 305, 450, 266, 358),
        ],
    )
    draw_3d_quad_page(
        7,
        pi["m3d_9"],
        [
            (8, 24,  76,  547, 520),
        ],
    )

    # -------------------------------------------------------------------------
    # PAGES 8, 9 & 10: ELECTRICAL WIRING SCHEMATICS FOR ALL 9 SENSORS
    # -------------------------------------------------------------------------
    pdf.new_page()
    draw_page_header(pi["wire_14"], 8)
    for k, s_i in enumerate((0, 1, 2, 3)):
        adapter = PdfDrawAdapter(pdf, 24, 74 + k * 186, theme=theme, remap_theme=False)
        draw_wiring_schematic(adapter, s_i, lang, 547, 180, theme=theme)

    pdf.new_page()
    draw_page_header(pi["wire_58"], 9)
    for k, s_i in enumerate((4, 5, 6, 7)):
        adapter = PdfDrawAdapter(pdf, 24, 74 + k * 186, theme=theme, remap_theme=False)
        draw_wiring_schematic(adapter, s_i, lang, 547, 180, theme=theme)

    pdf.new_page()
    draw_page_header(pi["wire_9"], 10)
    adapter = PdfDrawAdapter(pdf, 24, 78, theme=theme, remap_theme=False)
    draw_wiring_schematic(adapter, 8, lang, 547, 320, theme=theme)

    # -------------------------------------------------------------------------
    # PAGE 11: FULL ELECTRICAL CIRCUIT SCHEMATIC (E3) FOR ACTIVE SENSOR & ADC
    # -------------------------------------------------------------------------
    pdf.new_page()
    sch_spec = get_circuit_schematic_spec(active_idx, adc_interface, lang)
    draw_page_header(pi["e3_title"].format(chip=sch_spec["adc_chip"]), 11)
    e3_adapter = PdfDrawAdapter(pdf, 24, 74, theme=theme, remap_theme=True)
    draw_circuit_schematic(e3_adapter, active_idx, adc_interface, lang, 547, 348)

    pdf.fill_rgb(*rgb(p["bg_panel"]))
    pdf.stroke_rgb(*rgb(p["border_yellow"]))
    pdf.line_w(1.0)
    pdf.rect(24, 434, 547, 388, fill=True, stroke=True)
    pdf.fill_rgb(*rgb(p["fg_yellow"]))
    pdf.text(34, 452, pi["bom_hdr"], size=10.0)
    if active_idx == 8:
        bom_lines = (
            [
                "• Датчик: 1× onsemi NOIP1SN2000A-QTI (PYTHON 2000, 1920×1200, 4.8 мкм, LCC-84) + Pt1000 (0805)",
                "• Оптика: 3-стекольная сборка Ø30 мм (3.0 мм цериевое + ИК-рез 500–700 нм + маска 5×5 ND 3.0)",
                "• Интерфейс: 8/4/2/1× LVDS @ 720 Мбит/с (100 Ом) + 4-пров. SPI ≤10 МГц + 72 МГц осциллятор + R_IBIAS 47 кОм",
                "• Питание (LCL): Строгий порядок vdd_18 (1.8В) -> >10 мкс -> vdd_33 (3.3В) -> >10 мкс -> vdd_pix (3.3В)",
                "• Термоконтроль: встроенный Tsensor (0.75 °C/LSB, T_J ≤ +85°C) + Pt1000 через TI ADS122C04 (I²C 0x40)",
            ]
            if is_ru
            else [
                "• Sensor: 1× onsemi NOIP1SN2000A-QTI (PYTHON 2000, 1920×1200, 4.8 µm, LCC-84) + Pt1000 (0805)",
                "• Optics: 3-glass Ø30 mm stack (3.0 mm Cerium + 500–700 nm IR-cut + 5×5 Golomb ND 3.0 mask)",
                "• Interface: 8/4/2/1× LVDS @ 720 Mbps (100 Ω) + 4-wire SPI ≤10 MHz + 72 MHz osc + R_IBIAS 47 kΩ",
                "• Sequenced Power (LCL): vdd_18 (1.8V) -> >10 µs -> vdd_33 (3.3V) -> >10 µs -> vdd_pix (3.3V)",
                "• Thermal Guard: On-chip Tsensor (0.75 °C/LSB, T_J ≤ +85°C) + Pt1000 via TI ADS122C04 (I²C 0x40)",
            ]
        )
    elif active_idx == 6:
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
        rf_bom = "3.30" if active_idx == 7 else "1.00"
        bom_lines = (
            [
                f"• Датчик: {TEXTS[lang]['sensors'][active_idx]} + Pt1000 (0805)",
                f"• ТИУ и ФНЧ: TI OPA388 / OPA4388 (Zero-Drift): Rf={rf_bom} кОм 0.1%, Cf=10 нФ; ФНЧ 1.0 кОм/47 нФ",
                "• Опора VMID: TI OPA388 (U2, SOT-23-5) + R9/R10 10.0 кОм 0.1% -> VMID = +1.650 В (VR=0 В)",
                f"• АЦП: {sch_spec['adc_chip']} | {sch_spec['pga_hint']}",
                "• Канал Pt1000: IDAC1 (250 мкА) -> R13 2.49 кОм (0.05%, 5 ppm) -> Pt1000 -> VMID",
                "• Защита / Питание: 5× BAV199 ESD, LCL (30 мА/200 мс), FB1 BLM18PG601SN1D, +3.3 В",
            ]
            if is_ru
            else [
                f"• Sensor: {TEXTS[lang]['sensors'][active_idx]} + Pt1000 (0805)",
                f"• TIA & Active LPF: TI OPA388 / OPA4388 (Zero-Drift): Rf={rf_bom} kΩ 0.1%, Cf=10 nF; LPF 1.0 kΩ/47 nF",
                "• VMID Reference: TI OPA388 (U2, SOT-23-5) + R9/R10 10.0 kΩ 0.1% -> VMID = +1.650 V (VR=0 V)",
                f"• ADC: {sch_spec['adc_chip']} | {sch_spec['pga_hint']}",
                "• Pt1000 Channel: IDAC1 (250 µA) -> R13 2.49 kΩ (0.05%, 5 ppm) -> Pt1000 -> VMID",
                "• Protection / Power: 5× BAV199 ESD, LCL (30 mA/200 ms), FB1 BLM18PG601SN1D, +3.3 V",
            ]
        )

    yb = 472
    for ln_b in bom_lines:
        pdf.fill_rgb(*rgb(p["fg_primary"]))
        for wln in pdf.wrap_text(ln_b, 520, size=8.2):
            pdf.text(36, yb, wln, size=8.2)
            yb += 13
        yb += 4

    pdf.fill_rgb(*rgb(p["fg_yellow"]))
    pdf.text(34, yb + 8, pi["notes_hdr"], size=9.0)
    yn = yb + 24
    for n_ln in sch_spec["notes"]:
        pdf.fill_rgb(*rgb(p["fg_dim"]))
        for wln in pdf.wrap_text(n_ln, 520, size=7.8):
            if yn <= 812:
                pdf.text(36, yn, wln, size=7.8)
            yn += 11.5
        yn += 3.5

    # -------------------------------------------------------------------------
    # PAGE 12+: COMPLETE SOURCE CODE LISTINGS FOR ALL 9 SENSORS (NO TRUNCATION)
    # -------------------------------------------------------------------------
    def start_code_page(pnum, cont=False):
        pdf.new_page()
        draw_page_header(pi["code_cont"] if cont else pi["code_title"], pnum)
        return 76.0

    code_page = 12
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

    for s_i in range(9):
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
            pdf.fill_rgb(*rgb(p["bg_panel"]))
            pdf.stroke_rgb(*rgb(p["border_red"]))
            pdf.line_w(0.8)
            pdf.rect(24, y_code, 547, box_h, fill=True, stroke=True)

            yy = y_code + 10.0
            for txt_ln, is_comment in chunk:
                if txt_ln:
                    if is_comment:
                        pdf.fill_rgb(*rgb(p["fg_yellow"]))
                    else:
                        pdf.fill_rgb(*rgb(p["fg_primary"]))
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
        style.configure(
            "Theme.TCombobox",
            fieldbackground=p["bg_card"],
            background=p["bg_card"],
            foreground=p["fg_yellow"],
            arrowcolor=p["fg_yellow"],
            bordercolor=p["border_white"],
            lightcolor=p["border_white"],
            darkcolor=p["border_white"],
            selectbackground=p["bg_card"],
            selectforeground=p["fg_yellow"],
        )
        style.map(
            "Theme.TCombobox",
            fieldbackground=[("readonly", p["bg_card"])],
            foreground=[("readonly", p["fg_yellow"]), ("active", p["fg_yellow"]), ("focus", p["fg_yellow"])],
            selectbackground=[("readonly", p["bg_card"])],
            selectforeground=[("readonly", p["fg_yellow"])],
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

        self.cmb_theme = ttk.Combobox(
            self._btn_box,
            state="readonly",
            width=21,
            style="Theme.TCombobox",
            foreground=p["fg_yellow"],
            font=("Segoe UI", 9, "bold"),
        )
        self.cmb_theme.pack(side=tk.RIGHT, padx=(2, 4))
        self.cmb_theme.bind("<<ComboboxSelected>>", self._on_theme_selected)

        self.lbl_theme = tk.Label(self._btn_box, text="", bg=p["bg_panel"], fg=p["fg_dim"], font=("Segoe UI", 9, "bold"))
        self.lbl_theme.pack(side=tk.RIGHT, padx=(4, 2))

        self.cmb_lang = ttk.Combobox(
            self._btn_box,
            state="readonly",
            width=13,
            style="Theme.TCombobox",
            foreground=p["fg_primary"],
            font=("Segoe UI", 9, "bold"),
        )
        self.cmb_lang.pack(side=tk.RIGHT, padx=(2, 4))
        self.cmb_lang.bind("<<ComboboxSelected>>", self._on_lang_selected)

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
        self.cmb_lang["values"] = [LANG_NATIVE_LABELS[k] for k in LANG_ORDER]
        self.cmb_lang.current(LANG_ORDER.index(self.lang))
        self.lbl_theme.configure(text=t["theme_lbl"])
        self.cmb_theme["values"] = [t["themes"][k] for k in THEME_ORDER]
        self.cmb_theme.current(THEME_ORDER.index(self.theme))
        self.btn_pdf.configure(text=t["btn_pdf"])
        self.btn_exit.configure(text=t["btn_exit"])
        self.lbl_adc.configure(text=t["adc_lbl"])
        self.btn_adc_spi.configure(text=t["adc_spi"])
        self.btn_adc_i2c.configure(text=t["adc_i2c"])
        self.lbl_adc_digital.configure(text=self._digital_adc_text(t))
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
        self.lbl_theme.configure(bg=p["bg_panel"], fg=p["fg_dim"], text=t["theme_lbl"])
        self.cmb_theme.configure(foreground=p["fg_yellow"])
        self.cmb_theme["values"] = [t["themes"][k] for k in THEME_ORDER]
        self.cmb_theme.current(THEME_ORDER.index(self.theme))
        self.cmb_lang.configure(foreground=p["fg_primary"])
        self.cmb_lang["values"] = [LANG_NATIVE_LABELS[k] for k in LANG_ORDER]
        self.cmb_lang.current(LANG_ORDER.index(self.lang))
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
                eff_fcol = _adapt_theme_fill(fcol, self.theme)
                eff_ecol = _adapt_theme_stroke(ecol, self.theme)
                cv.create_polygon(*flat, fill=eff_fcol, outline=eff_ecol, width=lw)
            elif it[1] == "line":
                _, _, q1, q2, lcol, lw = it
                eff_lcol = _adapt_theme_stroke(lcol, self.theme)
                cv.create_line(q1[0], q1[1], q2[0], q2[1], fill=eff_lcol, width=lw)
            elif it[1] == "sun":
                _, _, qs, r2 = it
                cv.create_oval(qs[0] - r2 * 1.45, qs[1] - r2 * 1.45, qs[0] + r2 * 1.45, qs[1] + r2 * 1.45, outline=p["fg_red"], width=1.5, dash=(3, 2))
                cv.create_oval(qs[0] - r2, qs[1] - r2, qs[0] + r2, qs[1] + r2, fill=p["sun_fill"], outline=p["sun_outline"], width=1.5)
                cv.create_text(qs[0], qs[1] - r2 - 11, text="SUN (AM0)", fill=p["fg_yellow"], font=("Consolas", 8, "bold"))

        t = TEXTS[self.lang]
        axis_legend = p.get("axes_legend", "X:RED  Y:YEL  Z:WHT")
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

    def _digital_adc_text(self, t):
        if self.sensor_idx == 8:
            return t["adc_digital_noip"]
        if self.sensor_idx == 6:
            return t["adc_digital_as7331"]
        return t["adc_digital"]

    def _refresh_adc_controls(self):
        t = TEXTS[self.lang]
        p = self._p()
        is_dig = (self.sensor_idx in (2, 6, 8))
        dig_txt = self._digital_adc_text(t)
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
        self._sch_lbl_dig = tk.Label(bar, text=self._digital_adc_text(t), bg=p["adc_dig_bg"], fg=p["adc_dig_fg"], font=("Consolas", 9, "bold"), padx=6, pady=3)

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

    def _on_lang_selected(self, _event=None):
        idx = self.cmb_lang.current()
        if 0 <= idx < len(LANG_ORDER):
            self.lang = LANG_ORDER[idx]
            self.cmb_lang.selection_clear()
            self._apply_language()

    def _on_toggle_lang(self):
        idx = (LANG_ORDER.index(self.lang) + 1) % len(LANG_ORDER)
        self.lang = LANG_ORDER[idx]
        self._apply_language()

    def _on_theme_selected(self, _event=None):
        idx = self.cmb_theme.current()
        if 0 <= idx < len(THEME_ORDER):
            self.theme = THEME_ORDER[idx]
            self.cmb_theme.selection_clear()
            self._apply_theme()

    def _on_toggle_theme(self):
        idx = (THEME_ORDER.index(self.theme) + 1) % len(THEME_ORDER)
        self.theme = THEME_ORDER[idx]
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
                self.theme,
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
