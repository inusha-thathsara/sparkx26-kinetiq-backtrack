"""
KinetiQ — Session Load & Injury-Risk Engine (Load Guard) Simulation
===================================================================
Simulates a 42-day (6-week) pre-competition university track squad training block
to validate KinetiQ's rolling 7d:28d Acute-to-Chronic Workload Ratio (ACWR) and
14-day decayed Gait-Flag Fusion readiness scoring (Green / Amber / Red).

Based on:
- Gabbett, T. J. (2016), BJSM: ACWR sweet spot (0.8-1.3), danger zone (> 1.5)
- Hulin, B. T. et al. (2016), BJSM: Acute spikes vs. chronic workload buffer
"""

import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


def simulate_squad_block(seed: int = 42) -> pd.DataFrame:
    """Generate a 42-day training load & gait-flag dataset for 3 athlete profiles."""
    rng = np.random.default_rng(seed)
    days = np.arange(1, 43)

    # Profile A: Controlled Progression (stays near 0.8 - 1.3 sweet spot)
    load_a = np.array([
        320, 340, 0, 350, 330, 280, 0,   # W1 (1620)
        340, 360, 0, 370, 350, 300, 0,   # W2 (1720)
        360, 380, 0, 390, 360, 310, 0,   # W3 (1800)
        370, 390, 0, 400, 370, 320, 0,   # W4 (1850)
        380, 400, 0, 410, 380, 320, 0,   # W5 (1890)
        350, 370, 0, 360, 300, 220, 0,   # W6 taper (1600)
    ], dtype=float)
    gait_flags_a = np.zeros(42, dtype=int)
    gait_flags_a[29] = 1  # Minor transient fatigue flag on Day 30

    # Profile B: Pre-SLUG Volume Spike (jumps sharply in Week 5 -> ACWR > 1.5)
    load_b = np.array([
        280, 300, 0, 310, 290, 240, 0,   # W1 (1420)
        290, 310, 0, 320, 300, 250, 0,   # W2 (1470)
        300, 320, 0, 310, 300, 260, 0,   # W3 (1490)
        290, 310, 0, 300, 280, 240, 0,   # W4 (1420)
        520, 560, 0, 580, 540, 480, 0,   # W5 sudden pre-meet spike (2680)
        550, 590, 0, 400, 200, 0, 0,     # W6 overload -> forced rest
    ], dtype=float)
    gait_flags_b = np.zeros(42, dtype=int)
    gait_flags_b[30] = 1  # Overstriding flag on Day 31
    gait_flags_b[33] = 2  # Shin angle + cadence drop flags on Day 34
    gait_flags_b[36] = 2  # Persistent asymmetry on Day 37

    # Profile C: Undertrained Return-to-Track -> Sharp Spike
    load_c = np.array([
        180, 0, 190, 0, 170, 0, 0,       # W1 low base (540)
        190, 0, 200, 0, 180, 0, 0,       # W2 (570)
        160, 0, 180, 0, 160, 0, 0,       # W3 (500)
        200, 0, 210, 0, 190, 0, 0,       # W4 (600)
        360, 380, 0, 390, 350, 280, 0,   # W5 sudden jump to full squad load (1760)
        380, 400, 0, 390, 320, 0, 0,     # W6 continued high acute ratio
    ], dtype=float)
    gait_flags_c = np.zeros(42, dtype=int)
    gait_flags_c[31] = 1
    gait_flags_c[35] = 2

    records = []
    profiles = [
        ("Athlete A (Controlled Progression)", load_a, gait_flags_a),
        ("Athlete B (Pre-SLUG Volume Spike)", load_b, gait_flags_b),
        ("Athlete C (Low-Base Rapid Spike)", load_c, gait_flags_c),
    ]

    for name, loads, flags in profiles:
        # Add minor realistic coach-RPE variance (+/- 3%) on active days
        noisy_loads = np.where(loads > 0, np.round(loads * rng.uniform(0.97, 1.03, 42), 1), 0.0)
        for i in range(42):
            acute_start = max(0, i - 6)
            chronic_start = max(0, i - 27)
            acute_7d = float(np.mean(noisy_loads[acute_start:i + 1]))
            chronic_28d = float(np.mean(noisy_loads[chronic_start:i + 1]))
            acwr = acute_7d / chronic_28d if chronic_28d > 0 else 1.0

            # 14-day freshness decay for Form Check gait flags
            decayed_gait_risk = 0.0
            for j in range(max(0, i - 13), i + 1):
                if flags[j] > 0:
                    age_days = i - j
                    decay = np.exp(-age_days / 7.0)  # ~14-day effective window
                    decayed_gait_risk += flags[j] * decay

            # Readiness status fusion (Green / Amber / Red)
            if i < 13:
                status = "Baseline"
            elif acwr > 1.50 or (acwr > 1.35 and decayed_gait_risk >= 1.2):
                status = "Red"
            elif acwr > 1.30 or acwr < 0.80 or decayed_gait_risk >= 0.8:
                status = "Amber"
            else:
                status = "Green"

            records.append({
                "athlete": name,
                "day": int(days[i]),
                "session_load_au": noisy_loads[i],
                "acute_7d_avg": round(acute_7d, 2),
                "chronic_28d_avg": round(chronic_28d, 2),
                "acwr": round(acwr, 3),
                "gait_flags_today": int(flags[i]),
                "decayed_gait_risk": round(decayed_gait_risk, 3),
                "readiness_status": status,
            })

    return pd.DataFrame(records)


def main() -> None:
    out_dir = Path(__file__).resolve().parent
    df = simulate_squad_block()
    df.to_csv(out_dir / "acwr_simulation_results.csv", index=False)

    # Summary statistics (Days 15-42 post-baseline)
    eval_df = df[df["day"] >= 15]
    summary = {}
    for athlete, grp in eval_df.groupby("athlete"):
        summary[athlete] = {
            "peak_acwr": round(float(grp["acwr"].max()), 3),
            "peak_acwr_day": int(grp.loc[grp["acwr"].idxmax(), "day"]),
            "days_above_1_5": int((grp["acwr"] > 1.5).sum()),
            "red_alert_days": int((grp["readiness_status"] == "Red").sum()),
            "amber_alert_days": int((grp["readiness_status"] == "Amber").sum()),
            "green_days": int((grp["readiness_status"] == "Green").sum()),
        }

    with open(out_dir / "acwr_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    # Plot ACWR trajectories & readiness thresholds
    fig, ax = plt.subplots(figsize=(9, 4.8), dpi=160)
    colors = {
        "Athlete A (Controlled Progression)": "#16a34a",
        "Athlete B (Pre-SLUG Volume Spike)": "#dc2626",
        "Athlete C (Low-Base Rapid Spike)": "#d97706",
    }

    post_baseline = df[df["day"] >= 14]
    for athlete, grp in post_baseline.groupby("athlete"):
        ax.plot(grp["day"], grp["acwr"], label=athlete, color=colors[athlete], linewidth=2.2)
        red_pts = grp[grp["readiness_status"] == "Red"]
        if not red_pts.empty:
            ax.scatter(red_pts["day"], red_pts["acwr"], color=colors[athlete],
                       edgecolor="black", zorder=5, s=38)

    ax.axhspan(0.8, 1.3, color="#22c55e", alpha=0.10, label="Optimal Sweet Spot (0.8 - 1.3)")
    ax.axhline(1.5, color="#dc2626", linestyle="--", linewidth=1.4, label="High-Risk Threshold (ACWR > 1.5)")
    ax.axhline(0.8, color="#64748b", linestyle=":", linewidth=1.1)

    ax.set_title("KinetiQ Load Guard Simulation: 6-Week Pre-SLUG Track Squad ACWR", fontsize=12, fontweight="bold")
    ax.set_xlabel("Training Day (Days 14–42 Post-Baseline)")
    ax.set_ylabel("Rolling 7d : 28d ACWR")
    ax.set_ylim(0.5, 2.3)
    ax.grid(True, linestyle="--", alpha=0.35)
    ax.legend(loc="upper left", fontsize=8.5, frameon=True)
    plt.tight_layout()
    plt.savefig(out_dir / "acwr_readiness_chart.png", dpi=160)
    plt.close(fig)

    print("ACWR Simulation Complete. Summary:")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
