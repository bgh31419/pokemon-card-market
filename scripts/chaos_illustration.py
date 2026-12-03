"""Generate a mathematical illustration of the logistic map (not market data)."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"
ASSETS = ROOT / "site" / "assets"
FIG.mkdir(exist_ok=True)
ASSETS.mkdir(exist_ok=True)

# Panel A: nearby initial conditions at r=4 separate under the same map.
r = 4.0
n = 65
x_a = np.empty(n)
x_b = np.empty(n)
x_a[0], x_b[0] = 0.4, 0.4000001
for i in range(n - 1):
    x_a[i + 1] = r * x_a[i] * (1 - x_a[i])
    x_b[i + 1] = r * x_b[i] * (1 - x_b[i])

# Panel B: bifurcation diagram. Each r value is iterated to its long-run
# attractor; the transient is discarded before plotting retained iterates.
rs = np.linspace(2.8, 4.0, 1700)
x = np.full_like(rs, 0.5)
for i in range(1100):
    x = rs * x * (1 - x)
    if i >= 900:
        if i == 900:
            retained = x[:, None]
        else:
            retained = np.column_stack((retained, x))

plt.style.use("seaborn-v0_8-whitegrid")
fig, axes = plt.subplots(1, 2, figsize=(12, 4.8), gridspec_kw={"width_ratios": [0.85, 1.4]})
ax = axes[0]
ax.plot(np.arange(n), x_a, color="#176b87", lw=1.6, label=r"$x_0=0.4$")
ax.plot(np.arange(n), x_b, color="#dd7a24", lw=1.1, alpha=0.9, label=r"$x_0=0.4000001$")
ax.set(title="Nearby starts separate", xlabel="Iteration n", ylabel=r"State $x_n$", ylim=(-0.03, 1.03))
ax.legend(frameon=True, facecolor="white", framealpha=0.88, edgecolor="none", fontsize=9, loc="upper right")
ax.text(0.03, 0.04, r"$r=4$; same map, tiny initial difference", transform=ax.transAxes, fontsize=9, color="#526a70")

ax = axes[1]
ax.plot(np.repeat(rs, retained.shape[1]), retained.ravel(), ",", color="#176b87", alpha=0.38, rasterized=True)
ax.set(title="Long-run states as r changes", xlabel=r"Parameter $r$", ylabel="Retained long-run states", xlim=(2.8, 4.0), ylim=(-0.03, 1.03))
ax.axvline(4.0, color="#dd7a24", lw=1, ls="--", alpha=0.8)
fig.suptitle(r"The logistic map: $x_{n+1}=r x_n(1-x_n)$", fontsize=16, y=1.02)
fig.text(0.5, -0.02, "Illustrative nonlinear-system example; no Pokémon prices are used in this figure.", ha="center", fontsize=9, color="#526a70")
fig.tight_layout()
fig.savefig(FIG / "logistic-map-illustration.pdf", bbox_inches="tight")
fig.savefig(ASSETS / "logistic-map-illustration.png", dpi=190, bbox_inches="tight")
plt.close(fig)

print(f"Wrote {FIG / 'logistic-map-illustration.pdf'} and {ASSETS / 'logistic-map-illustration.png'}.")
