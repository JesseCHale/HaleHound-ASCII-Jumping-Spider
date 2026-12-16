#!/usr/bin/env python3
"""
HaleHound(TM) ASCII Jumping Spider (Phidippus) — Cross-Platform Terminal Edition
Works on macOS, Windows (Windows Terminal / PowerShell / cmd), and Linux.
Zero external dependencies (Python 3 standard library only).

Controls:
  [Space] / [J]  Launch silk-tethered ballistic Jump Strike
  [A]            Toggle Auto-Hunt autonomous leaps
  [Q] / Ctrl+C   Quit cleanly
"""

import argparse
import math
import os
import random
import shutil
import sys
import time

IS_WINDOWS = os.name == "nt"

if IS_WINDOWS:
    import ctypes
    import msvcrt
else:
    import select
    import termios
    import tty


def enable_terminal_mode():
    if IS_WINDOWS:
        try:
            kernel32 = ctypes.windll.kernel32
            kernel32.SetConsoleOutputCP(65001)
            handle = kernel32.GetStdHandle(-11)  # STD_OUTPUT_HANDLE
            mode = ctypes.c_uint32()
            if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
                kernel32.SetConsoleMode(handle, mode.value | 0x0004)  # ENABLE_VIRTUAL_TERMINAL_PROCESSING
        except Exception:
            pass
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
        return None
    else:
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
        if not sys.stdin.isatty():
            return None
        fd = sys.stdin.fileno()
        old = termios.tcgetattr(fd)
        tty.setcbreak(fd)
        return old


def restore_terminal_mode(old_settings):
    if not IS_WINDOWS and old_settings is not None:
        try:
            termios.tcsetattr(sys.stdin.fileno(), termios.TCSADRAIN, old_settings)
        except Exception:
            pass


def read_key_nonblocking():
    if IS_WINDOWS:
        if msvcrt.kbhit():
            ch = msvcrt.getwch()
            return ch
        return None
    if not sys.stdin.isatty():
        return None
    r, _, _ = select.select([sys.stdin], [], [], 0)
    if r:
        return sys.stdin.read(1)
    return None


# ANSI 24-bit TrueColor palette matching the web Fire & Brimstone Jumping Spider
ANSI_COLORS = [
    "\x1b[38;2;255;250;230m",  # 0: white-gold eye catchlight / fang tip
    "\x1b[38;2;255;206;114m",  # 1: bright golden fuzzy leg bands
    "\x1b[38;2;255;138;46m",   # 2: warm fire-orange plush fur
    "\x1b[38;2;232;68;26m",    # 3: deep fiery ember fur
    "\x1b[38;2;182;26;34m",    # 4: dark arterial crimson underfur
    "\x1b[38;2;255;28;66m",    # 5: glowing scarlet dorsal spot / venom burst
    "\x1b[38;2;188;44;148m",   # 6: luminous magenta-violet core
    "\x1b[38;2;112;32;140m",   # 7: deep velvet purple
    "\x1b[38;2;255;188;118m",  # 8: safety-silk jump tether
    "\x1b[38;2;64;245;186m",   # 9: iridescent metallic emerald chelicerae
    "\x1b[38;2;120;96;102m",   # 10: muted HUD text
]
ANSI_RESET = "\x1b[0m"


class JumpingSpiderTerminal:
    def __init__(self, cols, rows):
        self.cols = cols
        self.rows = rows
        self.w = float(cols)
        self.h = float(rows - 2) * 2.0  # square-aspect virtual coordinates (terminal cells are ~1x2)
        self.x = self.w * 0.45
        self.y = self.h * 0.50
        self.vx = 0.0
        self.vy = 0.0
        self.angle = -0.3
        self.abd_angle = -0.3
        self.head_tilt = 0.0
        self.tx = self.w * 0.65
        self.ty = self.h * 0.44
        self.phase = "IDLE"  # IDLE | CROUCH | LEAP | BITE | RECOIL
        self.phase_t = 0.0
        self.jump_sx = self.x
        self.jump_sy = self.y
        self.jump_ex = self.x
        self.jump_ey = self.y
        self.jump_dur = 0.36
        self.alt_z = 0.0
        self.tether = None
        self.tether_fade = 0.0
        self.auto_hunt = True
        self.pause_t = 0.35
        self.skitter_t = 0.0
        self.bpm = 96
        self.t = 0.0
        self.sparks = []
        self.ripples = []
        self.embers = [
            [random.uniform(0, self.w), random.uniform(0, self.h), random.uniform(-2.0, 2.0), -random.uniform(3.0, 7.0), random.uniform(0, 6.28)]
            for _ in range(28)
        ]

        # Stout muscular Phidippus leg ratios scaled to terminal aspect
        self.leg_cfg = [
            # Left (-1)
            (-1, 0,  3.2, -2.8, -0.44, 17.5, 9.2, 10.8, 0),
            (-1, 1,  1.2, -3.4, -1.10, 14.5, 7.6,  9.0, 1),
            (-1, 2, -1.0, -3.4, -1.88, 13.8, 7.2,  8.5, 0),
            (-1, 3, -2.8, -2.6, -2.52, 17.0, 9.0, 10.5, 1),
            # Right (+1)
            ( 1, 0,  3.2,  2.8,  0.44, 17.5, 9.2, 10.8, 1),
            ( 1, 1,  1.2,  3.4,  1.10, 14.5, 7.6,  9.0, 0),
            ( 1, 2, -1.0,  3.4,  1.88, 13.8, 7.2,  8.5, 1),
            ( 1, 3, -2.8,  2.6,  2.52, 17.0, 9.0, 10.5, 0),
        ]
        self.legs = []
        for side, pair, mx, my, ra, rr, l1, l2, grp in self.leg_cfg:
            fx = self.x + math.cos(ra + self.angle) * rr
            fy = self.y + math.sin(ra + self.angle) * rr
            self.legs.append({
                "side": side, "pair": pair, "mx": mx, "my": my,
                "ra": ra, "rr": rr, "l1": l1, "l2": l2, "grp": grp,
                "fx": fx, "fy": fy, "sx": fx, "sy": fy, "gx": fx, "gy": fy,
                "step": False, "st": 1.0, "lift": 0.0,
            })

    def resize(self, cols, rows):
        if cols != self.cols or rows != self.rows:
            self.cols = cols
            self.rows = rows
            self.w = float(cols)
            self.h = float(max(12, rows - 2)) * 2.0
            self.x = max(14.0, min(self.w - 14.0, self.x))
            self.y = max(14.0, min(self.h - 14.0, self.y))

    def trigger_jump(self, tx=None, ty=None):
        if tx is None or ty is None:
            a = self.angle + random.uniform(-1.3, 1.3)
            dist = min(self.w, self.h) * 0.42
            tx = self.x + math.cos(a) * dist
            ty = self.y + math.sin(a) * dist
        self.jump_ex = max(16.0, min(self.w - 16.0, tx))
        self.jump_ey = max(16.0, min(self.h - 16.0, ty))
        self.phase = "CROUCH"
        self.phase_t = 0.0
        self.tether = (self.x - math.cos(self.abd_angle) * 8.5, self.y - math.sin(self.abd_angle) * 8.5)
        self.tether_fade = 1.0

    def spawn_burst(self, x, y, count=26):
        for _ in range(count):
            a = random.uniform(0, math.tau)
            sp = random.uniform(12.0, 42.0)
            self.sparks.append([
                x, y, math.cos(a) * sp, math.sin(a) * sp,
                random.uniform(0.35, 0.85),
                random.choice(["*", "+", ":", "."]),
                5 if random.random() < 0.7 else 0,
            ])

    def update(self, dt):
        self.t += dt
        if self.phase == "IDLE" and self.tether_fade > 0:
            self.tether_fade = max(0.0, self.tether_fade - dt * 0.45)

        attacking = self.phase != "IDLE"
        if attacking:
            self.phase_t += dt

        target_angle = self.angle
        tilt_target = 0.0

        if self.phase == "CROUCH":
            target_angle = math.atan2(self.jump_ey - self.y, self.jump_ex - self.x)
            self.vx *= 0.8
            self.vy *= 0.8
            tilt_target = math.sin(self.phase_t * 36.0) * 0.16
            self.bpm = 196
            if self.phase_t >= 0.30:
                self.phase = "LEAP"
                self.phase_t = 0.0
                self.jump_sx, self.jump_sy = self.x, self.y
                d = math.hypot(self.jump_ex - self.x, self.jump_ey - self.y)
                self.jump_dur = max(0.24, min(0.42, d / 115.0))
        elif self.phase == "LEAP":
            u = min(1.0, self.phase_t / self.jump_dur)
            eu = 1.0 - (1.0 - u) ** 1.4
            self.x = self.jump_sx + (self.jump_ex - self.jump_sx) * eu
            self.y = self.jump_sy + (self.jump_ey - self.jump_sy) * eu
            target_angle = math.atan2(self.jump_ey - self.jump_sy, self.jump_ex - self.jump_sx)
            self.alt_z = 4.0 * u * (1.0 - u) * 22.0
            self.bpm = 236
            if u >= 1.0:
                self.alt_z = 0.0
                self.phase = "BITE"
                self.phase_t = 0.0
                fx = self.x + math.cos(self.angle) * 5.0
                fy = self.y + math.sin(self.angle) * 5.0
                self.spawn_burst(fx, fy, 32)
                self.ripples.append([fx, fy, 2.0, 26.0])
        elif self.phase == "BITE":
            self.alt_z = 0.0
            self.bpm = 248
            if self.phase_t >= 0.62:
                self.phase = "RECOIL"
                self.phase_t = 0.0
        elif self.phase == "RECOIL":
            u = min(1.0, self.phase_t / 0.32)
            self.alt_z = math.sin(u * math.pi) * 5.0
            self.x = max(14.0, min(self.w - 14.0, self.x - math.cos(self.angle) * 24.0 * (1.0 - u) * dt))
            self.y = max(14.0, min(self.h - 14.0, self.y - math.sin(self.angle) * 24.0 * (1.0 - u) * dt))
            self.bpm = 158
            if self.phase_t >= 0.32:
                self.alt_z = 0.0
                self.phase = "IDLE"
                self.phase_t = 0.0
                self.pause_t = 0.55
        else:
            self.alt_z = 0.0
            if self.pause_t > 0:
                self.pause_t -= dt
                self.vx *= 0.7
                self.vy *= 0.7
                tilt_target = math.sin(self.t * 2.4) * 0.16
                self.bpm = 96
            else:
                if self.skitter_t <= 0:
                    if self.auto_hunt and random.random() < 0.34:
                        self.trigger_jump()
                    else:
                        self.tx = random.uniform(18.0, max(20.0, self.w - 18.0))
                        self.ty = random.uniform(18.0, max(20.0, self.h - 18.0))
                        self.skitter_t = random.uniform(0.45, 0.95)
                dx, dy = self.tx - self.x, self.ty - self.y
                dist = math.hypot(dx, dy)
                target_angle = math.atan2(dy, dx)
                self.skitter_t -= dt
                if dist > 8.0 and self.skitter_t > 0:
                    spd = min(30.0, max(12.0, dist * 0.9))
                    self.vx += (math.cos(self.angle) * spd - self.vx) * min(1.0, dt * 10.0)
                    self.vy += (math.sin(self.angle) * spd - self.vy) * min(1.0, dt * 10.0)
                    self.bpm = 138
                else:
                    self.skitter_t = 0.0
                    self.pause_t = random.uniform(0.45, 1.05)
                self.x = max(14.0, min(self.w - 14.0, self.x + self.vx * dt))
                self.y = max(14.0, min(self.h - 14.0, self.y + self.vy * dt))

        da = (target_angle - self.angle + math.pi) % math.tau - math.pi
        self.angle += da * min(1.0, dt * (20.0 if attacking else 10.0))
        ad = (self.angle - self.abd_angle + math.pi) % math.tau - math.pi
        self.abd_angle += ad * min(1.0, dt * 7.0)
        self.head_tilt += (tilt_target - self.head_tilt) * min(1.0, dt * 10.0)

        # Update legs
        grp_step = [0, 0]
        for l in self.legs:
            if l["step"]:
                grp_step[l["grp"]] += 1

        for l in self.legs:
            if self.phase == "LEAP":
                off = 0.34 if l["pair"] == 0 else (0.94 if l["pair"] == 1 else (2.12 if l["pair"] == 2 else 2.66))
                r = 18.5 if l["pair"] in (0, 3) else 15.0
                a = self.angle + l["side"] * off
                l["fx"] = self.x + math.cos(a) * r
                l["fy"] = self.y + math.sin(a) * r
                l["lift"] = 0.7
                l["step"] = False
                continue
            if self.phase == "CROUCH":
                r = l["rr"] * (0.72 if l["pair"] == 3 else 0.80)
                tx = self.x + math.cos(self.angle + l["ra"]) * r
                ty = self.y + math.sin(self.angle + l["ra"]) * r
                l["fx"] += (tx - l["fx"]) * min(1.0, dt * 16.0)
                l["fy"] += (ty - l["fy"]) * min(1.0, dt * 16.0)
                l["lift"] = 0.5 if l["pair"] == 0 else 0.0
                l["step"] = False
                continue

            ix = self.x + math.cos(self.angle + l["ra"]) * l["rr"] + self.vx * 0.14
            iy = self.y + math.sin(self.angle + l["ra"]) * l["rr"] + self.vy * 0.14
            if l["step"]:
                l["st"] = min(1.0, l["st"] + dt * 11.0)
                st = l["st"]
                e = 2 * st * st if st < 0.5 else 1 - ((-2 * st + 2) ** 2) / 2
                l["fx"] = l["sx"] + (l["gx"] - l["sx"]) * e
                l["fy"] = l["sy"] + (l["gy"] - l["sy"]) * e
                l["lift"] = math.sin(st * math.pi)
                if st >= 1.0:
                    l["step"] = False
                    l["lift"] = 0.0
            else:
                l["lift"] = max(0.0, l["lift"] - dt * 8.0)
                err = math.hypot(l["fx"] - ix, l["fy"] - iy)
                if (err > 4.6 and grp_step[1 - l["grp"]] == 0 and grp_step[l["grp"]] < 3) or err > 8.0:
                    l["step"] = True
                    l["st"] = 0.0
                    l["sx"], l["sy"] = l["fx"], l["fy"]
                    l["gx"], l["gy"] = ix, iy
                    grp_step[l["grp"]] += 1

        # Update sparks, ripples, embers
        for sp in self.sparks[:]:
            sp[4] -= dt
            if sp[4] <= 0:
                self.sparks.remove(sp)
                continue
            sp[0] += sp[2] * dt
            sp[1] += sp[3] * dt
            sp[2] *= 0.90
            sp[3] *= 0.90

        for rp in self.ripples[:]:
            rp[2] += dt * 55.0
            if rp[2] >= rp[3]:
                self.ripples.remove(rp)

        for e in self.embers:
            e[4] += dt * 3.0
            e[0] = (e[0] + (e[2] + math.sin(e[4]) * 1.6) * dt) % self.w
            e[1] += e[3] * dt
            if e[1] < 0:
                e[1] = self.h
                e[0] = random.uniform(0, self.w)

    def render(self):
        rows = max(12, self.rows - 2)
        cols = self.cols
        grid_ch = [[" "] * cols for _ in range(rows)]
        grid_ci = [[-1] * cols for _ in range(rows)]
        grid_z = [[-999.0] * cols for _ in range(rows)]

        def put(vx, vy, z, ch, ci):
            c = int(round(vx))
            r = int(round((vy - z * 0.45) * 0.5))
            if 0 <= c < cols and 0 <= r < rows and z >= grid_z[r][c]:
                grid_z[r][c] = z
                grid_ch[r][c] = ch
                grid_ci[r][c] = ci

        def draw_line(x0, y0, z0, x1, y1, z1, ch_a, ch_b, ci_a, ci_b, thick=False):
            dist = math.hypot(x1 - x0, y1 - y0)
            steps = max(2, int(dist * 1.4))
            for i in range(steps + 1):
                t = i / steps
                x = x0 + (x1 - x0) * t
                y = y0 + (y1 - y0) * t
                z = z0 + (z1 - z0) * t
                band = math.sin(t * math.pi * 3.0) > 0.2
                ch = ch_a if band else ch_b
                ci = ci_a if band else ci_b
                put(x, y, z, ch, ci)
                if thick and i % 2 == 0:
                    put(x + 0.7, y, z - 0.1, "'", ci_b)

        # 1. Ambient embers
        for e in self.embers:
            put(e[0], e[1], -5.0, "." if math.sin(e[4]) < 0.3 else "·", 3 if math.sin(e[4]) > 0.3 else 4)

        # 2. Safety-silk jump tether
        if self.tether is not None and self.tether_fade > 0.05:
            sx = self.x - math.cos(self.abd_angle) * 8.5
            sy = self.y - math.sin(self.abd_angle) * 8.5
            draw_line(self.tether[0], self.tether[1], 0.0, sx, sy, self.alt_z, "·", ".", 8, 8)
            put(self.tether[0], self.tether[1], 1.0, "+", 1)

        # 3. Impact ripples & venom sparks
        for rp in self.ripples:
            pts = max(16, int(math.tau * rp[2] * 0.9))
            for k in range(pts):
                a = (k / pts) * math.tau
                put(rp[0] + math.cos(a) * rp[2], rp[1] + math.sin(a) * rp[2], 2.0, "+", 5)
        for sp in self.sparks:
            put(sp[0], sp[1], 6.0, sp[5], sp[6])

        # Scale slightly upward during mid-air leap!
        sc = 1.0 + (self.alt_z / 22.0) * 0.25
        cb, sb = math.cos(self.angle), math.sin(self.angle)
        attacking = self.phase in ("CROUCH", "LEAP", "BITE")

        # 4. 8 Stout Fuzzy Jumping Spider Legs
        for l in self.legs:
            mx = self.x + (l["mx"] * cb - l["my"] * sb) * sc
            my = self.y + (l["mx"] * sb + l["my"] * cb) * sc
            fx = self.x + (l["fx"] - self.x) * sc
            fy = self.y + (l["fy"] - self.y) * sc
            dx, dy = fx - mx, fy - my
            d = max(3.0, min((l["l1"] + l["l2"]) * sc * 0.94, math.hypot(dx, dy)))
            fa = math.atan2(dy, dx)
            lat = l["side"] * (1 if l["pair"] < 2 else -1)
            l1, l2 = l["l1"] * sc, l["l2"] * sc
            cos_a = max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))
            ka = fa + math.acos(cos_a) * 0.56 * lat
            kx = mx + math.cos(ka) * l1
            ky = my + math.sin(ka) * l1
            kz = self.alt_z + 5.5 + l["lift"] * 4.0

            draw_line(mx, my, self.alt_z + 1.5, kx, ky, kz, "#", ":", 1, 2, thick=True)
            draw_line(kx, ky, kz, fx, fy, self.alt_z + l["lift"] * 3.0, ":", "·", 2, 3, thick=(l["pair"] == 0))
            put(kx, ky, kz + 0.5, "*", 1)
            put(fx, fy, self.alt_z + l["lift"] * 3.0 + 0.5, "·", 1)

        # 5. Plump Fuzzy Abdomen + Bold Dorsal Diamond Spot
        abd_x = self.x - math.cos(self.abd_angle) * 7.8 * sc
        abd_y = self.y - math.sin(self.abd_angle) * 7.8 * sc
        ca, sa = math.cos(self.abd_angle), math.sin(self.abd_angle)
        rx, ry = 5.6 * sc, 4.4 * sc
        for ix in range(-7, 8):
            for iy in range(-6, 7):
                nx = ix / rx
                ny = iy / ry
                r2 = nx * nx + ny * ny
                if r2 > 1.0:
                    continue
                wx = abd_x + ix * ca - iy * sa
                wy = abd_y + ix * sa + iy * ca
                nz = math.sqrt(max(0.0, 1.0 - r2))
                in_diamond = (-0.18 < nx < 0.36) and (abs(ny) < 0.38 - (nx + 0.18) * 0.55)
                in_rear = math.hypot((nx + 0.45) * 1.4, (abs(ny) - 0.25) * 1.8) < 0.26
                if in_diamond:
                    put(wx, wy, self.alt_z + 3.0 + nz * 2.0, "@" if abs(ny) < 0.15 else "*", 5)
                elif in_rear:
                    put(wx, wy, self.alt_z + 3.0 + nz * 2.0, "+", 1)
                elif r2 > 0.72:
                    put(wx, wy, self.alt_z + 2.5 + nz * 2.0, "'" if (ix + iy) % 2 == 0 else ":", 2)
                else:
                    put(wx, wy, self.alt_z + 2.5 + nz * 2.0, "·", 6 if (ix + iy) % 3 == 0 else 7)

        # 6. Boxy Prosoma + Huge Gleaming Eyes + Iridescent Emerald Chelicerae
        ha = self.angle + self.head_tilt
        ch_, sh_ = math.cos(ha), math.sin(ha)
        hx = self.x + cb * 1.2 * sc
        hy = self.y + sb * 1.2 * sc
        prx, pry = 4.2 * sc, 3.8 * sc
        for ix in range(-5, 6):
            for iy in range(-5, 5):
                u = ix / prx
                v = iy / pry
                if abs(u) ** 2.6 + abs(v) ** 2.6 > 1.0:
                    continue
                wx = hx + ix * ch_ - iy * sh_
                wy = hy + ix * sh_ + iy * ch_
                put(wx, wy, self.alt_z + 3.6, ":" if u > 0.55 else "·", 1 if u > 0.65 else 3)

        # Iridescent metallic emerald chelicerae (flare scarlet-white during attack!)
        for side in (-1, 1):
            cx_ = hx + 4.3 * sc * ch_ - (side * 1.2 * sc) * sh_
            cy_ = hy + 4.3 * sc * sh_ + (side * 1.2 * sc) * ch_
            put(cx_, cy_, self.alt_z + 5.0, "*" if attacking else "#", 5 if attacking else 9)

        # Huge forward principal eyes (AME) + lateral eyes (ALE)
        for ex, ey, ch_eye, ci_eye in [
            (3.9 * sc, -1.1 * sc, "O", 0),
            (3.9 * sc,  1.1 * sc, "O", 0),
            (3.2 * sc, -2.5 * sc, "o", 1),
            (3.2 * sc,  2.5 * sc, "o", 1),
        ]:
            wx = hx + ex * ch_ - ey * sh_
            wy = hy + ex * sh_ + ey * ch_
            put(wx, wy, self.alt_z + 6.0, ch_eye, 5 if attacking else ci_eye)

        # Build single atomic ANSI frame string
        out = ["\x1b[H"]
        for r in range(rows):
            last_ci = -1
            line = []
            row_ch = grid_ch[r]
            row_ci = grid_ci[r]
            for c in range(cols):
                ch = row_ch[c]
                ci = row_ci[c]
                if ci != last_ci:
                    line.append(ANSI_RESET if ci == -1 else ANSI_COLORS[ci])
                    last_ci = ci
                line.append(ch)
            if last_ci != -1:
                line.append(ANSI_RESET)
            out.append("".join(line))

        state_label = {
            "IDLE": "WATCHING" if self.pause_t > 0 else "SKITTERING",
            "CROUCH": "CROUCHING",
            "LEAP": "AIRBORNE!",
            "BITE": "VENOM BITE!",
            "RECOIL": "HOP BACK",
        }[self.phase]
        hud = (
            f"{ANSI_COLORS[1]}HaleHound™ · PHIDIPPUS JUMPING SPIDER{ANSI_RESET}  "
            f"{ANSI_COLORS[10]}state:{ANSI_RESET} {ANSI_COLORS[5]}{state_label:<11}{ANSI_RESET} "
            f"{ANSI_COLORS[10]}alt:{ANSI_RESET} {ANSI_COLORS[1]}{int(self.alt_z*6):>3}px{ANSI_RESET} "
            f"{ANSI_COLORS[10]}bpm:{ANSI_RESET} {ANSI_COLORS[2]}{self.bpm:<3}{ANSI_RESET}  "
            f"{ANSI_COLORS[10]}[Space/J] Jump  [A] Auto:{'ON ' if self.auto_hunt else 'OFF'}  [Q] Quit{ANSI_RESET}"
        )
        out.append("\x1b[2K" + hud)
        return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(description="HaleHound(TM) ASCII Jumping Spider")
    parser.add_argument("--fps", type=int, default=30, help="Target frame rate (default: 30)")
    parser.add_argument("--mode", choices=["hunt", "stalk"], default="hunt", help="Starting mode (default: hunt)")
    args = parser.parse_args()
    target_fps = max(5, min(60, args.fps))

    old_settings = enable_terminal_mode()
    size = shutil.get_terminal_size((100, 34))
    sim = JumpingSpiderTerminal(size.columns, size.lines)
    sim.auto_hunt = (args.mode == "hunt")
    sys.stdout.write("\x1b[?25l\x1b[2J\x1b[H")
    sys.stdout.flush()

    prev = time.perf_counter()
    try:
        while True:
            now = time.perf_counter()
            dt = min(0.05, max(0.001, now - prev))
            prev = now

            sz = shutil.get_terminal_size((100, 34))
            sim.resize(sz.columns, sz.lines)

            key = read_key_nonblocking()
            if key:
                k = key.lower()
                if k in ("q", "\x03"):
                    break
                elif k in (" ", "j"):
                    sim.trigger_jump()
                elif k == "a":
                    sim.auto_hunt = not sim.auto_hunt

            sim.update(dt)
            sys.stdout.write(sim.render())
            sys.stdout.flush()

            elapsed = time.perf_counter() - now
            sleep_for = (1.0 / float(target_fps)) - elapsed
            if sleep_for > 0:
                time.sleep(sleep_for)
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write(ANSI_RESET + "\x1b[?25h\x1b[2J\x1b[H")
        sys.stdout.flush()
        restore_terminal_mode(old_settings)


if __name__ == "__main__":
    main()
