#!/usr/bin/env python3
"""Izhikevich lexicon figure 8.1.1 — integrate-and-fire, with an animated
HTML companion.

The picture (output/lex-811-iaf.png): one variable, so the flow lives on
a line. Left, the portrait: the neuron's own rule with no input (blue,
rest -70) and the same rule under each pulse (purple dashed = weak,
+1.4 mV/ms lift, rest would be -56; purple solid = strong, +2.6 mV/ms
lift, rest would be -44 — past the -50 threshold, hence the train). The
reset is drawn as a jump arrow, the substitute for the return path a
second variable would provide. Right, the input I(t) on its own strip
(weak 1.4 nA, strong 2.6 nA; R = 10 MOhm, so 1 nA lifts the target by
10 mV; tau = 10 ms), aligned with the V(t) trace it produces.

The animation (output/lex-811-iaf.html): a standalone page that embeds
the exact PNG and runs orbs over it — a bright blue orb rides the V(t)
waveform, a bright orange orb rides the I(t) step line, and on the
portrait one orb per rule line tracks the current V (the rule in force
is bright, the others dim). At each reset the portrait orbs dim out and
the orange jump arc flashes: during the jump, no slope is in use.

Needs numpy and matplotlib. Writes both files into an output/ folder
beside this script, created if missing.
"""
import base64
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from matplotlib import gridspec

OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)

BG = "#1E1E1E"; INK = "#D4D4D4"; MUT = "#9A9A9A"; GRID = "#3A3A3A"
BLUE = "#569CD6"; TEAL = "#4EC9B0"; PUR = "#C586C0"; PURW = "#9E7BB5"
ORANGE = "#E8A33D"; RED = "#F44747"; SKY = "#9CDCFE"

Eleak, Ethr, EK, tau = -70.0, -50.0, -76.0, 10.0
R_MOHM = 10.0            # 1 nA through 10 MOhm = 10 mV of drive
DRIVE_W, DRIVE_S = 14.0, 26.0        # mV of drive (I*R)
I_W, I_S = DRIVE_W / R_MOHM, DRIVE_S / R_MOHM   # 1.4 nA, 2.6 nA


def drive_mV(t):
    if 20 <= t < 45:
        return DRIVE_W
    if 70 <= t < 150:
        return DRIVE_S
    return 0.0


# ---- simulate ----
dt = 0.02
T = np.arange(0, 180, dt)
V = np.empty_like(T); v = Eleak; spikes = []
for i, t in enumerate(T):
    if v >= Ethr:
        spikes.append(t); v = EK
    V[i] = v
    v += dt * (Eleak - v + drive_mV(t)) / tau

fig = plt.figure(figsize=(13.33, 7.5), dpi=150)
fig.patch.set_facecolor(BG)
gs = gridspec.GridSpec(2, 2, width_ratios=[1.0, 1.35],
                       height_ratios=[1.0, 2.6], hspace=0.12,
                       wspace=0.22,
                       left=0.055, right=0.985, top=0.90, bottom=0.155)

def style(ax):
    ax.set_facecolor(BG)
    for s in ax.spines.values():
        s.set_color(GRID)
    ax.tick_params(colors=MUT, labelsize=10.5)
    ax.grid(True, color=GRID, lw=0.5, alpha=0.55)

fig.suptitle("Integrate-and-fire (\u00a78.1.1) \u2014 one variable: the flow "
             "lives on a line, the spike's return is a jump",
             color=INK, fontsize=15.5, x=0.52)

# ================= portrait =================
ax = fig.add_subplot(gs[:, 0]); style(ax)
Vv = np.linspace(-84, -38, 200)
ax.axhline(0, color=MUT, lw=1.0)
ln_s, = ax.plot(Vv, (Eleak - Vv + DRIVE_S) / tau, color=PUR, lw=2.2,
                label="strong pulse on (+2.6 mV/ms lift): rest would be \u221244")
ln_w, = ax.plot(Vv, (Eleak - Vv + DRIVE_W) / tau, color=PURW, lw=1.8,
                ls="--",
                label="weak pulse on (+1.4 mV/ms lift): rest would be \u221256")
ln_0, = ax.plot(Vv, (Eleak - Vv) / tau, color=BLUE, lw=2.4,
                label="no input (I = 0): rest \u221270")
ax.plot([Eleak], [0], "o", ms=9, color=TEAL)
ax.plot([-56], [0], "o", ms=8, mfc=BG, mec=PURW, mew=1.8)
ax.plot([-44], [0], "o", ms=8, mfc=BG, mec=PUR, mew=1.8)
ax.text(-56, -0.55, "\u221256", color=PURW, fontsize=10, ha="center")
ax.text(-44, -0.55, "\u221244", color=PUR, fontsize=10, ha="center")
ax.annotate("stable rest\n$E_{leak}$ = \u221270", (Eleak, 0),
            xytext=(-82.5, -1.78), color=TEAL, fontsize=11,
            arrowprops=dict(arrowstyle="->", color=TEAL, lw=1.1))
ax.annotate("", xy=(-79.5, (Eleak + 79.5) / tau),
            xytext=(-82.5, (Eleak + 82.5) / tau),
            arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.8))
ax.annotate("", xy=(-57.5, (Eleak + 57.5) / tau),
            xytext=(-54.5, (Eleak + 54.5) / tau),
            arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.8))
ax.axvline(Ethr, color=RED, ls="--", lw=1.2)
ax.text(Ethr + 0.7, 3.95, "fire at\n$E_{thresh}$ = \u221250", color=RED,
        fontsize=10.5, va="top")
ax.axvline(EK, color=MUT, ls="--", lw=1.2)
ax.text(EK - 0.7, 3.95, "reset\n$E_K$ = \u221276", color=MUT, fontsize=10.5,
        va="top", ha="right")
ax.annotate("", xy=(EK + 0.4, 3.30), xytext=(Ethr - 0.4, 3.30),
            arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.8,
                            connectionstyle="arc3,rad=0.25"))
ax.text(-63, 4.28, "fire \u2192 reset: a jump, not a flow", color=ORANGE,
        fontsize=11, ha="center")
ax.text(-40.5, -1.62, "slope = \u22121/\u03c4\n(the leak is ohmic,\nso the rule is a\nstraight line)",
        color=MUT, fontsize=9.5, ha="right")
ax.set_xlim(-84, -38); ax.set_ylim(-2.1, 4.6)
ax.set_xlabel("V (mV)", color=INK, fontsize=12)
ax.set_ylabel("V\u0307 (mV/ms) \u2014 speed of V", color=INK, fontsize=12)
ax.set_title("the portrait: one variable, so no loop is possible",
             color=INK, fontsize=12.5, loc="left")
ax.legend(handles=[ln_0, ln_w, ln_s], loc="upper center",
          bbox_to_anchor=(0.5, -0.075), fontsize=9.6, facecolor=BG,
          edgecolor=GRID, labelcolor=INK, framealpha=1.0)

# ================= I(t) strip =================
axi = fig.add_subplot(gs[0, 1]); style(axi)
for (a, b) in [(20, 45), (70, 150)]:
    axi.axvspan(a, b, color="#FFFFFF", alpha=0.05)
tt = np.array([0, 20, 20, 45, 45, 70, 70, 150, 150, 180])
ii = np.array([0, 0, I_W, I_W, 0, 0, I_S, I_S, 0, 0])
axi.plot(tt, ii, color=ORANGE, lw=2.2)
axi.text(32.5, I_W + 0.22, f"weak pulse  {I_W:.1f} nA", color=ORANGE,
         fontsize=10.5, ha="center")
axi.text(110, I_S + 0.22, f"strong pulse  {I_S:.1f} nA", color=ORANGE,
         fontsize=10.5, ha="center")
axi.set_xlim(0, 180); axi.set_ylim(-0.35, 3.4)
axi.set_ylabel("I (nA)", color=INK, fontsize=11.5)
axi.set_xticklabels([])
axi.set_title("the input \u2014 when it is on, and how much it supplies",
              color=INK, fontsize=12.5, loc="left")

# ================= V(t) =================
axv = fig.add_subplot(gs[1, 1]); style(axv)
for (a, b) in [(20, 45), (70, 150)]:
    axv.axvspan(a, b, color="#FFFFFF", alpha=0.05)
axv.axhline(Ethr, color=RED, ls="--", lw=1.1)
axv.axhline(Eleak, color=TEAL, ls="--", lw=1.1)
axv.axhline(EK, color=MUT, ls="--", lw=1.1)
axv.text(178, Ethr + 2.5, "threshold \u221250", color=RED, fontsize=10,
         ha="right")
axv.text(178, Eleak + 2.5, "rest \u221270", color=TEAL, fontsize=10,
         ha="right")
axv.text(178, EK + 2.5, "reset \u221276", color=MUT, fontsize=10, ha="right")
axv.plot([20, 45], [-56, -56], color=ORANGE, ls=":", lw=1.4)
axv.text(32.5, -52.5, "weak target \u221256", color=ORANGE, fontsize=9.8,
         ha="center")
axv.plot([70, 150], [-44, -44], color=ORANGE, ls=":", lw=1.4)
axv.text(110, -40.5, "strong target \u221244 \u2014 never reached: "
         "threshold intercepts at \u221250", color=ORANGE, fontsize=9.8,
         ha="center")
axv.plot(T, V, color=SKY, lw=1.7)
for s in spikes:
    axv.plot([s, s], [Ethr, 28], color=ORANGE, lw=2.0)
axv.set_xlim(0, 180); axv.set_ylim(-84, 36)
axv.set_xlabel("t (ms)", color=INK, fontsize=12)
axv.set_ylabel("V (mV)", color=INK, fontsize=12)

PNG = OUT / "lex-811-iaf.png"
fig.savefig(PNG, facecolor=BG)
print("wrote", PNG, "| spikes at:", [round(s, 1) for s in spikes])


# ================= animation data =================
fig.canvas.draw()
img = mpimg.imread(PNG)
HPX, WPX = img.shape[0], img.shape[1]


def panel(a):
    p = a.get_position()
    return {"x0": p.x0 * WPX, "y0": (1 - p.y1) * HPX,
            "w": p.width * WPX, "h": p.height * HPX,
            "xl0": a.get_xlim()[0], "xl1": a.get_xlim()[1],
            "yl0": a.get_ylim()[0], "yl1": a.get_ylim()[1]}


PANELS = {"portrait": panel(ax), "strip": panel(axi), "trace": panel(axv)}
PP = PANELS["portrait"]


def pmap(p, x, y):
    return [p["x0"] + (x - p["xl0"]) / (p["xl1"] - p["xl0"]) * p["w"],
            p["y0"] + (p["yl1"] - y) / (p["yl1"] - p["yl0"]) * p["h"]]


# the reset jump arc, in portrait data coords (matches the drawn arrow)
ARC = {"a": pmap(PP, Ethr - 0.4, 3.30), "b": pmap(PP, EK + 0.4, 3.30),
       "c": pmap(PP, -63.0, 4.14)}

# trajectory resampled at 0.1 ms
step = 5
Ts = T[::step]
Vs = np.round(V[::step], 2)
Is = np.array([drive_mV(float(t)) / R_MOHM for t in Ts])

DATA = {"W": WPX, "H": HPX, "panels": PANELS, "arc": ARC,
        "dt": 0.1, "V": Vs.tolist(), "I": Is.tolist(),
        "resets": [round(float(s), 1) for s in spikes],
        "eleak": Eleak, "tau": tau, "drives": [0.0, DRIVE_W, DRIVE_S]}

HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Integrate-and-fire (&sect;8.1.1) &mdash; animated</title>
<style>
  body { background:#111214; color:#D4D4D4; font-family: system-ui, sans-serif;
         margin:0; }
  .wrap { max-width:1440px; margin:0 auto; padding:18px 16px 26px; }
  h1 { font-size:20px; font-weight:600; margin:0 0 4px; }
  p.cap { color:#9A9A9A; font-size:13.5px; margin:0 0 12px; line-height:1.5; }
  .figwrap { position:relative; }
  .figwrap img { display:block; width:100%; }
  .figwrap svg { position:absolute; inset:0; width:100%; height:100%; }
  .controls { display:flex; align-items:center; gap:16px; margin-top:12px;
              flex-wrap:wrap; }
  button { background:#2D2D30; color:#D4D4D4; border:1px solid #3A3A3A;
           padding:6px 16px; border-radius:6px; cursor:pointer; font-size:14px; }
  button:hover { background:#3A3A3D; }
  input[type=range] { accent-color:#E8A33D; }
  .readout { font-size:14px; color:#9CDCFE; min-width:230px; }
  .bar { height:4px; background:#2D2D30; margin-top:12px; border-radius:2px; }
  .fill { height:100%; background:#569CD6; width:0%; border-radius:2px; }
  label { font-size:13px; color:#9A9A9A; }
</style>
</head>
<body>
<div class="wrap">
  <h1>Integrate-and-fire (&sect;8.1.1) &mdash; animated</h1>
  <p class="cap">The bright blue orb rides the membrane potential V(t); the
  orange orb rides the pulse current I(t). On the portrait, one orb per rule
  line tracks the current V &mdash; the rule in force is bright, the others
  dim. At each reset the portrait orbs dim out and the orange jump arc
  flashes: during the jump, no slope is in use. One full pass is 180 ms of
  model time in about 18 s.</p>
  <div class="figwrap">
    <img src="__IMG_B64__" alt="Integrate-and-fire figure">
    <svg id="ov" preserveAspectRatio="none">
      <path id="arcHalo" fill="none" stroke="#E8A33D" stroke-width="13"
            stroke-linecap="round" opacity="0"/>
      <path id="arc" fill="none" stroke="#FFC46B" stroke-width="5"
            stroke-linecap="round" opacity="0"/>
      <circle id="h0" fill="#569CD6" opacity="0"/>
      <circle id="hW" fill="#9E7BB5" opacity="0"/>
      <circle id="hS" fill="#C586C0" opacity="0"/>
      <circle id="o0" fill="#9CDCFE"/>
      <circle id="oW" fill="#C9A6DD"/>
      <circle id="oS" fill="#E3B8E8"/>
      <circle id="hI" fill="#E8A33D" opacity="0"/>
      <circle id="oI" fill="#FFC46B"/>
      <circle id="hV" fill="#569CD6" opacity="0"/>
      <circle id="oV" fill="#BFE6FF"/>
    </svg>
  </div>
  <div class="bar"><div class="fill" id="fill"></div></div>
  <div class="controls">
    <button id="btn">&#10073;&#10073; Pause</button>
    <label>speed <input type="range" id="spd" min="0.25" max="3" step="0.25"
           value="1"> <span id="spdv">1&times;</span></label>
    <span class="readout" id="readout"></span>
  </div>
</div>
<script>
const D = __DATA_JSON__;
const svg = document.getElementById('ov');
svg.setAttribute('viewBox', '0 0 ' + D.W + ' ' + D.H);
const $ = id => document.getElementById(id);
const arc = $('arc'), arcHalo = $('arcHalo');
arc.setAttribute('d', 'M ' + D.arc.a[0] + ' ' + D.arc.a[1] +
  ' Q ' + D.arc.c[0] + ' ' + D.arc.c[1] + ' ' + D.arc.b[0] + ' ' + D.arc.b[1]);
arcHalo.setAttribute('d', arc.getAttribute('d'));

function mx(p, x) { return p.x0 + (x - p.xl0) / (p.xl1 - p.xl0) * p.w; }
function my(p, y) { return p.y0 + (p.yl1 - y) / (p.yl1 - p.yl0) * p.h; }
function setOrb(o, h, x, y, r, op) {
  o.setAttribute('cx', x); o.setAttribute('cy', y);
  o.setAttribute('r', r); o.setAttribute('opacity', op);
  h.setAttribute('cx', x); h.setAttribute('cy', y);
  h.setAttribute('r', r * 2.2); h.setAttribute('opacity', op * 0.30);
}

const SIM_MS = 180, REAL_MS = 18000, HOLD_MS = 1300;
let playing = true, speed = 1, simT = 0, hold = 0, last = null;
let flashStart = -1e9, prevT = 0;

$('btn').onclick = () => {
  playing = !playing;
  $('btn').innerHTML = playing ? '&#10073;&#10073; Pause' : '&#9654; Play';
};
$('spd').oninput = e => {
  speed = parseFloat(e.target.value);
  $('spdv').innerHTML = speed + '&times;';
};

function frame(now) {
  if (last === null) last = now;
  const dtReal = now - last; last = now;
  if (playing) {
    if (hold > 0) {
      hold -= dtReal;
      if (hold <= 0) { simT = 0; prevT = 0; }
    } else {
      prevT = simT;
      simT += dtReal * speed * SIM_MS / REAL_MS;
      for (const r of D.resets)
        if (prevT < r && simT >= r) flashStart = now;
      if (simT >= SIM_MS) { simT = SIM_MS; hold = HOLD_MS; }
    }
  }
  const n = D.V.length;
  const f = Math.min(simT / D.dt, n - 1.001);
  const i0 = Math.floor(f), fr = f - i0;
  const Vc = D.V[i0] + (D.V[Math.min(i0 + 1, n - 1)] - D.V[i0]) * fr;
  const Ic = D.I[Math.min(i0, n - 1)];
  const P = D.panels.portrait, S = D.panels.strip, R = D.panels.trace;

  setOrb($('oV'), $('hV'), mx(R, simT), my(R, Vc), 9, 1);
  setOrb($('oI'), $('hI'), mx(S, simT), my(S, Ic), 8, 1);

  const active = Ic < 0.1 ? 0 : (Ic < 2 ? 1 : 2);
  const flash = Math.max(0, 1 - (now - flashStart) / 420);
  const dim = flash > 0 ? 0.15 : 1;
  arc.setAttribute('opacity', flash * 0.95);
  arcHalo.setAttribute('opacity', flash * 0.35);
  const orbs = [[$('o0'), $('h0'), 0], [$('oW'), $('hW'), 1],
                [$('oS'), $('hS'), 2]];
  for (const [o, h, k] of orbs) {
    const y = (D.eleak - Vc + D.drives[k]) / D.tau;
    const on = (k === active);
    setOrb(o, h, mx(P, Vc), my(P, y), on ? 10 : 5.5,
           (on ? 1 : 0.30) * dim);
  }
  $('fill').style.width = (simT / SIM_MS * 100) + '%';
  const state = Ic < 0.1 ? 'no input' : (Ic < 2 ? 'weak pulse' : 'strong pulse');
  $('readout').textContent = 't = ' + simT.toFixed(0) + ' ms \u00b7 ' + state +
    (flash > 0 ? ' \u00b7 reset!' : '');
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
</script>
</body>
</html>
"""

html = HTML.replace("__IMG_B64__",
                    "data:image/png;base64," +
                    base64.b64encode(PNG.read_bytes()).decode())
html = html.replace("__DATA_JSON__", json.dumps(DATA))
HTML_OUT = OUT / "lex-811-iaf.html"
HTML_OUT.write_text(html)
print("wrote", HTML_OUT, f"({HTML_OUT.stat().st_size/1024:.0f} KiB)")
