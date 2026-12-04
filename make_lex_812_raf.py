#!/usr/bin/env python3
"""Izhikevich lexicon figure 8.1.2 — resonate-and-fire: static PNG plus
a live interactive explorer (the explorer is the main event).

    python3 make_lex_812_raf.py            save the PNG, then open the GUI
    python3 make_lex_812_raf.py --image    save the PNG only, and exit

Model (book Fig. 8.2 values): dz/dt = (b + i*w) z + I, threshold y = 1,
reset z <- i (the point (0, 1)). Time is the model's rescaled time.

THE PNG (output/lex-812-raf.png) — two rows comparing stability:
Top: stable focus b = -0.05 with a steady pulse I = 0.1 (t = 10-70).
The pulse moves the focus from the origin to z* = -I/(b + i*w) =
(0.08, 0.38), below threshold: the trajectory rings into the shifted
focus, then rings back when the pulse ends. I = 0.1, not 0.2: with
I = 0.2 the shifted focus is (0.15, 0.77), still below threshold, but
the first swing overshoots and crosses y = 1 at t ~ 19 — a focus below
threshold does not guarantee no spike.
Bottom: unstable focus b = +0.05, one brief kick (I = 1.6, t = 2-4, the
book's kick), then no input: the spiral runs outward, crosses y = 1,
resets to i, and grows again — a self-sustained pacemaker, spikes
every ~20.3 time units. b = 0 is the boundary: perfect circles, the
Hopf point.

THE EXPLORER — one live system instead of two frozen rows:
  sliders   b (-0.15..+0.15), w (0.05..0.60), pulse amplitude I
            (0..0.30). Dragging b through zero turns the spiral-in into
            a spiral-out through the perfect circles at b = 0: the
            stable/unstable comparison as one gesture.
  buttons   Pulse on/off (held), Kick (I = 1.6 for 2 time units),
            Pause, Clear, and presets Stable / Boundary / Unstable.
  panels    the phase plane, live (focus marker sits where the current
            input puts it; reset jumps drawn dashed orange), and a
            scrolling y(t) trace (last 120 time units).
Firing is on upward crossings of y = 1 only: the reset puts z exactly
on the threshold, so a naive y >= 1 test would re-fire every step
while b > 0.

History: v1 of this script also baked an orbs-over-PNG HTML companion;
that was retired at Saul's direction (2026-12-03) — the live window
replaces it. The old single-kick figure remains reproducible from
make_izhikevich_lexicon_figs.py, which is untouched.

Needs numpy and matplotlib. The GUI needs an interactive backend
(TkAgg or QtAgg — the script tries both); --image needs neither.
Writes the PNG into an output/ folder beside this script.
"""
import sys
from pathlib import Path

import numpy as np
import matplotlib

OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)

BG = "#1E1E1E"; INK = "#D4D4D4"; MUT = "#9A9A9A"; GRID = "#3A3A3A"
BLUE = "#569CD6"; TEAL = "#4EC9B0"; PUR = "#C586C0"
ORANGE = "#E8A33D"; RED = "#F44747"; SKY = "#9CDCFE"
PANEL = "#2D2D30"; PANEL_HI = "#3A3A3D"

OMEGA_BOOK = 0.25
DT_FIG = 0.01
T_END = 120.0


def simulate(b, w, drive, t_end=T_END, dt=DT_FIG):
    """Integrate dz/dt = (b + i*w) z + I(t); fire on upward crossings
    of y = 1 only. Returns (T, z, spike_times, crossing_points)."""
    T = np.arange(0, t_end, dt)
    z = np.empty(len(T), dtype=complex)
    spikes, crossings = [], []
    below = True
    for i in range(1, len(T)):
        z[i] = z[i - 1] + dt * ((b + 1j * w) * z[i - 1] + drive(T[i - 1]))
        if z[i].imag >= 1.0 and below:
            spikes.append(float(T[i]))
            crossings.append((float(z[i].real), 1.0))
            z[i] = 1j
            below = False
        elif z[i].imag < 1.0:
            below = True
    return T, z, spikes, crossings


# ============================ static PNG ============================

def build_static_png():
    import matplotlib.pyplot as plt
    from matplotlib import gridspec

    W = OMEGA_BOOK
    T = np.arange(0, T_END, DT_FIG)
    _, Z_TOP, SPIKES_TOP, _ = simulate(
        -0.05, W, lambda t: 0.1 if 10 <= t < 70 else 0.0)
    _, Z_BOT, SPIKES_BOT, CROSS_BOT = simulate(
        0.05, W, lambda t: 1.6 if 2 <= t < 4 else 0.0)
    FOCUS = -0.1 / (-0.05 + 0.25j)          # (0.077, 0.385)

    assert not SPIKES_TOP, SPIKES_TOP
    print("top: no spikes; max y =", round(float(Z_TOP.imag.max()), 3),
          "| focus =", (round(FOCUS.real, 2), round(FOCUS.imag, 2)))
    print("bottom spikes at:", [round(s, 1) for s in SPIKES_BOT],
          "| mean interval =", round(float(np.mean(np.diff(SPIKES_BOT))), 2))

    def style(ax):
        ax.set_facecolor(BG)
        for s in ax.spines.values():
            s.set_color(GRID)
        ax.tick_params(colors=MUT, labelsize=10)
        ax.grid(True, color=GRID, lw=0.5, alpha=0.55)

    fig = plt.figure(figsize=(13.33, 9.6), dpi=150)
    fig.patch.set_facecolor(BG)
    gs = gridspec.GridSpec(4, 2, width_ratios=[1.0, 1.35],
                           height_ratios=[0.55, 1.6, 0.55, 1.6],
                           hspace=0.45, wspace=0.22,
                           left=0.06, right=0.985, top=0.90, bottom=0.09)
    fig.suptitle("Resonate-and-fire (\u00a78.1.2) \u2014 forcing moves the "
                 "focus; flipping b flips stability",
                 color=INK, fontsize=15.5, x=0.52)

    # ---- top portrait ----
    ax = fig.add_subplot(gs[0:2, 0]); style(ax)
    ax.plot(Z_TOP.real, Z_TOP.imag, color=BLUE, lw=1.8)
    ax.axhline(1.0, color=RED, ls="--", lw=1.2)
    ax.text(0.56, 1.05, "threshold  y = 1", color=RED, fontsize=10, ha="right")
    ax.plot([0], [0], "o", ms=9, color=TEAL)
    ax.plot([FOCUS.real], [FOCUS.imag], "o", ms=8, mfc=BG, mec=PUR, mew=1.8)
    ax.annotate("", xy=(FOCUS.real - 0.015, FOCUS.imag - 0.015),
                xytext=(0.015, 0.015),
                arrowprops=dict(arrowstyle="->", color=PUR, lw=1.4))
    ax.text(0.10, 0.47, "focus moves\n(0, 0) \u2192 (0.08, 0.38)", color=PUR,
            fontsize=10)
    ax.text(-0.55, -0.38, "rings in, rings back:\nthe focus moves,\nthe spiral stays",
            color=INK, fontsize=10.5)
    ax.plot([0], [1], "s", ms=8, color=PUR)
    ax.text(0.04, 1.04, "$z_{reset}$ = i", color=PUR, fontsize=10.5)
    ax.set_xlim(-0.6, 0.6); ax.set_ylim(-0.5, 1.3)
    ax.set_xlabel("x  (current-like)", color=INK, fontsize=11.5)
    ax.set_ylabel("y  (voltage-like)", color=INK, fontsize=11.5)
    ax.set_title("stable focus, b = \u22120.05: steady pulse I = 0.1, t = 10\u201370",
                 color=INK, fontsize=12.5, loc="left")

    # ---- top I(t) strip ----
    axi = fig.add_subplot(gs[0, 1]); style(axi)
    axi.axvspan(10, 70, color="#FFFFFF", alpha=0.05)
    axi.plot([0, 10, 10, 70, 70, 120], [0, 0, 0.1, 0.1, 0, 0],
             color=ORANGE, lw=2.2)
    axi.text(40, 0.115, "steady pulse  I = 0.1", color=ORANGE, fontsize=10.5,
             ha="center")
    axi.set_xlim(0, 120); axi.set_ylim(-0.03, 0.16)
    axi.set_ylabel("I", color=INK, fontsize=11.5)
    axi.set_xticklabels([])
    axi.set_title("the input \u2014 on for 60, then off", color=INK,
                  fontsize=12.5, loc="left")

    # ---- top y(t) ----
    axv = fig.add_subplot(gs[1, 1]); style(axv)
    axv.axvspan(10, 70, color="#FFFFFF", alpha=0.05)
    axv.axhline(1.0, color=RED, ls="--", lw=1.1)
    axv.axhline(FOCUS.imag, color=PUR, ls=":", lw=1.3)
    axv.text(118, 1.04, "threshold y = 1", color=RED, fontsize=10, ha="right")
    axv.text(118, FOCUS.imag + 0.04, "shifted focus y = 0.38", color=PUR,
             fontsize=10, ha="right")
    axv.plot(T, Z_TOP.imag, color=SKY, lw=1.7)
    axv.annotate("rings at onset", (16, 0.55), xytext=(24, 0.95), color=TEAL,
                 fontsize=10.5,
                 arrowprops=dict(arrowstyle="->", color=TEAL, lw=1.1))
    axv.annotate("rings home", (76, 0.30), xytext=(82, 0.85), color=TEAL,
                 fontsize=10.5,
                 arrowprops=dict(arrowstyle="->", color=TEAL, lw=1.1))
    axv.set_xlim(0, 120); axv.set_ylim(-0.7, 1.3)
    axv.set_xlabel("t", color=INK, fontsize=12)
    axv.set_ylabel("y", color=INK, fontsize=12)

    # ---- bottom portrait ----
    axb = fig.add_subplot(gs[2:4, 0]); style(axb)
    bounds = [0] + [int(s / DT_FIG) for s in SPIKES_BOT] + [len(T)]
    for a, bnd in zip(bounds[:-1], bounds[1:]):
        axb.plot(Z_BOT[a:bnd].real, Z_BOT[a:bnd].imag, color=TEAL, lw=1.6)
    for (cx, cy) in CROSS_BOT:
        axb.plot([cx, 0], [cy, cy], color=ORANGE, ls="--", lw=1.4)
    axb.axhline(1.0, color=RED, ls="--", lw=1.2)
    axb.text(3.3, 1.06, "threshold  y = 1", color=RED, fontsize=10, ha="right")
    axb.plot([0], [0], "o", ms=9, color=TEAL)
    axb.text(0.15, -0.25, "rest: unstable focus\n(spirals out)", color=TEAL,
             fontsize=10.5)
    axb.plot([0], [1], "s", ms=8, color=PUR)
    axb.text(0.12, 1.04, "$z_{reset}$ = i", color=PUR, fontsize=10.5)
    axb.text(-1.9, -1.85, "reset jumps run along y = 1\n(dashed orange)",
             color=ORANGE, fontsize=10)
    axb.set_xlim(-2.0, 3.4); axb.set_ylim(-2.1, 1.4)
    axb.set_xlabel("x  (current-like)", color=INK, fontsize=11.5)
    axb.set_ylabel("y  (voltage-like)", color=INK, fontsize=11.5)
    axb.set_title("unstable focus, b = +0.05: one kick, then no input",
                  color=INK, fontsize=12.5, loc="left")

    # ---- bottom I(t) strip ----
    axib = fig.add_subplot(gs[2, 1]); style(axib)
    axib.axvspan(2, 4, color="#FFFFFF", alpha=0.05)
    axib.plot([0, 2, 2, 4, 4, 120], [0, 0, 1.6, 1.6, 0, 0],
              color=ORANGE, lw=2.2)
    axib.text(60, 1.75, "brief kick  I = 1.6  (t = 2\u20134 only)",
              color=ORANGE, fontsize=10.5, ha="center")
    axib.set_xlim(0, 120); axib.set_ylim(-0.3, 2.0)
    axib.set_ylabel("I", color=INK, fontsize=11.5)
    axib.set_xticklabels([])
    axib.set_title("the input \u2014 a 2-unit kick, then nothing",
                   color=INK, fontsize=12.5, loc="left")

    # ---- bottom y(t) ----
    axvb = fig.add_subplot(gs[3, 1]); style(axvb)
    axvb.axhline(1.0, color=RED, ls="--", lw=1.1)
    axvb.text(118, 1.06, "threshold y = 1", color=RED, fontsize=10, ha="right")
    axvb.plot(T, Z_BOT.imag, color=TEAL, lw=1.6)
    for s in SPIKES_BOT:
        axvb.plot([s, s], [1.0, 2.6], color=ORANGE, lw=2.0)
    axvb.text(60, 2.85, "self-sustained spikes, ~20.3 apart \u2014 no input",
              color=ORANGE, fontsize=10.5, ha="center")
    axvb.set_xlim(0, 120); axvb.set_ylim(-2.1, 3.15)
    axvb.set_xlabel("t", color=INK, fontsize=12)
    axvb.set_ylabel("y", color=INK, fontsize=12)

    fig.text(0.52, 0.02, "b = 0 is the boundary between the rows: perfect "
             "circles, no growth, no decay (the Hopf point).",
             color=MUT, fontsize=10.5, ha="center")

    png = OUT / "lex-812-raf.png"
    fig.savefig(png, facecolor=BG)
    plt.close(fig)
    print("wrote", png)
    return png


# ============================ live explorer ============================

DT_GUI = 0.02          # integration substep
FRAME_DT = 0.3         # model time advanced per animation frame
WINDOW = 120.0         # scrolling trace window (model time units)
PLANE_HOME = ((-1.6, 2.2), (-1.7, 1.35))   # (xlim, ylim) at start/Clear


class Explorer:
    """One live resonate-and-fire system: sliders for b, w and the pulse
    amplitude; buttons for pulse, kick, pause, clear and b presets."""

    def __init__(self, fig):
        import matplotlib.pyplot as plt
        from matplotlib.widgets import Slider, Button
        self.plt = plt
        self.fig = fig
        fig.patch.set_facecolor(BG)
        self.z = 0.0 + 0.0j
        self.t = 0.0
        self.below = True
        self.pulse_on = False
        self.kick_until = -1.0
        self.paused = False
        self.spikes = []            # spike times (trace window)
        self.n_spikes = 0
        self.trail_x, self.trail_y = [0.0], [0.0]
        self.jump_x, self.jump_y = [], []
        self.hist_t, self.hist_y = [0.0], [0.0]
        self.xlim, self.ylim = [list(PLANE_HOME[0]), list(PLANE_HOME[1])]

        def style(ax):
            ax.set_facecolor(BG)
            for s in ax.spines.values():
                s.set_color(GRID)
            ax.tick_params(colors=MUT, labelsize=10)
            ax.grid(True, color=GRID, lw=0.5, alpha=0.55)

        fig.text(0.055, 0.955, "Resonate-and-fire explorer (\u00a78.1.2) "
                 "\u2014 one live system: drag b through zero",
                 color=INK, fontsize=14.5)
        self.readout = fig.text(0.055, 0.925, "", color=SKY, fontsize=11)

        # ---- phase plane ----
        self.axp = fig.add_axes([0.055, 0.315, 0.415, 0.56]); style(self.axp)
        self.axp.axhline(1.0, color=RED, ls="--", lw=1.2)
        self.axp.text(0.99, 1.04, "threshold  y = 1", color=RED, fontsize=10,
                      ha="right", transform=self.axp.get_yaxis_transform())
        self.axp.plot([0], [1], "s", ms=8, color=PUR)
        self.axp.text(0.06, 1.06, "$z_{reset}$ = i", color=PUR, fontsize=10.5)
        self.jump_line, = self.axp.plot([], [], color=ORANGE, ls="--", lw=1.4)
        self.trail_line, = self.axp.plot([], [], color=SKY, lw=1.6)
        self.focus_dot, = self.axp.plot([0], [0], "o", ms=9, color=TEAL)
        self.head, = self.axp.plot([0], [0], "o", ms=10, color="#BFE6FF",
                                   mec=BLUE, mew=1.5)
        self.axp.set_xlim(*self.xlim); self.axp.set_ylim(*self.ylim)
        self.axp.set_xlabel("x  (current-like)", color=INK, fontsize=11.5)
        self.axp.set_ylabel("y  (voltage-like)", color=INK, fontsize=11.5)
        self.axp.set_title("the phase plane", color=INK, fontsize=12.5,
                           loc="left")

        # ---- scrolling trace ----
        self.axt = fig.add_axes([0.525, 0.315, 0.45, 0.56]); style(self.axt)
        self.axt.axhline(1.0, color=RED, ls="--", lw=1.1)
        self.axt.text(0.99, 1.05, "threshold y = 1", color=RED, fontsize=10,
                      ha="right", transform=self.axt.get_yaxis_transform())
        self.spike_line, = self.axt.plot([], [], color=ORANGE, lw=2.0)
        self.trace_line, = self.axt.plot([], [], color=SKY, lw=1.6)
        self.trace_head, = self.axt.plot([0], [0], "o", ms=8, color="#BFE6FF",
                                         mec=BLUE, mew=1.4)
        self.axt.set_xlim(0, WINDOW); self.axt.set_ylim(-2.2, 3.0)
        self.axt.set_xlabel("t", color=INK, fontsize=12)
        self.axt.set_ylabel("y", color=INK, fontsize=12)
        self.axt.set_title("the voltage-like variable, scrolling",
                           color=INK, fontsize=12.5, loc="left")

        # ---- sliders ----
        def slider(rect, label, lo, hi, val, fmt):
            a = fig.add_axes(rect); a.set_facecolor(PANEL)
            s = Slider(a, label, lo, hi, valinit=val, valfmt=fmt,
                       color=PANEL_HI)
            s.label.set_color(INK); s.valtext.set_color(INK)
            return s
        self.s_b = slider([0.115, 0.205, 0.32, 0.028], "b", -0.15, 0.15,
                          -0.05, "%+.2f")
        self.s_w = slider([0.115, 0.150, 0.32, 0.028], "\u03c9", 0.05, 0.60,
                          OMEGA_BOOK, "%.2f")
        self.s_I = slider([0.115, 0.095, 0.32, 0.028], "pulse I", 0.0, 0.30,
                          0.10, "%.2f")

        # ---- buttons ----
        def button(rect, label, fn):
            a = fig.add_axes(rect)
            b = Button(a, label, color=PANEL, hovercolor=PANEL_HI)
            b.label.set_color(INK)
            b.on_clicked(fn)
            return b
        self.b_stable = button([0.525, 0.205, 0.105, 0.045], "Stable",
                               lambda e: self.s_b.set_val(-0.05))
        self.b_bound = button([0.640, 0.205, 0.105, 0.045], "Boundary",
                              lambda e: self.s_b.set_val(0.0))
        self.b_unstable = button([0.755, 0.205, 0.105, 0.045], "Unstable",
                                 lambda e: self.s_b.set_val(0.05))
        self.b_pulse = button([0.525, 0.145, 0.105, 0.045], "Pulse: off",
                              lambda e: self.toggle_pulse())
        self.b_kick = button([0.640, 0.145, 0.105, 0.045], "Kick",
                             lambda e: self.kick())
        self.b_pause = button([0.755, 0.145, 0.105, 0.045], "Pause",
                              lambda e: self.toggle_pause())
        self.b_clear = button([0.870, 0.145, 0.105, 0.045], "Clear",
                              lambda e: self.clear())
        fig.text(0.525, 0.095, "presets set b; the pulse is held while on; "
                 "Kick = I 1.6 for 2 time units", color=MUT, fontsize=10)

    # ---- controls ----
    def toggle_pulse(self):
        self.pulse_on = not self.pulse_on
        self.b_pulse.label.set_text("Pulse: on" if self.pulse_on
                                    else "Pulse: off")

    def kick(self):
        self.kick_until = self.t + 2.0

    def toggle_pause(self):
        self.paused = not self.paused
        self.b_pause.label.set_text("Resume" if self.paused else "Pause")

    def clear(self):
        self.z = 0.0 + 0.0j; self.t = 0.0; self.below = True
        self.spikes = []; self.n_spikes = 0
        self.trail_x, self.trail_y = [0.0], [0.0]
        self.jump_x, self.jump_y = [], []
        self.hist_t, self.hist_y = [0.0], [0.0]
        self.xlim, self.ylim = [list(PLANE_HOME[0]), list(PLANE_HOME[1])]
        self.axp.set_xlim(*self.xlim); self.axp.set_ylim(*self.ylim)

    def current_input(self):
        if self.t < self.kick_until:
            return 1.6
        return float(self.s_I.val) if self.pulse_on else 0.0

    # ---- simulation ----
    def advance(self, frame_dt=FRAME_DT):
        if self.paused:
            return
        b = float(self.s_b.val); w = float(self.s_w.val)
        steps = max(1, int(round(frame_dt / DT_GUI)))
        for _ in range(steps):
            I = self.current_input()
            self.z = self.z + DT_GUI * ((b + 1j * w) * self.z + I)
            self.t += DT_GUI
            if self.z.imag >= 1.0 and self.below:
                cx = float(self.z.real)
                self.jump_x += [cx, 0.0, np.nan]
                self.jump_y += [1.0, 1.0, np.nan]
                self.trail_x.append(np.nan); self.trail_y.append(np.nan)
                self.spikes.append(self.t); self.n_spikes += 1
                self.z = 1j
                self.below = False
            elif self.z.imag < 1.0:
                self.below = True
            self.trail_x.append(float(self.z.real))
            self.trail_y.append(float(self.z.imag))
            self.hist_t.append(self.t); self.hist_y.append(float(self.z.imag))
        # trim history to the window (plus a margin)
        cut = self.t - WINDOW - 5.0
        while len(self.hist_t) > 2 and self.hist_t[1] < cut:
            self.hist_t.pop(0); self.hist_y.pop(0)
        self.spikes = [s for s in self.spikes if s > self.t - WINDOW]
        if len(self.trail_x) > 40000:
            del self.trail_x[:10000]; del self.trail_y[:10000]
        # expand-only plane limits
        grew = False
        for vals, lim in ((self.trail_x[-steps:], self.xlim),
                          (self.trail_y[-steps:], self.ylim)):
            lo, hi = min(vals), max(vals)
            if lo < lim[0]: lim[0] = lo - 0.15; grew = True
            if hi > lim[1]: lim[1] = hi + 0.15; grew = True
        if grew:
            self.axp.set_xlim(*self.xlim); self.axp.set_ylim(*self.ylim)

    # ---- drawing ----
    def draw(self):
        b = float(self.s_b.val); w = float(self.s_w.val)
        I = self.current_input()
        self.trail_line.set_data(self.trail_x, self.trail_y)
        self.jump_line.set_data(self.jump_x, self.jump_y)
        self.head.set_data([self.z.real], [self.z.imag])
        if I != 0.0:
            f = -I / (b + 1j * w)
            self.focus_dot.set_data([f.real], [f.imag])
            self.focus_dot.set_markerfacecolor(BG)
            self.focus_dot.set_markeredgecolor(PUR)
            self.focus_dot.set_markeredgewidth(1.8)
            focus_txt = f"focus at ({f.real:+.2f}, {f.imag:+.2f})"
        else:
            self.focus_dot.set_data([0.0], [0.0])
            self.focus_dot.set_markerfacecolor(TEAL)
            self.focus_dot.set_markeredgecolor(TEAL)
            focus_txt = "focus at the origin"
        t0 = max(0.0, self.t - WINDOW)
        self.trace_line.set_data(self.hist_t, self.hist_y)
        sx, sy = [], []
        for s in self.spikes:
            sx += [s, s, np.nan]; sy += [1.0, 2.6, np.nan]
        self.spike_line.set_data(sx, sy)
        self.trace_head.set_data([self.t], [self.z.imag])
        self.axt.set_xlim(t0, t0 + WINDOW)
        regime = ("stable focus" if b < -0.001 else
                  "boundary (b = 0)" if abs(b) <= 0.001 else
                  "unstable focus")
        self.readout.set_text(
            f"t = {self.t:6.1f} \u00b7 b = {b:+.2f} \u2192 {regime} \u00b7 "
            f"I = {I:.2f} \u00b7 {focus_txt} \u00b7 spikes: {self.n_spikes}")
        return []

    def update(self, _frame):
        self.advance()
        return self.draw()


def run_explorer():
    import matplotlib.pyplot as plt
    from matplotlib.animation import FuncAnimation
    fig = plt.figure(figsize=(13.33, 8.2), dpi=120)
    exp = Explorer(fig)
    exp.draw()
    anim = FuncAnimation(fig, exp.update, interval=33, cache_frame_data=False)
    plt.show()
    return anim


def main(argv):
    image_only = "--image" in argv
    if image_only:
        matplotlib.use("Agg")
    else:
        for backend in ("TkAgg", "QtAgg"):
            try:
                matplotlib.use(backend)
                break
            except Exception:
                continue
    build_static_png()
    if image_only:
        return
    print("opening the explorer window (close it to exit) \u2026")
    run_explorer()


if __name__ == "__main__":
    main(sys.argv[1:])
