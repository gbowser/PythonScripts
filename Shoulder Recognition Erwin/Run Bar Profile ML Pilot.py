"""Evaluate held-out bar-profile classification using S4G FITS cuts."""

from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from astropy import log
from astropy.io import fits
from astropy.wcs import WCS
from astropy.wcs.utils import proj_plane_pixel_scales
from openpyxl import load_workbook
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, balanced_accuracy_score, confusion_matrix, f1_score
from sklearn.model_selection import StratifiedShuffleSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "Erwin_s4g_image_downloader"))
import plot_s4g_isophote_axes as gallery

CLASSES = ("Peak+Sh", "Exp", "Flat-top (FT)", "Two-slope (2S)")
BINARY = CLASSES[:2]
FRACTIONS = (0.25, 0.50, 0.75)
RADII = np.linspace(0, 1.25, 31)
LABEL_FILE = "PE_VPD_galaxy_classifications_with_definitions.xlsx"


def visual_majority(votes, grouped):
    mapped = ["Peak+Sh" if v == "P&Sh" else v for v in votes]
    if grouped:
        mapped = ["Exp" if v in CLASSES[2:] else v for v in mapped]
    return next((v for v, count in Counter(mapped).items() if v in CLASSES and count >= 2), None)


def profile_features(file, row):
    g = gallery.required_geometry(row)
    if g is None:
        raise ValueError("Incomplete geometry")
    image, header = fits.getdata(file, header=True)
    image = np.squeeze(image.astype(float))
    scale = 3600 * proj_plane_pixel_scales(WCS(header).celestial)[1]
    x, y = g["xc"], g["yc"]
    if not (1 <= x <= image.shape[1] and 1 <= y <= image.shape[0]):
        x, y = g["crpix1"], g["crpix2"]
    if not (1 <= x <= image.shape[1] and 1 <= y <= image.shape[0]):
        raise ValueError("Galaxy centre falls outside the image")
    radius = g["bar_sma"] / scale
    extent = int(np.ceil(1.4 * radius))
    signed_pixels, intensity = gallery.profile_at_pa(
        image, x, y, g["bar_pa"], extent, width=3
    )
    valid = np.isfinite(intensity) & (intensity > 0)
    x_valid = signed_pixels[valid] / radius
    if len(x_valid) < 8 or x_valid[0] > -RADII[-1] or x_valid[-1] < RADII[-1]:
        raise ValueError("Insufficient positive profile coverage")
    if np.max(np.diff(x_valid)) > max(0.15, 2 / radius):
        raise ValueError("Gap in the positive profile")
    logarithm = np.log10(intensity[valid])
    positive = np.interp(RADII, x_valid, logarithm)
    negative = np.interp(-RADII, x_valid, logarithm)
    mean = (positive + negative) / 2
    shape = mean - np.median(mean[RADII <= 1])
    asymmetry = np.abs(positive - negative)
    return np.concatenate((shape, asymmetry))


def score(y, predicted):
    return {
        "accuracy": accuracy_score(y, predicted),
        "balanced_accuracy": balanced_accuracy_score(y, predicted),
        "macro_f1": f1_score(y, predicted, average="macro", zero_division=0),
    }


def evaluate(data, features, target, labels, repeats, seed):
    usable = np.flatnonzero(data[target].notna() & data["profile_issue"].eq(""))
    x = features[usable]
    y = data.loc[usable, target].to_numpy()
    models = {
        "Most frequent": DummyClassifier(strategy="most_frequent"),
        "Logistic regression": make_pipeline(
            StandardScaler(), LogisticRegression(class_weight="balanced", max_iter=2000)
        ),
        "Random forest": RandomForestClassifier(
            n_estimators=150, min_samples_leaf=2, class_weight="balanced", n_jobs=1
        ),
    }
    scores, predictions, matrices = [], [], []
    for fraction in FRACTIONS:
        # Each split leaves the whole complement out. All models use identical indices.
        splitter = StratifiedShuffleSplit(
            n_splits=repeats, train_size=fraction, random_state=seed
        )
        counts = {model: np.zeros((len(labels), len(labels)), dtype=int) for model in models}
        for repeat, (train, test) in enumerate(splitter.split(x, y), start=1):
            assert not np.intersect1d(train, test).size
            assert len(train) + len(test) == len(usable)
            assert set(y[train]) == set(y[test]) == set(labels)
            for name, model in models.items():
                if name == "Random forest":
                    model.set_params(random_state=seed + repeat)
                predicted = model.fit(x[train], y[train]).predict(x[test])
                scores.append({
                    "target": target, "train_fraction": fraction, "repeat": repeat,
                    "model": name, "n_train": len(train), "n_test": len(test),
                    **score(y[test], predicted),
                })
                counts[name] += confusion_matrix(y[test], predicted, labels=labels)
                for idx, estimate in zip(test, predicted, strict=True):
                    predictions.append({
                        "target": target, "train_fraction": fraction, "repeat": repeat,
                        "model": name, "galaxy": data.at[usable[idx], "galaxy"],
                        "visual_majority": y[idx], "predicted": estimate,
                    })
        for model, matrix in counts.items():
            for i, actual in enumerate(labels):
                for j, predicted in enumerate(labels):
                    matrices.append({
                        "target": target, "train_fraction": fraction, "model": model,
                        "visual_majority": actual, "predicted": predicted,
                        "held_out_predictions": matrix[i, j],
                    })
    return scores, predictions, matrices


def plot_scores(summary, output):
    titles = {"separate": "Four profile classes", "grouped": "Peak+Shoulders vs Other bar types"}
    targets = [target for target in titles if target in summary["target"].values]
    fig, axes = plt.subplots(
        1, len(targets), figsize=(5 * len(targets) + 1, 4), sharey=True,
        squeeze=False, layout="constrained",
    )
    axes = axes[0]
    for ax, target in zip(axes, targets, strict=True):
        for name, group in summary[summary["target"].eq(target)].groupby("model"):
            ax.errorbar(
                100 * group["train_fraction"], group["balanced_accuracy_mean"],
                yerr=group["balanced_accuracy_std"], marker="o", capsize=3, label=name,
            )
        ax.set(title=titles[target], xlabel="Galaxies used for training (%)", xticks=[25, 50, 75], ylim=(0.15, 1))
        ax.grid(axis="y", alpha=0.2)
    axes[0].set_ylabel("Held-out balanced accuracy")
    axes[-1].legend(loc="lower right", fontsize=8)
    fig.savefig(output, dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--research", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--repeats", type=int, default=20)
    parser.add_argument("--target", choices=("both", "separate", "grouped"), default="both")
    parser.add_argument("--seed", type=int, default=20261207)
    args = parser.parse_args()
    if args.repeats < 2:
        parser.error("at least two repeats are required")
    log.setLevel("WARNING")
    shoulder_dir = args.research / "Shoulder_Recognition_Erwin"
    image_dir = args.research / "Erwin" / "s4g_images_36um"
    with gallery.DEFAULT_MANIFEST.open(newline="", encoding="utf-8-sig") as handle:
        geometry = {row["name"]: row for row in csv.DictReader(handle)}
    with_labels = load_workbook(shoulder_dir / LABEL_FILE, read_only=True, data_only=True)
    header, *rows = with_labels["Classifications"].values
    with_labels.close()
    source_fields = ["galaxy name", "PE profile label", "VPD profile label", "GB visual class", "sra_classification"]
    source_cols = [header.index(field) for field in source_fields]
    records, features = [], []
    for row in rows:
        galaxy, pe, vpd, gb, sra = (row[i] for i in source_cols)
        if not galaxy:
            continue
        issue = ""
        try:
            feature = profile_features(image_dir / f"{galaxy}.phot.1.fits", geometry[galaxy])
        except (KeyError, OSError, ValueError) as exc:
            feature = np.full(2 * len(RADII), np.nan)
            issue = str(exc)
        features.append(feature)
        records.append({
            "galaxy": galaxy, "PE": pe, "VPD": vpd, "GB": gb, "SRA": sra,
            "separate": visual_majority((pe, vpd, gb), grouped=False),
            "grouped": visual_majority((pe, vpd, gb), grouped=True),
            "profile_issue": issue,
        })
    data = pd.DataFrame(records)
    assert data["galaxy"].is_unique
    x = np.asarray(features)
    scores, predictions, matrices = [], [], []
    for target, labels in (("separate", CLASSES), ("grouped", BINARY)):
        if args.target not in ("both", target):
            continue
        new_scores, new_predictions, new_matrices = evaluate(data, x, target, labels, args.repeats, args.seed)
        scores.extend(new_scores)
        predictions.extend(new_predictions)
        matrices.extend(new_matrices)
    individual_scores = pd.DataFrame(scores)
    summary = individual_scores.groupby(["target", "train_fraction", "model"], as_index=False).agg(
        n_train=("n_train", "first"), n_test=("n_test", "first"),
        accuracy_mean=("accuracy", "mean"), accuracy_std=("accuracy", "std"),
        balanced_accuracy_mean=("balanced_accuracy", "mean"),
        balanced_accuracy_std=("balanced_accuracy", "std"),
        macro_f1_mean=("macro_f1", "mean"), macro_f1_std=("macro_f1", "std"),
    )
    args.output.mkdir(parents=True, exist_ok=True)
    data.to_csv(args.output / "galaxy_labels_and_coverage.csv", index=False)
    individual_scores.to_csv(args.output / "split_scores.csv", index=False)
    summary.to_csv(args.output / "performance_summary.csv", index=False)
    pd.DataFrame(predictions).to_csv(args.output / "held_out_predictions.csv", index=False)
    pd.DataFrame(matrices).to_csv(args.output / "pooled_confusion_counts.csv", index=False)
    plot_scores(summary, args.output / "training_size_comparison.png")
    print(data[["separate", "grouped"]].apply(pd.Series.value_counts).to_string())
    print(data.loc[data["profile_issue"].ne(""), ["galaxy", "profile_issue"]].to_string(index=False))
    print(summary.round(3).to_string(index=False))


if __name__ == "__main__":
    main()

