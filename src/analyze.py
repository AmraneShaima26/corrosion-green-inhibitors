"""Recompute corrosion rate, inhibition efficiency and Langmuir fits."""
from pathlib import Path
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parents[1]
DENSITY = 7.85  # g/cm3, carbon steel (the VoltaMaster reports used 7.8)
EQ_WEIGHT = 27.92  # g per equivalent, Fe -> Fe2+
(root / "figures").mkdir(exist_ok=True)
ts = pd.read_csv(root / "data/gravimetric_timeseries.csv")
blank = ts[ts.c_mg_L == 0].set_index(["extract", "time_h"]).rate_g_cm2_h
ts["ie_pct"] = [100 * (1 - r.rate_g_cm2_h / blank[(r.extract, r.time_h)]) for r in ts.itertuples()]
# Use the recorded mass loss where it disagrees with the thesis table (turmeric, 400 mg/L, 16 h).
rt = pd.read_csv(root / "data/mass_loss_turmeric_raw.csv")
rt["raw"] = rt.mass_loss_g / (rt.area_cm2 * rt.time_h)
rt = rt.set_index(["c_mg_L", "time_h"]).raw
g0 = pd.read_csv(root / "data/mass_loss_ginger_raw.csv").query("c_mg_L == 0").set_index("time_h")
blank_raw = g0.mass_loss_g / (g0.area_cm2 * g0.index)  # unrounded blank rates
for i, r in ts[(ts.extract == "turmeric") & (ts.c_mg_L > 0)].iterrows():
    v = rt[(r.c_mg_L, r.time_h)]
    if abs(v - r.rate_g_cm2_h) > 5e-6:
        print(f"Corrected from raw data: turmeric {r.c_mg_L} mg/L {r.time_h} h: {r.rate_g_cm2_h:.6f} -> {v:.6f}")
        ts.loc[i, "rate_g_cm2_h"] = v
        ts.loc[i, "ie_pct"] = 100 * (1 - v / blank_raw[r.time_h])
bad = ts[(ts.c_mg_L > 0) & ((ts.ie_pct - ts.ie_reported_pct).abs() > 0.3)]
print("Efficiency mismatches (>0.3 points):\n", bad.to_string(index=False) if len(bad) else "none")

ml = pd.read_csv(root / "data/mass_loss_4h.csv")
ml["rate_mm_y"] = 87600 * ml.mass_loss_g / (ml.area_cm2 * 4 * DENSITY)
print(ml.round(2).to_string(index=False))

fig, ax = plt.subplots()
fit, axl = plt.subplots()
for name, d in ts[(ts.time_h == 4) & (ts.c_mg_L > 0)].groupby("extract"):
    ax.plot(d.c_mg_L, d.ie_pct, "o-", label=name)
    x, y = d.c_mg_L.values, (d.c_mg_L / (d.ie_pct / 100)).values
    slope, b = np.polyfit(x, y, 1)
    r2 = np.corrcoef(x, y)[0, 1] ** 2
    print(f"Langmuir {name}, all 5 points: slope={slope:.2f} intercept={b:.0f} R2={r2:.3f}")
    line, = axl.plot(x, y, "o", label=f"{name} (slope {slope:.2f}, R2 {r2:.2f})")
    axl.plot(x, slope * x + b, color=line.get_color())
for a, f, yl, n in ((ax, fig, "Inhibition efficiency (%)", "efficiency_4h"), (axl, fit, "C / theta (mg/L)", "langmuir_4h")):
    a.set_xlabel("Extract concentration (mg/L)"); a.set_ylabel(yl); a.legend()
    f.tight_layout(); f.savefig(root / f"figures/{n}.png", dpi=200)

fig, axs = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
for a, (name, d) in zip(axs, ts.groupby("extract")):
    for c, s in d.groupby("c_mg_L"):
        a.plot(s.time_h, s.rate_g_cm2_h, "o-", label=f"{c} mg/L")
    a.set_title(name); a.set_xlabel("Immersion time (h)")
axs[0].set_ylabel("Average cumulative rate (g/cm2.h)"); axs[1].legend(fontsize=8)
fig.tight_layout(); fig.savefig(root / "figures/rate_vs_time.png", dpi=200)

p = pd.read_csv(root / "data/polarization.csv")
p["ie_pct"] = 100 * (1 - p.icorr_nA_cm2 / p.icorr_nA_cm2[p.c_mg_L == 0].iloc[0])
p["ecorr_shift_mV"] = p.ecorr_mV - p.ecorr_mV[p.c_mg_L == 0].iloc[0]
p["rate_mm_y_from_icorr"] = 3.27e-3 * (p.icorr_nA_cm2 / 1000) * EQ_WEIGHT / DENSITY
print(p.round(4).to_string(index=False))

raw = pd.read_csv(root / "data/polarization_ginger800_raw.csv")
print("Potential at current minimum (ginger 800 mg/L):", raw.potential_mV[raw.log10_i_nA_cm2.idxmin()], "mV")
f, a = plt.subplots()
a.plot(raw.potential_mV, raw.log10_i_nA_cm2)
a.set_xlabel("Potential (mV)"); a.set_ylabel("log10 i (nA/cm2)")
f.tight_layout(); f.savefig(root / "figures/polarization_ginger800.png", dpi=200)

m = pd.read_csv(root / "data/mass_loss_turmeric_raw.csv")
m = m.merge(ts[ts.extract == "turmeric"], on=["c_mg_L", "time_h"])
diff = (m.mass_loss_g / (m.area_cm2 * m.time_h) - m.rate_g_cm2_h).abs().max()
print(f"Turmeric: max gap between raw and tabulated rates = {diff:.1e} g/cm2.h")

g = pd.read_csv(root / "data/mass_loss_ginger_raw.csv")
g = g.merge(ts[ts.extract == "ginger"], on=["c_mg_L", "time_h"])
g["rate_from_raw"] = g.mass_loss_g / (g.area_cm2 * g.time_h)
off = g[(g.rate_from_raw - g.rate_g_cm2_h).abs() > 5e-6]
print("Ginger: rows where raw and tabulated rates differ by > 5e-6:")
print(off[["c_mg_L", "time_h", "mass_loss_g", "area_cm2", "rate_g_cm2_h", "rate_from_raw"]].to_string(index=False) if len(off) else "none")

fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.5))
for n in ("blank", "ginger800", "turmeric1000"):
    c = pd.read_csv(root / f"data/pol_{n}.csv")
    o = pd.read_csv(root / f"data/ocp_{n}.csv")
    a1.semilogy(c.potential_V * 1000, c.current_A_cm2.abs() + 1e-10, label=n)  # offset keeps zeros visible
    a2.plot(o.time_s, o.potential_V * 1000, label=n)
a1.set_xlabel("E (mV)"); a1.set_ylabel("|i| (A/cm2)"); a2.set_xlabel("t (s)"); a2.set_ylabel("OCP (mV)")
a1.legend(); a2.legend(); fig.tight_layout(); fig.savefig(root / "figures/electrochemistry_raw.png", dpi=200)
