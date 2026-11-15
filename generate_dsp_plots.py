#!/usr/bin/env python3
"""
generate_dsp_plots.py  --  ALII (Ambient Light Intensity Indicator), Rev B
=========================================================================
Makes the four verification figures for the report. Every model below uses the
exact Rev B component values and the exact integer arithmetic of the hardware.

  fig1_filter_bode       2nd-order Sallen-Key vs 3rd-order (RC + buffer + Sallen-Key)
  fig2_log_adc           log-spaced flash ADC with 50 mV hysteresis vs a linear ladder
  fig3_average_compare   256-sample cascaded CIC vs 64-sample block average vs
                         1st-order IIR "steady-state Kalman" (K = 1/8)
  fig4_stability_hold    Feature 3 waveforms: transient rejection, DP LED, latching

Usage:   python generate_dsp_plots.py            (writes ./figures/*.pdf and *.png)
Needs:   numpy, matplotlib   (no scipy)
"""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

OUT = Path(__file__).resolve().parent / "figures"
OUT.mkdir(exist_ok=True)

plt.rcParams.update({
    "font.size": 8.5, "axes.titlesize": 9, "axes.labelsize": 8.5, "legend.fontsize": 7.5,
    "xtick.labelsize": 7.5, "ytick.labelsize": 7.5, "axes.grid": True, "grid.alpha": 0.28,
    "grid.linewidth": 0.5, "axes.spines.top": False, "axes.spines.right": False,
    "lines.linewidth": 1.4, "savefig.bbox": "tight", "savefig.pad_inches": 0.04,
})
C_OURS, C_BLOCK, C_IIR, C_REF, C_IN = "#1f63b4", "#d9822b", "#7a4bb0", "#222222", "#9a9a9a"


def save(fig, name):
    for ext in ("pdf", "png"):
        fig.savefig(OUT / f"{name}.{ext}", dpi=300)
    plt.close(fig)
    print(f"  wrote figures/{name}.pdf / .png")


# =============================================================================
# Figure 1: anti-aliasing filter
# =============================================================================
def fig1_filter():
    R_PRE, C_PRE = 10e3, 1e-6            # passive RC pre-filter (buffered by U1B)
    R_SK, C_SK = 10e3, 10e-6             # unity-gain Sallen-Key, equal parts -> Q = 0.5
    w1 = 1 / (R_PRE * C_PRE)
    wc = 1 / (R_SK * C_SK)
    f = np.logspace(-2, 3, 4000)
    s = 2j * np.pi * f
    H2 = wc**2 / (s**2 + 2 * wc * s + wc**2)           # (Q = 0.5 -> s^2 + (wc/Q)s + wc^2)
    H3 = H2 / (1 + s / w1)
    db = lambda H: 20 * np.log10(np.abs(H))
    ph = lambda H: np.degrees(np.unwrap(np.angle(H)))

    fig, (a, b) = plt.subplots(2, 1, figsize=(7.0, 5.0), sharex=True, gridspec_kw={"height_ratios": [2.2, 1]})
    a.axvspan(0.01, 0.5, color="#2a9d5a", alpha=0.08)
    a.text(0.013, -50, "real light changes\n(clouds, dusk, people)", color="#2a7d4a", fontsize=7, va="bottom")
    a.axvspan(45, 110, color="#c0392b", alpha=0.06)
    a.semilogx(f, db(H2), color=C_BLOCK, ls="--", label=r"2nd-order Sallen-Key only ($f_c$ = 1.59 Hz, $-40$ dB/dec)")
    a.semilogx(f, db(H3), color=C_OURS, label=r"Rev B: RC (15.9 Hz) + buffer + Sallen-Key ($-60$ dB/dec)")
    a.axhline(-3, color="k", lw=0.6, ls=":")
    f3db = f[np.argmin(np.abs(db(H3) + 3))]
    a.annotate(f"$-3$ dB at {f3db:.2f} Hz", xy=(f3db, -3), xytext=(0.03, -22), fontsize=7,
               arrowprops=dict(arrowstyle="->", lw=0.6))
    for fx, lab in ((50, "50 Hz mains"), (100, "100 Hz lamp flicker")):
        i = np.argmin(np.abs(f - fx))
        a.plot([fx, fx], [db(H2)[i], db(H3)[i]], color="k", lw=0.6)
        a.plot(fx, db(H2)[i], "o", ms=3.5, color=C_BLOCK)
        a.plot(fx, db(H3)[i], "o", ms=3.5, color=C_OURS)
        a.annotate(f"{lab}\n2nd: {db(H2)[i]:.1f} dB\n3rd: {db(H3)[i]:.1f} dB", xy=(fx, db(H3)[i]),
                   xytext=(fx * (0.13 if fx == 50 else 1.6), db(H3)[i] + (6 if fx == 50 else 22)), fontsize=7,
                   arrowprops=dict(arrowstyle="->", lw=0.6))
    a.set_ylim(-120, 8); a.set_ylabel("Magnitude (dB)")
    a.set_title("Fig. 1  Anti-aliasing filter: 50 Hz / 100 Hz flicker rejection")
    a.legend(loc="lower left", bbox_to_anchor=(0.0, 0.08))
    b.semilogx(f, ph(H2), color=C_BLOCK, ls="--")
    b.semilogx(f, ph(H3), color=C_OURS)
    b.set_ylabel("Phase (deg)"); b.set_xlabel("Frequency (Hz)"); b.set_yticks([0, -90, -180, -270])
    b.set_xlim(0.01, 1000)
    # group delay at DC = sum of time constants -> how much the filter delays a light change
    gd = 2 / wc + 1 / w1
    b.text(0.012, -250, f"DC group delay = {gd * 1e3:.0f} ms (negligible next to a 30 s hold)", fontsize=7)
    save(fig, "fig1_filter_bode")
    return {"att50_2nd": db(H2)[np.argmin(np.abs(f - 50))], "att50_3rd": db(H3)[np.argmin(np.abs(f - 50))],
            "att100_3rd": db(H3)[np.argmin(np.abs(f - 100))], "f3db": f3db}


# =============================================================================
# Figure 2: logarithmic flash ADC with hysteresis
# =============================================================================
LADDER = [560, 220, 330, 560, 820, 1500, 2200, 3900]          # GND -> +5 V (R211..R218)
VTH_LOG = np.cumsum(LADDER)[:-1] * 5.0 / sum(LADDER)         # 0.28 ... 3.07 V
VTH_LIN = np.arange(1, 8) * 5.0 / 8                          # old equal 8 x 1k ladder: 0.625 ... 4.375 V
V_SAT = 3.5                                                  # LM358 output ceiling on a 5 V supply
HYS_GAIN, HYS_DROP = 1.01, 0.05                              # Rin = 10k, Rf = 1M, Vout_high = 5 V


def adc_hyst(v, vth):
    """Comparator bank with positive feedback; returns the level sequence for a sampled input."""
    state = np.zeros(len(vth), dtype=bool)
    out = np.empty(len(v), dtype=int)
    for n, x in enumerate(v):
        on = x > HYS_GAIN * vth
        off = x < HYS_GAIN * vth - HYS_DROP
        state = np.where(state, ~off, on)
        out[n] = state.sum()
    return out


def adc_plain(v, vth):
    return (v[:, None] > vth[None, :]).sum(axis=1)


def ldr_volts(lux, r10=15e3, gamma=0.7, r_div=1e3):
    """GL5528 power-law model R = R10 (lux/10)^-gamma (datasheet: R10 = 8..20 k, gamma ~ 0.7)."""
    r = r10 * (lux / 10.0) ** (-gamma)
    return np.minimum(5.0 * r_div / (r + r_div), V_SAT)


def fig2_adc():
    fig = plt.figure(figsize=(7.0, 6.2))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.15, 1], hspace=0.42, wspace=0.28)
    a, b, c = fig.add_subplot(gs[0, :]), fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[1, 1])

    # (a) transfer staircase, rising and falling sweep
    v_up = np.linspace(0, 3.6, 7201)
    v_dn = v_up[::-1]
    lvl_up = adc_hyst(v_up, VTH_LOG)
    lvl_dn = adc_hyst(np.concatenate([v_up, v_dn]), VTH_LOG)[len(v_up):]
    a.step(v_up, adc_plain(v_up, VTH_LIN), where="post", color=C_BLOCK, ls="--", label="linear ladder (equal 0.625 V steps)")
    a.step(v_up, lvl_up, where="post", color=C_OURS, label="Rev B log ladder, rising input")
    a.step(v_dn, lvl_dn, where="post", color="#4fa3e0", lw=1.0, label="Rev B log ladder, falling input")
    a.axvline(V_SAT, color="#c0392b", lw=0.9, ls=":")
    a.text(V_SAT + 0.02, 0.3, "LM358 output\nceiling 3.5 V", color="#c0392b", fontsize=7)
    a.annotate("levels 6 and 7 can never\nbe reached with a linear ladder", xy=(3.5, 5), xytext=(2.03, 6.35), fontsize=7,
               color=C_BLOCK, arrowprops=dict(arrowstyle="->", lw=0.6, color=C_BLOCK))
    for k, v in enumerate(VTH_LOG, 1):
        a.text(v, -0.62 - 0.32 * (k % 2), f"{v:.2f}", ha="center", fontsize=6.3, color=C_OURS)
    a.set_xlim(0, 3.6); a.set_ylim(-1.1, 7.6); a.set_yticks(range(8))
    a.set_xlabel(r"Filtered LDR voltage $V_{FILT}$ (V)   (blue numbers = $V_{TH1..7}$)"); a.set_ylabel("Displayed level")
    a.set_title("Fig. 2  Flash ADC: (a) transfer function, (b) light-level mapping, (c) chatter at a threshold")
    a.legend(loc="upper left")
    ins = a.inset_axes([0.60, 0.08, 0.22, 0.36])
    vz = np.linspace(1.18, 1.30, 1201)
    zu = adc_hyst(vz, VTH_LOG); zd = adc_hyst(np.concatenate([vz, vz[::-1]]), VTH_LOG)[len(vz):]
    ins.step(vz, zu, where="post", color=C_OURS); ins.step(vz[::-1], zd, where="post", color="#4fa3e0")
    ins.set_xlim(1.18, 1.30); ins.set_ylim(3.8, 5.2); ins.set_yticks([4, 5]); ins.tick_params(labelsize=6)
    ins.set_title("50 mV loop at VTH5", fontsize=6.5)
    lo, hi = HYS_GAIN * VTH_LOG[4] - HYS_DROP, HYS_GAIN * VTH_LOG[4]
    ins.annotate("", xy=(lo, 4.5), xytext=(hi, 4.5), arrowprops=dict(arrowstyle="<->", lw=0.6))
    ins.text((lo + hi) / 2, 4.6, f"{(hi - lo) * 1e3:.0f} mV", ha="center", fontsize=6)

    # (b) level versus illuminance (log axis)
    lux = np.logspace(-0.5, 4, 3000)
    vl = ldr_volts(lux)
    b.semilogx(lux, adc_plain(vl, VTH_LIN), color=C_BLOCK, ls="--", drawstyle="steps-post", label="linear ladder")
    b.semilogx(lux, adc_plain(vl, VTH_LOG), color=C_OURS, drawstyle="steps-post", label="Rev B log, R201 = 1k")
    b.semilogx(lux, adc_plain(ldr_volts(lux, r_div=10e3), VTH_LOG), color="#2a9d5a", ls="-.", drawstyle="steps-post", label="log, R201 = 10k (Rev A, saturates)")
    lux_at = [lux[np.argmax(adc_plain(vl, VTH_LOG) >= k)] for k in range(1, 8)]
    for lx in lux_at:
        b.axvline(lx, color=C_OURS, lw=0.4, alpha=0.4)
    b.set_xlabel("Illuminance (lux), GL5528 model"); b.set_ylabel("Displayed level"); b.set_yticks(range(8))
    b.set_title("(b) level vs light: 8 levels over 8-930 lux", fontsize=8)
    b.legend(loc="lower right", fontsize=6.5)
    ratios = np.array(lux_at[1:]) / np.array(lux_at[:-1])

    # (c) slow drift + 15 mV noise sitting on VTH4
    rng = np.random.default_rng(3)
    t = np.linspace(0, 20, 4001)
    v = VTH_LOG[3] * 1.01 + 0.012 * np.sin(2 * np.pi * t / 20) + rng.normal(0, 0.015, t.size)
    c.plot(t, adc_plain(v, VTH_LOG), color=C_BLOCK, lw=0.8, label="no hysteresis")
    c.plot(t, adc_hyst(v, VTH_LOG) + 0.04, color=C_OURS, lw=1.4, label="50 mV hysteresis")
    nflip_plain = int(np.abs(np.diff(adc_plain(v, VTH_LOG))).sum())
    nflip_h = int(np.abs(np.diff(adc_hyst(v, VTH_LOG))).sum())
    c.text(0.4, 4.55, f"changes in 20 s: {nflip_plain} without, {nflip_h} with hysteresis", fontsize=7)
    c.set_ylim(2.7, 4.8); c.set_yticks([3, 4]); c.set_xlabel("Time (s)"); c.set_ylabel("Level")
    c.set_title("(c) light sitting on a threshold (15 mV noise)", fontsize=8)
    c.legend(loc="lower right")
    save(fig, "fig2_log_adc")
    return {"vth": VTH_LOG, "lux_at": lux_at, "ratios": ratios, "flips": (nflip_plain, nflip_h)}


# =============================================================================
# Figure 3: Feature 4 averaging -- ours vs block average vs IIR "Kalman"
# =============================================================================
T_AVG = 300.0                 # s, pot at the 300 s mark
DT = T_AVG / 256              # CLK_A period (1.17 s)


def cic_hw(x):
    """Exact Rev B hardware: 16-sample blocks preloaded with +8 (first block after reset: 0),
    16-stage delay line, running sum preset to 8, display = S >> 4. Updates once per block."""
    nblk = len(x) // 16
    blocks = [(int(x[16 * j:16 * j + 16].sum()) + (8 if j else 0)) >> 4 for j in range(nblk)]
    disp = np.zeros(len(x), dtype=int)
    S, line = 8, [0] * 16
    for j, xb in enumerate(blocks):
        S += xb - line.pop()          # X_new - X_old
        line.insert(0, xb)
        disp[16 * j + 15:] = S >> 4   # new value from the 16th sample of block j onward
    return disp


def block64_hw(x):
    """64 samples spaced T/64 (every 4th tick), summed; display = round(sum/64) shown for the whole
    next window (one update every 300 s)."""
    disp = np.zeros(len(x), dtype=int)
    win = 256
    for w in range(len(x) // win):
        s = int(x[w * win:(w + 1) * win:4].sum())
        disp[(w + 1) * win - 1:] = (s + 32) >> 6
    return disp


def iir_hw(x):
    """Steady-state 'Kalman' x^ += (z - x^)/8 in 3.3 fixed point (6-bit register), clocked once per
    16-sample block with the block average as z (the most favourable way to use it for a 300 s
    average). Arithmetic shift = floor, as a gate-level shifter does. Display = top 3 bits."""
    disp = np.zeros(len(x), dtype=int)
    xh = 0
    for j in range(len(x) // 16):
        z = (int(x[16 * j:16 * j + 16].sum()) + 8) >> 4
        xh += (8 * z - xh) >> 3
        disp[16 * j + 15:] = xh >> 3
    return disp


def fig3_average():
    rng = np.random.default_rng(11)
    n = 256 * 10                                     # 10 windows = 3000 s
    t = np.arange(n) * DT
    truth = np.where(t < 700, 2.4, 5.4)              # dusk -> lights switched on at 700 s
    truth = truth + 0.25 * np.sin(2 * np.pi * t / 1300)
    spike = (t >= 1850) & (t < 1875)                 # 25 s of car headlights
    analog = truth + rng.normal(0, 0.9, n)           # clouds, shadows, people walking past
    analog[spike] = 7.4
    x = np.clip(np.round(analog), 0, 7).astype(int)  # 3-bit ADC samples

    ideal = np.convolve(x, np.ones(256) / 256)[:n]   # exact float 256-sample moving average
    ours, blk, iir = cic_hw(x), block64_hw(x), iir_hw(x)

    def metrics(d):
        steady = (t > 1000 + 300) & (t < 1840) | (t > 2300)
        err = d[steady] - ideal[steady]
        after = t > 700
        target = int(np.round(ideal[(t > 1000 + 300) & (t < 1840)].mean()))
        settle = t[after][np.argmax(d[after] >= target)] - 700
        spike_dev = np.max(np.abs(d[(t > 1850) & (t < 2300)] - ideal[(t > 1850) & (t < 2300)]))
        return dict(bias=err.mean(), rms=np.sqrt((err**2).mean()), settle=settle, spike=spike_dev)
    M = {"ours": metrics(ours), "block": metrics(blk), "iir": metrics(iir)}

    fig = plt.figure(figsize=(7.16, 7.4))
    gs = fig.add_gridspec(3, 2, height_ratios=[0.9, 1.25, 1.05], hspace=0.5, wspace=0.3)
    a, b = fig.add_subplot(gs[0, :]), fig.add_subplot(gs[1, :], sharex=None)
    c, d = fig.add_subplot(gs[2, 0]), fig.add_subplot(gs[2, 1])

    a.plot(t, x, ".", ms=1.6, color=C_IN, label="3-bit ADC samples (every 1.17 s)")
    a.plot(t, truth, color="k", lw=0.9, label="true light level")
    a.axvspan(1850, 1875, color="#c0392b", alpha=0.15)
    a.text(1885, 0.25, "headlight spike", fontsize=7, color="#c0392b")
    a.set_ylim(-0.4, 7.6); a.set_xlim(0, t[-1]); a.set_ylabel("Level")
    a.set_title(r"Fig. 3  Feature 4 averaging, $T_{avg}$ = 300 s: (a) input, (b) Display 2 output, (c) frequency response")
    a.legend(loc="upper left", ncol=2)

    b.plot(t, ideal, color=C_REF, ls="--", lw=1.0, label="ideal 300 s moving average (float)")
    b.step(t, blk + 0.06, where="post", color=C_BLOCK, label="64-sample block average (updates every 300 s)")
    b.step(t, iir - 0.06, where="post", color=C_IIR, label=r"IIR 'Kalman' $\hat{x} \leftarrow \frac{7}{8}\hat{x} + \frac{1}{8}z$ (6-bit)")
    b.step(t, ours, where="post", color=C_OURS, lw=1.8, label="Rev B cascaded CIC, 256 samples (updates every 18.75 s)")
    b.axvline(700, color="k", lw=0.5, ls=":"); b.text(710, 0.3, "step at 700 s", fontsize=7)
    b.set_xlim(0, t[-1]); b.set_ylim(-0.3, 7.3); b.set_xlabel("Time (s)"); b.set_ylabel("Displayed level")
    b.legend(loc="lower right", fontsize=6.6)

    # (c) magnitude responses, normalised to the sample rate fs = 1/DT
    fs = 1 / DT
    f = np.linspace(1e-5, fs / 2, 6000)
    w = 2 * np.pi * f / fs
    def ma(N, step=1):
        num = np.sin(N * step * w / 2); den = N * np.sin(step * w / 2)
        return np.abs(np.where(np.abs(den) < 1e-12, 1.0, num / den))
    H_cic = ma(256)
    H_blk = ma(64, step=4)                          # 64 point samples spaced 4 ticks -> images at fs/4
    zb = np.exp(-1j * 16 * w)
    H_iir = ma(16) * np.abs((1 / 8) / (1 - (7 / 8) * zb))
    dB = lambda H: 20 * np.log10(np.maximum(H, 1e-4))
    c.plot(f * 1e3, dB(H_blk), color=C_BLOCK, lw=0.8, label="64-sample block (before 300 s decimation)")
    c.plot(f * 1e3, dB(H_iir), color=C_IIR, lw=0.8, label="IIR K = 1/8 on block averages")
    c.plot(f * 1e3, dB(H_cic), color=C_OURS, lw=1.0, label="256-sample CIC")
    c.set_xscale("log"); c.set_xlim(0.3, fs / 2 * 1e3); c.set_ylim(-70, 5)
    c.axvline(1e3 / T_AVG, color="k", lw=0.5, ls=":")
    c.text(1e3 / T_AVG * 1.05, -8, "1/300 s", fontsize=6.5)
    c.annotate("alias image at 213 mHz:\n0 dB, nothing removed", xy=(fs / 4 * 1e3, 0), xytext=(14, -22),
               fontsize=6.5, color=C_BLOCK, arrowprops=dict(arrowstyle="->", lw=0.5, color=C_BLOCK))
    c.set_xlabel("Frequency (mHz)"); c.set_ylabel("|H| (dB)"); c.legend(loc="upper center", bbox_to_anchor=(0.5, -0.3), fontsize=6.2, ncol=1)
    c.set_title("(c) magnitude response", fontsize=8)

    # (d) table
    d.axis("off")
    rows = [["", "Rev B CIC", "Block 64", "IIR K=1/8"],
            ["Display update", "18.75 s", "300 s", "18.75 s"],
            ["Memory", "300 s exact", "300 s exact", "infinite tail"],
            ["Step settle", f"{M['ours']['settle']:.0f} s", f"{M['block']['settle']:.0f} s", f"{M['iir']['settle']:.0f} s"],
            ["Mean error", f"{M['ours']['bias']:+.2f}", f"{M['block']['bias']:+.2f}", f"{M['iir']['bias']:+.2f}"],
            ["RMS error", f"{M['ours']['rms']:.2f}", f"{M['block']['rms']:.2f}", f"{M['iir']['rms']:.2f}"],
            ["Spike, max dev.", f"{M['ours']['spike']:.2f}", f"{M['block']['spike']:.2f}", f"{M['iir']['spike']:.2f}"],
            ["Stopband", "$-13$ dB", "0 dB alias", "$-11$ dB"],
            ["Flip-flops", "62", "~18", "6"]]
    tb = d.table(cellText=rows, bbox=[0, 0, 1, 0.9], cellLoc="center", colWidths=[0.28, 0.24, 0.24, 0.24])
    tb.auto_set_font_size(False); tb.set_fontsize(6.4)
    for (r_, c_), cell in tb.get_celld().items():
        cell.set_linewidth(0.4)
        if r_ == 0: cell.set_text_props(weight="bold")
        if c_ == 1 and r_ > 0: cell.set_facecolor("#e8f0fa")
    d.set_title("(d) metrics from (b), errors in levels vs ideal", fontsize=8, pad=2)
    save(fig, "fig3_average_compare")
    return M


# =============================================================================
# Figure 4: Feature 3 stability hold
# =============================================================================
def fig4_stability(hold_s=30.0):
    tick = hold_s / 4096                          # CLK_S period with RV301 at the 30 s end (7.3 ms)
    T = 160.0
    n = int(T / tick)
    t = np.arange(n) * tick
    X = np.full(n, 3)
    X[(t >= 20) & (t < 28)] = 6                   # 8 s headlight flash -> must be ignored
    X[t >= 50] = 5                                # real change (lights on) -> accepted after the hold
    X[(t >= 110) & (t < 112.5)] = 4               # 2.5 s shadow -> ignored
    XS = XP = 3; cnt = 4095; disp = 3; disp_by = 3
    D = np.zeros(n, int); CNT = np.zeros(n, int); WAIT = np.zeros(n, int); DIFF = np.zeros(n, int); BY = np.zeros(n, int)
    for i in range(n):
        XS, XP = X[i], XS                         # rising edge: sample and previous registers
        diff = XS != XP
        if diff: cnt = 0                          # asynchronous clear through CD4075 + 74LS04
        elif cnt < 4095: cnt += 1                 # ENP = DONE_n stops it at 4095
        en = cnt == 4095
        if en: disp = XS                          # CLK_DISP on the falling edge
        disp_by = XS                              # SW331 OFF: EN forced high
        D[i], CNT[i], WAIT[i], DIFF[i], BY[i] = disp, cnt, int(not en), int(diff), disp_by

    fig, ax = plt.subplots(5, 1, figsize=(7.0, 6.4), sharex=True,
                           gridspec_kw={"height_ratios": [1.2, 0.55, 1.0, 0.55, 1.2], "hspace": 0.18})
    ax[0].step(t, X, where="post", color=C_IN, lw=1.4)
    ax[0].set_ylabel("ADC level\nX2..X0"); ax[0].set_ylim(2.3, 6.8); ax[0].set_yticks([3, 4, 5, 6])
    for x0, lab in ((20, "8 s flash"), (50, "real change"), (110, "2.5 s shadow")):
        ax[0].text(x0 + 1, 6.25, lab, fontsize=7)
    ax[0].set_title(f"Fig. 4  Feature 3 stability hold (hold time set to {hold_s:.0f} s; CLK_S = {tick * 1e3:.2f} ms)")
    ev = t[DIFF == 1]
    ax[1].vlines(ev, 0, 1, color="#c0392b", lw=1.2)
    ax[1].set_ylim(0, 1.3); ax[1].set_yticks([]); ax[1].set_ylabel("DIFF\n(XOR)")
    ax[2].plot(t, CNT, color=C_IIR, lw=1.1)
    ax[2].axhline(4095, color="k", lw=0.5, ls=":"); ax[2].text(1, 3300, "DONE at 4095", fontsize=7)
    ax[2].set_ylabel("hold counter\nU16-U18"); ax[2].set_ylim(-300, 4500)
    ax[3].fill_between(t, 0, WAIT, step="post", color="#f0b429", alpha=0.85)
    ax[3].set_ylim(0, 1.3); ax[3].set_yticks([]); ax[3].set_ylabel("DP LED\n(WAIT)")
    ax[4].step(t, BY + 0.05, where="post", color=C_BLOCK, ls="--", lw=1.0, label="SW331 OFF (bypass): follows every change")
    ax[4].step(t, D, where="post", color=C_OURS, lw=1.8, label="SW331 ON: Display 1")
    ax[4].set_ylabel("Display 1"); ax[4].set_ylim(2.3, 6.8); ax[4].set_yticks([3, 4, 5, 6]); ax[4].set_xlabel("Time (s)")
    acc = t[np.argmax(D == 5)]
    ax[4].annotate(f"accepted at {acc:.1f} s\n= 50 s + hold", xy=(acc, 5), xytext=(acc - 22, 6.0), fontsize=7,
                   arrowprops=dict(arrowstyle="->", lw=0.6))
    ax[4].legend(loc="lower right", fontsize=7)
    ax[4].set_xlim(0, T)
    save(fig, "fig4_stability_hold")
    return {"accepted_at": acc, "display_changes": int((np.diff(D) != 0).sum())}


if __name__ == "__main__":
    print("ALII Rev B verification plots ->", OUT)
    r1 = fig1_filter()
    print(f"  filter: 50 Hz {r1['att50_2nd']:.1f} dB (2nd) / {r1['att50_3rd']:.1f} dB (3rd), 100 Hz {r1['att100_3rd']:.1f} dB, -3 dB at {r1['f3db']:.2f} Hz")
    r2 = fig2_adc()
    print("  ADC thresholds (V):", np.round(r2["vth"], 3), "| lux per level:", np.round(r2["lux_at"], 1),
          "| step ratios:", np.round(r2["ratios"], 2), "| chatter without/with hysteresis:", r2["flips"])
    r3 = fig3_average()
    for k, v in r3.items():
        print(f"  {k:6s} bias {v['bias']:+.3f}  rms {v['rms']:.3f}  step-settle {v['settle']:.0f} s  spike {v['spike']:.2f}")
    r4 = fig4_stability()
    print(f"  stability: new level accepted at {r4['accepted_at']:.2f} s, display changed {r4['display_changes']} time(s)")
