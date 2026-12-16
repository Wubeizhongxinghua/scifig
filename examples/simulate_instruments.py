"""Deterministic fictional data for three figure examples. Run with Python and NumPy."""
import csv
import argparse
from pathlib import Path
import numpy as np


def camera(path):
    rng = np.random.default_rng(17082)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["camera", "mode", "frames", "lost", "rmse_um", "snr_db", "energy_mJ"])
        for i in range(16):
            difficulty, offset, power = rng.normal(size=3)
            for j, mode in enumerate(["Adaptive", "Fixed", "Median", "Raw"]):
                frames = int(rng.choice([80, 100, 120]))
                p = [0.008, 0.043, 0.066, 0.128][j] * np.exp(0.51 * difficulty + rng.normal(0, 0.36))
                lost = rng.binomial(frames, min(0.8, p))
                error = [1.8, 2.4, 2.8, 3.3][j] + 0.32 * difficulty + rng.normal(0, 0.22)
                quality = [34, 32, 31, 28][j] + 1.4 * offset - difficulty + rng.normal(0, 0.9)
                energy = [5.8, 5.3, 4.4, 3.3][j] + 0.45 * power + rng.normal(0, 0.25)
                writer.writerow([f"C{i+1:02}", mode, frames, lost, f"{error:.2f}", f"{quality:.1f}", f"{energy:.2f}"])


def sensor(path):
    rng = np.random.default_rng(31822)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["sample", "cohort", "reference_mg_L", "estimated_mg_L"])
        for tag, cohort, n in [("I", "Internal", 420), ("E", "External", 300)]:
            x = 5 + 90 * rng.beta(2.2 if tag == "I" else 1.45, 1.9, n)
            bias = 0.6 * np.sin(x / 9) if tag == "I" else 2.5 - 0.19 * np.maximum(x - 41, 0)
            y = x + bias + rng.normal(size=n) * (1.5 + x * (0.018 if tag == "I" else 0.04))
            for i, (ref, est) in enumerate(zip(x, y)):
                writer.writerow([f"{tag}{i+1:03}", cohort, f"{ref:.3f}", f"{est:.3f}"])


def spectrum(path):
    rng = np.random.default_rng(1030)
    time = np.unique(np.r_[np.arange(-1., 0., .1), np.arange(0., 1., .025),
                           np.arange(1., 4., .075), np.arange(4., 12.01, .2)])
    wavelengths = np.arange(420, 681, 4)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["delay_ps", "wavelength_nm", "delta_mOD"])
        for t in time:
            signal = rng.normal(0, .08, len(wavelengths))
            if t > 0:
                def g(mu, sigma):
                    return np.exp(-.5 * ((wavelengths - mu) / sigma) ** 2)

                signal += (1 - np.exp(-t / .07)) * (
                    -4.1 * np.exp(-t / 4.4) * g(503, 13)
                    + 5.1 * np.exp(-t / 1.6) * g(572 + 21 * (1-np.exp(-t / 1.8)), 20)
                    + 1.72 * (1-np.exp(-t / 1.4)) * np.exp(-t / 11) * g(635, 21))
            for lam, z in zip(wavelengths, signal):
                w.writerow([f"{t:.3f}", lam, f"{z:.4f}"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path("out/data"))
    out = parser.parse_args().output_dir
    out.mkdir(parents=True, exist_ok=True)
    camera(out / "camera.csv")
    sensor(out / "sensor.csv")
    spectrum(out / "spectrum.csv")
