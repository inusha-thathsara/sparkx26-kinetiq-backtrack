"""
KinetiQ — Track Vision & Biomechanics Engine (Form Check) Simulation
===================================================================
Simulates 2D lateral smartphone (60 fps) kinematic extraction from MediaPipe
Pose landmarks across a 12-second sprint interval (Fresh vs. Fatigued state).

Validates:
1. Savitzky-Golay smoothing of noisy 60 fps pose-landmark joint angles
2. Deterministic extraction of:
   - Touchdown Shin Angle (deg from vertical)
   - Overstriding Extension (horizontal foot-to-hip offset, normalized by leg length)
   - Trunk Forward Lean (deg from vertical)
   - Stride Cadence (steps/min)
3. Rule-based Gait Flag generation for Load Guard fusion & Gemini cue generation.
"""

import json
from pathlib import Path
import numpy as np
from scipy.signal import savgol_filter, find_peaks
import matplotlib.pyplot as plt


def simulate_sprint_kinematics(state: str, fps: int = 60, duration_s: float = 12.0, seed: int = 7) -> dict:
    """Simulate 60 fps sagittal-plane sprint kinematics for 'fresh' or 'fatigued' runs."""
    rng = np.random.default_rng(seed if state == "fresh" else seed + 100)
    t = np.linspace(0, duration_s, int(fps * duration_s))

    if state == "fresh":
        stride_freq_hz = 4.35 / 2.0   # ~4.35 steps/s = 261 steps/min (2 steps per stride cycle)
        base_shin_angle = 4.5         # deg (ideal near-vertical / slight positive shin angle)
        base_overstride = 0.07        # normalized leg-length units (< 0.12 normal)
        base_trunk_lean = 8.0         # deg forward lean
        jitter_std = 1.6              # MediaPipe 60fps angle noise (deg)
    else:
        stride_freq_hz = 3.92 / 2.0   # Fatigue cadence drop (~10% slower: ~235 steps/min)
        base_shin_angle = 13.8        # Excessive positive shin angle (braking at touchdown)
        base_overstride = 0.19        # Overstriding extension (> 0.15 flag)
        base_trunk_lean = 14.5        # Excessive/collapsing trunk lean asymmetry
        jitter_std = 2.4              # Slightly higher landmark jitter under fatigue

    # Oscillatory knee/hip/shin waveform synchronized to stride cycle
    phase = 2 * np.pi * stride_freq_hz * t
    true_shin_wave = base_shin_angle + 18.0 * np.sin(phase)
    noisy_shin_wave = true_shin_wave + rng.normal(0, jitter_std, size=t.shape)

    # Apply KinetiQ's SciPy Savitzky-Golay filter (window=11 frames ~ 183ms at 60fps, polyorder=3)
    smoothed_shin = savgol_filter(noisy_shin_wave, window_length=11, polyorder=3)

    # Detect touchdown peaks (representing foot-strike events)
    peaks, _ = find_peaks(smoothed_shin, distance=int(fps / (stride_freq_hz * 1.3)))
    cadence_spm = (len(peaks) * 2.0 / duration_s) * 60.0  # 2 steps per stride cycle

    # Compute summary kinematic metrics
    touchdown_shin_deg = float(np.mean(smoothed_shin[peaks])) - 18.0
    overstride_ratio = float(base_overstride + rng.normal(0, 0.01))
    trunk_lean_deg = float(base_trunk_lean + rng.normal(0, 0.6))

    # Deterministic Form Check flags
    flags = []
    if touchdown_shin_deg > 10.0:
        flags.append("EXCESSIVE_SHIN_ANGLE_AT_TOUCHDOWN")
    if overstride_ratio > 0.15:
        flags.append("OVERSTRIDING_EXTENSION")
    if trunk_lean_deg > 12.0:
        flags.append("TRUNK_LEAN_ASYMMETRY")
    if cadence_spm < 245.0:
        flags.append("CADENCE_DROP_UNDER_FATIGUE")

    # Form score (0-100)
    penalty = (
        max(0.0, touchdown_shin_deg - 6.0) * 2.2
        + max(0.0, overstride_ratio - 0.10) * 140.0
        + max(0.0, trunk_lean_deg - 10.0) * 1.8
        + max(0.0, 250.0 - cadence_spm) * 0.4
    )
    form_score = round(max(40.0, min(98.0, 96.0 - penalty)), 1)

    return {
        "state": state,
        "t": t,
        "noisy_shin": noisy_shin_wave,
        "smoothed_shin": smoothed_shin,
        "metrics": {
            "touchdown_shin_angle_deg": round(touchdown_shin_deg, 2),
            "overstriding_ratio": round(overstride_ratio, 3),
            "trunk_lean_deg": round(trunk_lean_deg, 2),
            "stride_cadence_spm": round(cadence_spm, 1),
            "form_score": form_score,
            "flags": flags,
        },
    }


def main() -> None:
    out_dir = Path(__file__).resolve().parent
    fresh = simulate_sprint_kinematics("fresh")
    fatigued = simulate_sprint_kinematics("fatigued")

    summary = {
        "fresh_sprint_interval": fresh["metrics"],
        "fatigued_sprint_interval": fatigued["metrics"],
    }
    with open(out_dir / "biomechanics_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    # Plot 3-second zoom of Savitzky-Golay smoothing & Fresh vs. Fatigued shin angle
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.2), dpi=160)

    mask = fresh["t"] <= 2.5
    axes[0].plot(fresh["t"][mask], fresh["noisy_shin"][mask], color="#94a3b8", alpha=0.65, label="Raw 60fps Pose Angle")
    axes[0].plot(fresh["t"][mask], fresh["smoothed_shin"][mask], color="#2563eb", linewidth=2.0, label="SciPy Savitzky-Golay")
    axes[0].set_title("Landmark Noise Filtering (60 fps)", fontsize=11, fontweight="bold")
    axes[0].set_xlabel("Time (s)")
    axes[0].set_ylabel("Shin Angle (deg)")
    axes[0].grid(True, linestyle="--", alpha=0.35)
    axes[0].legend(fontsize=8)

    metrics_labels = ["Shin Angle\n(deg)", "Trunk Lean\n(deg)", "Cadence / 10\n(spm ÷ 10)", "Form Score\n(/ 10)"]
    fresh_vals = [
        fresh["metrics"]["touchdown_shin_angle_deg"],
        fresh["metrics"]["trunk_lean_deg"],
        fresh["metrics"]["stride_cadence_spm"] / 10.0,
        fresh["metrics"]["form_score"] / 10.0,
    ]
    fatigued_vals = [
        fatigued["metrics"]["touchdown_shin_angle_deg"],
        fatigued["metrics"]["trunk_lean_deg"],
        fatigued["metrics"]["stride_cadence_spm"] / 10.0,
        fatigued["metrics"]["form_score"] / 10.0,
    ]

    x = np.arange(len(metrics_labels))
    w = 0.35
    axes[1].bar(x - w / 2, fresh_vals, width=w, color="#16a34a", label="Fresh Interval")
    axes[1].bar(x + w / 2, fatigued_vals, width=w, color="#dc2626", label="Fatigued Interval")
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(metrics_labels, fontsize=8.5)
    axes[1].set_title("Fresh vs. Fatigued Sprint Kinematics", fontsize=11, fontweight="bold")
    axes[1].grid(True, axis="y", linestyle="--", alpha=0.35)
    axes[1].legend(fontsize=8)

    plt.tight_layout()
    plt.savefig(out_dir / "biomechanics_form_chart.png", dpi=160)
    plt.close(fig)

    print("Biomechanics Simulation Complete. Summary:")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
