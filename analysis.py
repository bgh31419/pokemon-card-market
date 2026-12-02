"""Reproducible exploratory analysis of monthly Pokémon card prices.

Expected input: data/pokemon_pricecharting.csv from the source documented in
 data/README.md. Outputs are descriptive, not investment advice.
"""
from __future__ import annotations

import re
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.signal import periodogram

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "pokemon_pricecharting.csv"
FIG = ROOT / "figures"
ASSETS = ROOT / "site" / "assets"
RESULTS = ROOT / "results"


def key(s: object) -> str:
    return re.sub(r"[^a-z0-9]+", "", str(s).lower())


def load_data(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(
            f"Missing {path}. Download the CSV described in data/README.md and rerun."
        )
    raw = pd.read_csv(path)
    by_key = {key(c): c for c in raw.columns}

    def find(candidates: list[str], label: str) -> str:
        for candidate in candidates:
            if key(candidate) in by_key:
                return by_key[key(candidate)]
        raise ValueError(f"Could not identify {label}. CSV columns: {list(raw.columns)}")

    date_col = find(["date", "date_time", "month", "timestamp"], "date/month column")
    price_col = find(["used price", "used_price", "price", "ungraded price", "ungraded_price"], "raw/ungraded price column")
    card_col = find(["product", "prod_name", "card", "name", "product name"], "card/product identifier")
    d = pd.DataFrame({
        "date": pd.to_datetime(raw[date_col], errors="coerce"),
        "price": pd.to_numeric(raw[price_col].astype(str).str.replace(r"[$,]", "", regex=True), errors="coerce"),
        "card": raw[card_col].astype(str),
    })
    d = d.dropna(subset=["date", "price", "card"])
    d = d[d.price > 0].copy()
    d["month"] = d.date.dt.to_period("M").dt.to_timestamp()
    return d


def make_index(d: pd.DataFrame) -> pd.DataFrame:
    # Normalize each card to its first available positive month, then take the
    # cross-sectional median; do not compare nominal prices across cards.
    d = d.sort_values(["card", "month"])
    first = d.groupby("card").price.transform("first")
    d["relative"] = d.price / first
    monthly = d.groupby("month").agg(index=("relative", "median"), cards=("card", "nunique"))
    monthly = monthly.asfreq("MS")
    # Interpolate only gaps in this aggregate for derivatives/spectral analysis;
    # preserve the actual coverage count to show where those gaps occurred.
    monthly["cards"] = monthly.cards.fillna(0)
    monthly["index"] = monthly["index"].interpolate(limit_direction="both")
    return monthly.dropna(subset=["index"])


def simulate_euler(t: np.ndarray, theta: np.ndarray, x0: float) -> np.ndarray:
    a, kappa, c, s = theta
    x = np.empty_like(t, dtype=float)
    x[0] = x0
    omega = 2 * np.pi / 12
    for i in range(1, len(t)):
        dt = t[i] - t[i - 1]
        forcing = c * np.cos(omega * t[i - 1]) + s * np.sin(omega * t[i - 1])
        x[i] = x[i - 1] + dt * (a - kappa * x[i - 1] + forcing)
    return x


def fit_ode(y: np.ndarray) -> tuple[np.ndarray, float, np.ndarray, np.ndarray]:
    t = np.arange(len(y), dtype=float)
    x = np.log(y)
    # Fit by least squares to the Euler-integrated first-order ODE.
    def residual(theta: np.ndarray) -> np.ndarray:
        return simulate_euler(t, theta, x[0]) - x
    from scipy.optimize import least_squares
    fit = least_squares(residual, x0=np.array([0.0, 0.1, 0.02, 0.02]),
                        bounds=([-2, 0, -2, -2], [2, 2, 2, 2]))
    pred = simulate_euler(t, fit.x, x[0])
    ss_res = float(np.sum((x - pred) ** 2))
    ss_tot = float(np.sum((x - np.mean(x)) ** 2))
    r2 = 1 - ss_res / ss_tot if ss_tot else float("nan")
    dof = max(1, len(x) - len(fit.x))
    sigma2 = ss_res / dof
    covariance = sigma2 * np.linalg.pinv(fit.jac.T @ fit.jac)
    standard_errors = np.sqrt(np.maximum(np.diag(covariance), 0))
    confidence_intervals = np.column_stack([fit.x - 1.96 * standard_errors, fit.x + 1.96 * standard_errors])
    return fit.x, r2, pred, confidence_intervals


def main() -> None:
    d = load_data(DATA)
    m = make_index(d)
    t = np.arange(len(m), dtype=float)
    idx = m["index"].to_numpy(dtype=float)
    log_index = np.log(idx)

    # Analysis 1: periodogram and annual-frequency Fourier component.
    centered = log_index - log_index.mean()
    freq, power = periodogram(centered, fs=1.0, detrend="linear", scaling="spectrum")
    nonzero = freq > 0
    dominant = int(np.argmax(power[nonzero]))
    f_peak = float(freq[nonzero][dominant])
    period_peak = 1 / f_peak if f_peak else float("nan")
    annual_w = 2 * np.pi / 12
    X = np.column_stack([np.ones(len(t)), np.cos(annual_w * t), np.sin(annual_w * t)])
    beta, *_ = np.linalg.lstsq(X, log_index, rcond=None)
    fourier_fit = X @ beta
    fourier_r2 = 1 - np.sum((log_index-fourier_fit)**2) / np.sum((log_index-log_index.mean())**2)

    # Analysis 2: one first-order ODE with mean reversion and annual forcing.
    theta, ode_r2, ode_fit, ode_ci = fit_ode(idx)
    a, kappa, c, s = theta
    half_life = np.log(2) / kappa if kappa > 0 else float("inf")
    amp = float(np.hypot(c, s))
    phase = float(np.arctan2(-s, c))

    FIG.mkdir(parents=True, exist_ok=True)
    ASSETS.mkdir(parents=True, exist_ok=True)
    RESULTS.mkdir(parents=True, exist_ok=True)
    dates = m.index
    plt.style.use("seaborn-v0_8-whitegrid")

    fig, ax = plt.subplots(figsize=(10, 5.6))
    ax.plot(dates, idx / idx[0] * 100, color="#176b87", lw=2.5, label="Median card-relative index")
    ax.set(title="Selected Pokémon card prices: normalized monthly index", ylabel="Index (first month = 100)", xlabel="Month")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(FIG / "price-index.pdf")
    fig.savefig(ASSETS / "price-index.png", dpi=180)
    plt.close(fig)

    fig, axes = plt.subplots(2, 1, figsize=(10, 8), sharex=True, gridspec_kw={"height_ratios": [1.3, 1]})
    axes[0].plot(dates, log_index, color="#176b87", lw=2.2, label="Observed log index")
    axes[0].plot(dates, fourier_fit, color="#dd7a24", lw=2, label="Annual Fourier component + level")
    axes[0].set_ylabel("log(index)")
    axes[0].legend(frameon=False)
    axes[0].set_title("Fourier cycle check and first-order ODE fit")
    axes[1].plot(dates, idx / idx[0] * 100, color="#176b87", lw=2.2, label="Observed")
    axes[1].plot(dates, np.exp(ode_fit) / idx[0] * 100, color="#a84e69", lw=2, label="ODE fitted path")
    axes[1].set_ylabel("Index (first month = 100)")
    axes[1].set_xlabel("Month")
    axes[1].legend(frameon=False)
    fig.tight_layout()
    fig.savefig(FIG / "fourier-and-ode.pdf")
    fig.savefig(ASSETS / "fourier-and-ode.png", dpi=180)
    plt.close(fig)

    summary = f"""# Results summary (generated by `analysis.py`)\n\n## Data checks\n\n- Positive-price rows used: {len(d):,}\n- Distinct cards: {d.card.nunique():,}\n- Monthly observations: {len(m)} ({m.index.min():%Y-%m} to {m.index.max():%Y-%m})\n- Monthly card coverage: minimum {int(m.cards.min())}, median {int(m.cards.median())}, maximum {int(m.cards.max())}\n\n## Fourier / cycle analysis\n\n- Largest non-zero periodogram peak: approximately {period_peak:.1f} months (frequency {f_peak:.4f} cycles/month).\n- Descriptive annual Fourier component R²: {fourier_r2:.3f}.\n- This short series contains only a few repetitions of an annual cycle. Treat the spectral peak and fitted harmonic as exploratory, not proof of regular seasonality.\n\n## First-order ODE\n\nFitted equation: `dx/dt = a - kappa*x + c*cos(2*pi*t/12) + s*sin(2*pi*t/12)`, where `x = ln(index)` and `t` is measured in months.\n\n- `a` = {a:.5f}; `kappa` = {kappa:.5f} per month; `c` = {c:.5f}; `s` = {s:.5f}.\n- Euler-fit R² on log index: {ode_r2:.3f}.\n- Conditional mean-reversion half-life `ln(2)/kappa`: {half_life:.2f} months when kappa > 0.\n- Annual forcing amplitude in the log-index equation: {amp:.5f}.\n\nThe intervals are local least-squares approximations and do not account for model selection, serial correlation, or source-data bias. The ODE is descriptive and fitted to the same observations; it does not identify causes or establish predictability. Check whether the estimated restoring coefficient is stable and whether residuals retain structure before interpreting it.\n\n## Figures\n\n- `figures/price-index.pdf`\n- `figures/fourier-and-ode.pdf`\n\n## Reproducibility note\n\nThese outputs describe the source snapshot and the cleaning choices in the script. Review the source columns, missingness, coverage, and figures before using these values in the website or presentation.\n"""
    (RESULTS / "summary.md").write_text(summary, encoding="utf-8")
    print(f"Loaded {len(d):,} positive-price rows, {d.card.nunique():,} cards, {len(m)} months.")
    print(f"Periodogram peak: {period_peak:.1f} months; annual Fourier R²={fourier_r2:.3f}.")
    print(f"ODE parameters a={a:.5f}, kappa={kappa:.5f}, c={c:.5f}, s={s:.5f}; R²={ode_r2:.3f}.")
    print(f"Wrote PDFs to {FIG}, previews to {ASSETS}, summary to {RESULTS / 'summary.md'}.")


if __name__ == "__main__":
    main()
