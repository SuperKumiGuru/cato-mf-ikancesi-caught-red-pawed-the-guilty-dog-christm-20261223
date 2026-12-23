#!/usr/bin/env python3
"""Generate a funny picture of a guilty dog beside a ruined Christmas dinner."""

import math
import os
import struct
import zlib


def circle_filled(px, cx, cy, r, rgb):
    for dy in range(-r, r + 1):
        ny = int(cy) + dy
        if ny < 0 or ny >= len(px):
            continue
        rem = r * r - dy * dy
        if rem <= 0:
            continue
        hw = int(math.sqrt(rem))
        for dx in range(-hw, hw + 1):
            nx = int(cx) + dx
            if 0 <= nx < len(px[0]):
                px[ny][nx] = list(rgb)


def rectangle_filled(px, x0, y0, w, h, rgb):
    y_start = max(0, int(y0))
    y_end = min(len(px), int(y0 + h))
    x_start = max(0, int(x0))
    x_end = min(len(px[0]), int(x0 + w))
    for y in range(y_start, y_end):
        for x in range(x_start, x_end):
            px[y][x] = list(rgb)


def ellipse_filled(px, cx, cy, rx, ry, rgb):
    ax_sq = max(1, rx * rx)
    ay_sq = max(1, ry * ry)
    for dy in range(-ry - 1, ry + 2):
        ny = int(cy) + dy
        if ny < 0 or ny >= len(px):
            continue
        frac = dy * dy / ay_sq
        rem_val = ax_sq * (1.0 - frac)
        if rem_val <= 0:
            continue
        hw_v = int(math.sqrt(rem_val)) + 1
        for dx in range(-hw_v, hw_v + 1):
            nx = int(cx) + dx
            if 0 <= nx < len(px[0]):
                px[ny][nx] = list(rgb)


def save_png(px, size, filepath):
    raw_rows = bytearray()
    for y_i in range(size):
        raw_rows.append(0)
        for x_j in range(size):
            p = px[y_i][x_j]
            raw_rows.extend(p[:4])
    compressed = zlib.compress(bytes(raw_rows), wbits=-15, level=9)

    def make_chunk(ctype_bytes, data_bytes):
        length_p = struct.pack(">I", len(data_bytes))
        crc_val = zlib.crc32(ctype_bytes + data_bytes) & 0xFFFFFFFF
        return length_p + ctype_bytes + data_bytes + struct.pack(">I", crc_val)

    png_sig = b'\x89PNG\r\n\x1a\n'
    ihdr_d = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    ihdr_ch = make_chunk(b"IHDR", ihdr_d)
    idat_ch = make_chunk(b"IDAT", compressed)
    iend_ch = make_chunk(b"IEND", b"")

    with open(filepath, "wb") as fout:
        fout.write(png_sig + ihdr_ch + idat_ch + iend_ch)


FONT = {  # grid per letter; (col_offset, row_offset) top-to-bottom left-to-right
    "N": [(0,nr) for nr in range(6)] +
          [(1,2),(1,3),(1,4),(1,5),
          (2,2),(2,3),(2,4),(2,5),
          (3,2),(3,3),(3,4),(3,5),
          (4,2),(4,3),(4,4),(4,5),
          (5,0),(5,1),(5,5),
          (6,0),(6,5),
         (7,0)],
    "T": [(c,0) for c in range(9)] +
        [(4,r) for r in range(1,6)],
    "O": [(c,0) for c in range(9)] +
          [(0,r) for r in range(1,5)] +
          [(8,r) for r in range(1,5)] +
          [(1,4),(2,4),(3,4),(4,4),(5,4),
            (6,4),(7,4)],
    "E": [(c,0) for c in range(9)] +
         [(c,4) for c in range(9)] +
         [(1,1),(2,1),(3,1),(6,1),(7,1),  # mid-upper row
          (2,2),(3,2),(5,2),(6,2),         # center row
          (1,3),(2,3),(3,3),(6,3),(7,3)],
    "M": [(0,r) for r in range(6)] +
          [(1,2),(1,3),(1,4),(1,5),
          (2,1),(2,2),(2,3),(2,4),(2,5),
          (3,0),(3,1),(3,2),(3,3),(3,4),(3,5),
         (4,2),(4,3),(4,4),(4,5),
          (5,2),(5,3),(5,4),(5,5),
          (7,0)] +
          [(8,r) for r in range(1,6)],
    " ": [],
    "!": [(4,0),(5,0),(6,0),(7,0),
          (5,1),(5,2),(5,3)],
}

def draw_text_letter(px, char_str, start_x, base_y, scale):
    grid = FONT.get(char_str[0], [(4, 2)])
    max_col_val = max((pt[1] for pt in grid) if grid else [4])
    for row_off, col_off in grid:
        ox_base = start_x + col_off * scale
        oy_base = base_y + row_off * scale
        half_s = max(1, scale // 3)
        # Red outline (outer ring of scaled pixels)
        for sy_o in range(scale):
            for sx_o in range(scale):
                fx_out = ox_base + sx_o
                fy_out = oy_base + sy_o
                if half_s <= 0:
                    continue
                is_outer_x = (sx_o == 0 or sx_o >= scale - half_s)
                is_outer_y = (sy_o == 0 or sy_o >= scale - half_s)
                if is_outer_x or is_outer_y:
                    if 0 <= fy_out < len(px) and 0 <= fx_out < len(px[0]):
                        px[fy_out][fx_out] = [165, 28, 28, 255]
        # White fill (center)
        for sy_i in range(scale):
            for sx_i in range(scale):
                fx_in = ox_base + sx_i
                fy_in = oy_base + sy_i
                if half_s > 0 and not ((sx_i == 0 or sx_i >= scale - half_s) or
                                        (sy_i == 0 or sy_i >= scale - half_s)):
                    if 0 <= fy_in < len(px) and 0 <= fx_in < len(px[0]):
                        px[fy_in][fx_in] = [255, 255, 255, 255]

    return start_x + (max_col_val + 1) * scale


def main():
    SIZE = 512

    # Initialize pixel grid
    px = []
    for i_y in range(SIZE):
        row_r = [[0, 0, 0, 255] for _x in range(SIZE)]
        px.append(row_r)

    # ======== BACKGROUND: warm dark room with spotlight ========
    s_cx_v = 380.0
    s_cy_v = 260.0
    s_rad = 310.0
    for y_bg in range(SIZE):
        for x_bg in range(SIZE):
            dx_sq_bg = ((x_bg - s_cx_v) ** 2) / (s_rad * s_rad)
            dy_sq_bg = ((y_bg - s_cy_v) ** 2) / (s_rad * s_rad)
            d_total = dx_sq_bg + dy_sq_bg
            bright = max(0.3, min(1.0, 0.55 + 0.45 * (1.0 - d_total)))
            px[y_bg][x_bg] = [int(60 * bright), int(50 * bright), int(75 * bright), 255]

    # ======== FLOOR area ========
    floor_start = 440
    for y_fl in range(floor_start, SIZE):
        t_fg = (y_fl - floor_start) / (SIZE - floor_start) if SIZE > floor_start else 1.0
        for x_fl in range(SIZE):
            px[y_fl][x_fl] = [int(30 + 12 * t_fg), int(24 + 8 * t_fg), int(48 + 16 * t_fg), 255]

    # ======== TABLE: green tablecloth, sloped perspective ========
    for y_tab in range(205, floor_start):
        t_yt = (y_tab - 205) / max(1, floor_start - 205)
        w_at_y_tab = int((SIZE - 160) * (0.3 + 0.7 * t_yt))
        left_m = (SIZE - w_at_y_tab) // 2
        right_m = SIZE - left_m
        gc_r = int(42 + t_yt * 30)
        gc_g = int(95 - t_yt * 10)
        gc_b = int(30 + t_yt * 18)
        for x_tab in range(left_m, min(right_m, SIZE)):
            px[y_tab][x_tab] = [gc_r, gc_g, gc_b, 255]

    # ======== CHRISTMAS TREE ========
    tree_cx_v = 46
    tree_bot_yv = 230
    rectangle_filled(px, tree_cx_v - 7, tree_bot_yv + 1, 14, 35, [95, 68, 33])

    for y_tv in range(55, tree_bot_yv):
        row_h = tree_bot_yv - y_tv
        rad_tv = max(5, int(row_h * 0.5))
        half_wt = rad_tv
        g_lvl = max(50, min(95, int(60 + row_h * 0.3)))
        r_lvl = max(8, int(12 + row_h * 0.18))
        b_lvl = max(5, int(8 + row_h * 0.14))
        tree_col = [r_lvl, g_lvl, b_lvl]
        for x_tv in range(tree_cx_v - half_wt, tree_cx_v + half_wt):
            if x_tv < 0 or x_tv >= SIZE:
                continue
            d_sq_t = ((x_tv - tree_cx_v) ** 2) / ((half_wt * half_wt) + 0.01)
            if d_sq_t <= 1.0:
                px[y_tv][x_tv] = list(tree_col) + [255]

    circle_filled(px, tree_cx_v, 52, 7, [255, 230, 48])

    # Tree ornaments
    orn_list = [(36, 188, 15, [195, 25, 22]), (66, 175, 13, [22, 22, 185]),
                (34, 158, 11, [210, 200, 30]), (60, 138, 12, [185, 75, 35]),
                (55, 200, 10, [22, 165, 55])]
    for o_cx_o, o_cy_o, o_r_o, o_col in orn_list:
        circle_filled(px, o_cx_o, o_cy_o, o_r_o, o_col)

    # ======== GARLAND across table top (zigzag green wire + gold beads) ========
    garland_base_y = 203
    for x_ga in range(SIZE):
        phase_gap = ((x_ga >> 4) & 1) * 8
        g_yi_gap = int(garland_base_y) - phase_gap
        for dy_ga in range(-3, 4):
            ny_ga_v = g_yi_gap + dy_ga
            if 0 <= ny_ga_v < SIZE:
                px[ny_ga_v][x_ga] = [12, 78 - abs(dy_ga) * 8, 12, 255]
        if ((x_ga >> 5) & 1):
            ny_gb_gap = g_yi_gap + 8
            if 0 <= ny_gb_gap < SIZE:
                px[ny_gb_gap][x_ga] = [200, 180, 30, 255]

    # ======== CHRISTMAS LIGHTS (colored bulbs along garland) ========
    light_cols_list = [[185, 25, 22], [22, 175, 22], [205, 205, 30]]
    for x_li in range(0, SIZE, 36):
        off_phase = ((x_li >> 4) & 1) * 8
        li_yi_gap = garland_base_y - off_phase + 16
        cols_light = light_cols_list[(x_li // 36) % len(light_cols_list)]
        for dy_li in range(-4, 5):
            for dx_li in range(-4, 5):
                if dx_li * dx_li + dy_li * dy_li > 12:
                    continue
                ny_li_v = li_yi_gap + dy_li
                nx_li_v = x_li + dx_li
                if 0 <= ny_li_v < SIZE and 0 <= nx_li_v < SIZE:
                    d_sq_lig = (dx_li ** 2 + dy_li ** 2) / 13.0
                    bl_val = max(0, 1 - d_sq_lig * 0.5)
                    for ci_lv in range(3):
                        px[ny_li_v][nx_li_v][ci_lv] = min(255, int(cols_light[ci_lv] * (0.7 + bl_val * 0.8)))

    # ======== RUINED DINNER ON THE TABLE ========

    # Spilled turkey dish
    ellipse_filled(px, 365, 348, 55, 38, [195, 152, 60])
    ellipse_filled(px, 370, 343, 38, 25, [210, 165, 72])

    # Grairy pool (dark brown spreading mess) — bigger for instant laugh
    ellipse_filled(px, 340, 395, 68, 45, [82, 55, 16])
    ellipse_filled(px, 375, 410, 48, 30, [92, 58, 18])
    ellipse_filled(px, 310, 420, 35, 22, [76, 50, 14])

    # Grairy drip trail toward dog (longer, wider = instant laugh punchline)
    num_drips = 72
    for i_gv in range(num_drips):
        ny_gv = 390 + int(i_gv * 1.6)
        gx_base_v = 345 + int(math.sin(i_gv * 0.18) * 12)
        gw_v = max(1, 7 - i_gv // 10)
        alpha_gr = max(3, int(220 * (1 - float(i_gv) / 75)))
        for d_gv in range(-gw_v, gw_v + 1):
            nx_gvr = gx_base_v + d_gv
            if 0 <= ny_gv < SIZE and 0 <= nx_gvr < SIZE:
                px[ny_gv][nx_gvr] = [72, 48, 16, alpha_gr]

    # Mashed potato blobs
    pot_blobs = [(245, 405), (400, 408), (192, 388), (420, 428)]
    for pb_cx, pb_cy in pot_blobs:
        circle_filled(px, pb_cx, pb_cy, 12, [250, 240, 218])

    # Cranberry sauce smear on table edge
    for i_cs_v in range(32):
        cs_x_val = 218 + i_cs_v * 4 + (i_cs_v * 7 & 6)
        cs_y_val = 450 + ((i_cs_v ^ (i_cs_v >> 1)) & 2) * 2
        for dy_csv in range(-5, 6):
            for dx_csv in range(-5, 6):
                if dx_csv * dx_csv + dy_csv * dy_csv > 30:
                    continue
                ny_csv = cs_y_val + dy_csv
                nx_csv = cs_x_val + dx_csv
                if 0 <= ny_csv < SIZE and 0 <= nx_csv < SIZE:
                    px[ny_csv][nx_csv] = [152, 24, 32, max(50, int(195 - abs(dx_csv) * 10))]

    # Small food debris scatter (seeded RNG)
    rng_v = 42
    def next_rng():
        nonlocal rng_v
        rng_v = (rng_v * 6364136223846793005 + 1) & ((1 << 64) - 1)
        return (rng_v >> 16) & 0x7FFF

    debris_cols = [[55, 122, 20], [248, 185, 32], [168, 26, 16],
                   [240, 225, 195], [142, 48, 170], [72, 138, 42]]
    for _d_i in range(75):
        rx_dv = next_rng() % SIZE
        ry_dv = next_rng()
        if ry_dv < 260 or ry_dv > 428:
            continue
        rd_s = 1 + (next_rng() & 2)
        dc_pick = debris_cols[next_rng() % len(debris_cols)]
        for dy_dd in range(-rd_s, rd_s + 1):
            for dx_dd in range(-rd_s, rd_s + 1):
                if dx_dd * dx_dd + dy_dd * dy_dd <= rd_s * rd_s:
                    nx_dv = rx_dv + dx_dd
                    ny_dv = ry_dv + dy_dd
                    if 0 <= ny_dv < SIZE and 0 <= nx_dv < SIZE:
                        px[ny_dv][nx_dv] = dc_pick + [255]

    # ======== THE GUILTY DOG ========

    dog_body_cx = 290
    dog_body_cy = 378

    # Dog body (shoulders visible behind table, bigger for at-glance recognition)
    for dy_dg in range(-65, 0):
        ny_dg_v = dog_body_cy + dy_dg
        if ny_dg_v < 168 or ny_dg_v >= SIZE:
            continue
        hw_dg = max(30, int(72 * (0.6 + 0.4 * (ny_dg_v - 178) / max(1, dog_body_cy - 178))))
        left_bound = dog_body_cx - hw_dg // 2
        brown_shades_list = [[210, 165, 72], [188, 142, 62], [168, 125, 52]]
        for dx_dg in range(-hw_dg * 3 // 4, hw_dg):
            nx_dg_v = dog_body_cx + dx_dg
            if left_bound > dog_body_cx + dx_dg:
                continue
            if nx_dg_v >= len(px[0]):
                break
            d_sq_sh = ((nx_dg_v - dog_body_cx) / (hw_dg + 1)) ** 2
            bs_idx = int((ny_dg_v - 178) / 50) % len(brown_shades_list)
            sh_b = max(0.6, 1 - d_sq_sh * 0.3)
            sc_row = brown_shades_list[bs_idx]
            px[ny_dg_v][nx_dg_v] = [int(sc_row[ci] * sh_b) for ci in range(3)] + [255]

    # Dog head — large rounded face (moved closer to plate, larger for instant recognition)
    hd_cx_val = 325
    hd_cy_val = dog_body_cy - 24
    hd_rw = 60
    hd_rh = 56
    ellipse_filled(px, hd_cx_val, hd_cy_val, hd_rw, hd_rh, [215, 178, 80])
    ellipse_filled(px, hd_cx_val + 1, hd_cy_val - 1, hd_rw - 4, hd_rh - 4, [225, 184, 88])

    # Floppy ears
    for ear_dir in [-1, 1]:
        ear_start_x = hd_cx_val + ear_dir * (hd_rw - 8)
        for dy_ear in range(-hd_rh, 25):
            ny_ear_v = hd_cy_val + dy_ear
            if ny_ear_v < 60 or ny_ear_v >= SIZE:
                continue
            ew_e = max(3, int(18 * (1 - (dy_ear / hd_rh) ** 2)))
            for dx_ear in range(-ew_e, ew_e + 1):
                nx_ear_v = ear_start_x + ear_dir * ew_e + int(dx_ear * 0.35)
                d_inner = (dx_ear * dx_ear) / ((ew_e * ew_e) + 1) if ew_e else 0
                shade_er = max(0, 1 - d_inner * 0.4)
                px[ny_ear_v][nx_ear_v] = [int(138 * shade_er + 165 * (1 - shade_er)),
                                           int(105 * shade_er + 125 * (1 - shade_er)),
                                           int(45 * shade_er + 55 * (1 - shade_er)), 255]

    # Muzzle area (lighter tan)
    for dy_mz in range(-14, 16):
        ny_mz_v = hd_cy_val + int(hd_rh / 3) + dy_mz
        if ny_mz_v < 60 or ny_mz_v >= SIZE:
            continue
        mw_mz = max(2, int(28 * (1.0 - ((dy_mz / 22) ** 2))))
        for dx_mz in range(-mw_mz, mw_mz + 1):
            nx_mz_v = hd_cx_val + 10 + dx_mz
            if 0 <= nx_mz_v < len(px[0]):
                d_sq_mi = (dx_mz * dx_mz) / ((mw_mz * mw_mz) + 1) + (dy_mz * dy_mz) / (576.0)
                mu_bright = max(0.7, 1 - math.sqrt(max(0, d_sq_mi)) * 0.35)
                px[ny_mz_v][nx_mz_v] = [int(248 * mu_bright), int(232 * mu_bright), int(178 * mu_bright), 255]

    # Black nose pad with sharp inner highlight for contrast
    circle_filled(px, hd_cx_val + 14, hd_cy_val + 14, 9, [8, 8, 8])
    circle_filled(px, hd_cx_val + 15, hd_cy_val + 13, 7, [20, 15, 18])
    # Tiny highlight at top of nose
    for dy_nh in range(-1, 2):
        for dx_nh in range(-1, 2):
            if dx_nh * dx_nh + dy_nh * dy_nh <= 1:
                nxh_n = hd_cx_val + 14 + dx_nh
                nyh_n = hd_cy_val + 12 + dy_nh
                if 0 <= nyh_n < SIZE and 0 <= nxh_n < len(px[0]):
                    px[nyh_n][nxh_n] = [60, 35, 45, 255]

    # Open mouth under nose (dark gap for gravy to escape)
    rectangle_filled(px, hd_cx_val + 6, hd_cy_val + 18, 14, 7, [30, 15, 12])

    # Pink tongue peeking out
    for dx_tgi in range(-5, 5):
        for dy_tgi in range(0, 4):
            ny_tgi = hd_cy_val + 19 + dy_tgi - (dy_tgi % 3) // 2
            nx_tgi = hd_cx_val + 9 + dx_tgi
            if 0 <= ny_tgi < SIZE and 0 <= nx_tgi < len(px[0]):
                px[ny_tgi][nx_tgi] = [200, 58, 78, 255]

    # === BIG GUILTY EYES (bigger, more shifty-guilty look) ===
    eye_L_cx = hd_cx_val - 14
    eye_L_cy = hd_cy_val - 6
    eye_L_r = 17
    eye_R_cx = hd_cx_val + 20
    eye_R_cy = hd_cy_val - 4
    eye_R_r = 17

    # Left eye (pupil shifted far right = shifty, looking away in denial)
    circle_filled(px, eye_L_cx, eye_L_cy, eye_L_r, [250, 250, 254])
    pupil_L_x = eye_L_cx + 9
    pupil_L_r = max(6, eye_L_r // 3)
    circle_filled(px, pupil_L_x, eye_L_cy, pupil_L_r, [8, 8, 10])
    # White catchlight in pupil for "wide-eyed" panic look
    for dy_hl in range(-1, 2):
        for dx_hl in range(-1, 2):
            if dx_hl * dx_hl + dy_hl * dy_hl <= 1:
                nxh_l = eye_L_cx - 5 + dx_hl
                nyh_l = eye_L_cy - 4 + dy_hl
                if 0 <= nyh_l < SIZE and 0 <= nxh_l < len(px[0]):
                    px[nyh_l][nxh_l] = [255, 255, 255, 255]

    # Right eye (pupil shifted far far right = panicked denial)
    circle_filled(px, eye_R_cx, eye_R_cy, eye_R_r, [250, 250, 254])
    pupil_R_x = eye_R_cx + 12
    pupil_R_r = max(6, eye_R_r // 3)
    circle_filled(px, pupil_R_x, eye_R_cy, pupil_R_r, [8, 8, 10])
    # White catchlight in pupil
    for dy_hr in range(-1, 2):
        for dx_hr in range(-1, 2):
            if dx_hr * dx_hr + dy_hr * dy_hr <= 1:
                nxh_r = eye_R_cx - 5 + dx_hr
                nyh_r = eye_R_cy - 4 + dy_hr
                if 0 <= nyh_r < SIZE and 0 <= nxh_r < len(px[0]):
                    px[nyh_r][nxh_r] = [255, 255, 255, 255]

    # === GRAVY DRIBBLE DOWN FROM MOUTH (punchline!) ===
    mouth_bottom_y = hd_cy_val + 18 + 7
    for dy_grd in range(8, 36):
        ny_gdr = mouth_bottom_y + dy_grd
        if ny_gdr >= SIZE:
            break
        gwr_v = max(1, min(4, 5 - dy_grd // 8))
        cx_dr = int(hd_cx_val + 13 + math.sin(dy_grd * 0.2) * 4)
        for dx_grd in range(-gwr_v, gwr_v + 1):
            nx_grd = cx_dr + dx_grd
            if 0 <= nx_grd < len(px[0]):
                sh_gt = min(1.0, 1.3 - dy_grd * 0.025)
                al_gt = max(5, int(210 * (1.0 - float(dy_grd) / 40)))
                px[ny_gdr][nx_grd] = [int(78 * sh_gt), int(52 * sh_gt), int(15 * sh_gt), al_gt]

    # Tiny secondary drip
    for dy_sdd in range(5, 18):
        ny_sd2 = mouth_bottom_y + dy_sdd
        if ny_sd2 >= SIZE:
            break
        sw_d = max(1, min(3, 4 - dy_sdd // 5))
        for dx_dd2 in range(-sw_d, sw_d + 1):
            nx_sd = int(hd_cx_val + 6) + dx_dd2 * (dy_sdd % 2 or 0)
            if 0 <= nx_sd < len(px[0]):
                px[ny_sd2][nx_sd] = [70, 46, 14, max(10, int(155 - dy_sdd * 6))]

    # Arched eyebrows (scared/guilty expression)
    for b_dir in [-1, 1]:
        ey_b_y = eye_L_cy if b_dir < 0 else eye_R_cy
        ey_b_x_base = eye_L_cx if b_dir < 0 else eye_R_cx + b_dir * 8
        for i_br in range(5):
            ny_bra = int(ey_b_y - 14 + math.sin(i_br / 2.5) * (-3 * b_dir))
            nx_bra = ey_b_x_base + i_br * 3
            if 0 <= ny_bra < SIZE and 0 <= nx_bra < len(px[0]):
                px[ny_bra][nx_bra] = [72, 52, 20, 255]

    # Paw print impression on gravy ("caught red-pawed" visual)
    for pv_cx_p, pv_cy_p in [(308, 410), (322, 426)]:
        pad_sz = 7
        for dy_pw in range(-pad_sz, pad_sz + 1):
            ny_pw_v = pv_cy_p + dy_pw
            if ny_pw_v >= SIZE:
                continue
            hw_pa = max(1, int(pad_sz * (1.0 - (dy_pw * dy_pw) / (pad_sz * pad_sz))))
            for dx_pa in range(-hw_pa, hw_pa + 1):
                nx_paw = pv_cx_p + dx_pa
                d_sq_pa = ((dx_pa * dx_pa) / max(hw_pa, 1)) / pad_sz + (dy_pw * dy_pw) / (pad_sz * pad_sz + 0.1)
                sh_pa_v = max(0.5, 1 - d_sq_pa * 0.35)
                if 0 <= nx_paw < len(px[0]):
                    px[ny_pw_v][nx_paw] = [int(148 * sh_pa_v), int(112 * sh_pa_v), int(38 * sh_pa_v), 255]

    # Fur texture on head edge
    fur_cols_lis = [[208, 165, 72], [220, 180, 84], [215, 172, 76]]
    rng_st = 7
    def rng_fr():
        nonlocal rng_st
        rng_st = (rng_st * 6364136223846793005 + 5) & ((1 << 64) - 1)
        return (rng_st >> 16) & 0x7FFF

    for i_ft in range(30):
        fv_v = rng_fr()
        fx_ft_val = hd_cx_val + int(((fv_v & 255) / 255.0 * 2 - 1)) * (hd_rw)
        fy_ft_val = hd_cy_val - hd_rh + ((fv_v >> 8) & 97) - 48
        for st_ln in range(3):
            ny_st_fr = int(fy_ft_val + st_ln)
            nx_st_fr = fx_ft_val + (i_ft * 2)
            if 0 <= ny_st_fr < SIZE:
                d_sq_check = ((nx_st_fr - hd_cx_val) ** 2) / (hd_rw * hd_rw + 1)
                d_sq_check += ((ny_st_fr - hd_cy_val) ** 2) / (hd_rh * hd_rh + 1)
                if d_sq_check < 0.93 and 0 <= nx_st_fr < len(px[0]):
                    px[ny_st_fr][nx_st_fr] = fur_cols_lis[(i_ft + st_ln) % len(fur_cols_lis)]

    # Snowflakes / confetti in upper scene
    for i_snow in range(20):
        sf_x_v = rng_fr() % SIZE
        sf_y_v = 50 + (rng_fr() % 155)
        sf_r_v = 1 + (rng_fr() & 3)
        circle_filled(px, sf_x_v, sf_y_v, sf_r_v, [235, 240, 255])

    # ======== TEXT CAPTION: "NOT ME!!" (denial) =======
    text_str = "NOT ME!!"
    scale_txt_val = 4
    gap_tx = 1

    def compute_letter_width(ch_v):
        grid_pts = FONT.get(ch_v, [(0, 2)])
        if not grid_pts:
            return 3
        last_col = max(pt[1] for pt in grid_pts)
        return last_col + 1

    total_text_w = 0
    for ch_tx in text_str:
        lw = compute_letter_width(ch_tx) + gap_tx
        total_text_w += lw * scale_txt_val
    total_text_w -= gap_tx * scale_txt_val

    txt_sx = max(0, (SIZE - total_text_w) // 2)
    txt_by2 = SIZE - 30

    x_cursor_x = txt_sx
    for ch_tx in text_str:
        grid_pts_tx = FONT.get(ch_tx, [(0, 2)])
        if not grid_pts_tx:
            continue
        max_col_v = max(pt[1] for pt in grid_pts_tx) + 1

        for row_o, col_o in grid_pts_tx:
            ox_base = x_cursor_x + col_o * scale_txt_val
            oy_base = txt_by2 + row_o * scale_txt_val
            half_s = max(1, scale_txt_val // 3)
            # Red outline
            for sy_o in range(scale_txt_val):
                for sx_o in range(scale_txt_val):
                    fx_out = ox_base + sx_o
                    fy_out = oy_base + sy_o
                    if half_s <= 0:
                        continue
                    is_outer_x = (sx_o == 0 or sx_o >= scale_txt_val - half_s)
                    is_outer_y = (sy_o == 0 or sy_o >= scale_txt_val - half_s)
                    if is_outer_x or is_outer_y:
                        if 0 <= fy_out < SIZE and 0 <= fx_out < len(px[0]):
                            px[fy_out][fx_out] = [165, 28, 28, 255]
            # White fill (center only)
            for sy_i in range(scale_txt_val):
                for sx_i in range(scale_txt_val):
                    if half_s > 0 and not ((sx_i == 0 or sx_i >= scale_txt_val - half_s) or
                                            (sy_i == 0 or sy_i >= scale_txt_val - half_s)):
                        fx_in = ox_base + sx_i
                        fy_in = oy_base + sy_i
                        if 0 <= fy_in < SIZE and 0 <= fx_in < len(px[0]):
                            px[fy_in][fx_in] = [255, 255, 255, 255]

        x_cursor_x += (max_col_v + gap_tx) * scale_txt_val

    # ======== OUTPUT ========
    out_dir_p = "/output"
    os.makedirs(out_dir_p, exist_ok=True)
    save_png(px, SIZE, os.path.join(out_dir_p, "entry.png"))


if __name__ == '__main__':
    main()
