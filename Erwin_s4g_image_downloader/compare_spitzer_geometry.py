"""Fit and plot the Erwin et al. Spitzer sample in the native S4G frame."""

import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
import inspect
import json
from pathlib import Path
import warnings

from astropy import units as u
from astropy.io import fits
from astropy.wcs import WCS
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Ellipse as PatchEllipse
import numpy as np
from photutils.isophote import Ellipse, EllipseGeometry


HERE = Path(__file__).resolve().parent
# Published example arguments in the paper's figure code. Centre arguments
# belong to the figure FITS and are recorded independently of S4G coordinates.
FIGURES = {
    "NGC1079": (87, 53, 122, 31, 295.56, 286.67),
    "NGC2442": (40, 62, 62, 65, 438, 411.4),
    "NGC3992": (69, 56, 33, 54, 742, 742),
    "NGC0991": (118, 15, 78, 17, 274, 280),
    "NGC1879": (52, 48, 64, 34.9, 402, 269),
    "NGC7424": (29, 12, 132, 25, 712, 1099),
    "NGC5669": (61, 43, 43, 9.7, 384.75, 292.5),
    "NGC3319": (43, 51, 41, 64, 471, 257),
    "NGC3850": (123, 65, 113, 17.4, 687, 299),
    "IC0600": (26, 66, 1, 9.6, 465, 787),
    "NGC0600": (47, 23, 18, 20.5, 286, 275),
    "NGC7764": (160, 50, 16, 11.5, 756, 613),
}


def axial_mean(angles):
    vector = np.mean(np.exp(2j * np.deg2rad(angles)))
    return float(np.rad2deg(np.angle(vector)) / 2 % 180)


def pa_difference(a, b):
    return (a - b + 90) % 180 - 90


def pixel_angle(wcs, x, y, sky_pa):
    p = wcs.pixel_to_world(x, y)
    target = p.directional_offset_by(sky_pa * u.deg, 1 * u.arcsec)
    ex, ey = wcs.world_to_pixel(target)
    return np.arctan2(ey - y, ex - x) % np.pi


def fit_rows(data, wcs, x, y, scale, radius, seed, bar_eps, theta, targets=None):
    initialization = EllipseGeometry(x, y, seed, bar_eps, theta)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        fitter = Ellipse(np.ma.masked_invalid(data), geometry=initialization, threshold=np.inf)
        method = fitter.fit_image if targets is None else fitter.fit_isophote
        parameters = inspect.signature(method).parameters
        clip_key = "n_clip" if "n_clip" in parameters else "nclip"
        settings = dict(maxit=45, sclip=2.5, fflag=.5, maxgerr=.75, **{clip_key: 2})
        if targets is None:
            isophotes = fitter.fit_image(minsma=2, maxsma=radius, step=.075, **settings)
        else:
            isophotes = [fitter.fit_isophote(sma=target, **settings) for target in targets]
    rows = []
    for iso in isophotes:
        if iso.sma <= 0:
            continue
        centre = wcs.pixel_to_world(iso.x0, iso.y0)
        end = wcs.pixel_to_world(iso.x0 + np.cos(iso.pa), iso.y0 + np.sin(iso.pa))
        n = iso.n_data if hasattr(iso, "n_data") else iso.ndata
        rejected = iso.n_flag if hasattr(iso, "n_flag") else iso.nflag
        fraction = n / max(1, n + rejected)
        accepted = bool(
            iso.valid and iso.stop_code == 0 and fraction >= .65
            and iso.ellip_err is not None and iso.ellip_err < .1
            and np.hypot(iso.x0 - x, iso.y0 - y) <= max(4, .12 * iso.sma)
        )
        rows.append(dict(
            radius=iso.sma * scale, eps=float(iso.eps),
            pa=float(centre.position_angle(end).deg % 180),
            x=float(iso.x0), y=float(iso.y0), accepted=accepted,
            stop_code=int(iso.stop_code), sampled_fraction=fraction,
            pa_error=float(np.rad2deg(iso.pa_err)) if iso.pa_err is not None else np.nan,
        ))
    return rows


def load_profile(path):
    with path.open(newline="") as stream:
        return [
            {**{key: float(row[key]) for key in (
                "radius", "eps", "pa", "x", "y", "sampled_fraction", "pa_error"
            )},
             "accepted": row["accepted"] == "True", "stop_code": int(row["stop_code"])}
            for row in csv.DictReader(stream)
        ]


def cut_spread(bar, inner, fitted_pa, centre, angle):
    """Descriptive spreads of the isophotes used in the saved fit."""
    result = {"pa_low": None, "pa_high": None, "pa_half_range": None,
              "along_low": None, "along_high": None, "cross_low": None,
              "cross_high": None, "cross_half_span": None, "centre_interval": None}
    if fitted_pa is not None:
        offsets = [pa_difference(point["pa"], fitted_pa) for point in bar]
        low, high = min(offsets), max(offsets)
        result.update(pa_low=low, pa_high=high, pa_half_range=(high-low)/2)
    if centre[0] is not None and angle is not None:
        direction = np.array([np.cos(angle), np.sin(angle)])
        normal = np.array([-direction[1], direction[0]])
        offsets = np.array([(p["x"], p["y"]) for p in inner]) - centre
        projected = offsets @ np.column_stack((direction, normal))
        quantiles = (16,84) if len(inner) >= 5 else (0,100)
        (al,cl),(ah,ch) = np.percentile(projected, quantiles, axis=0).tolist()
        result.update(along_low=al, along_high=ah, cross_low=cl, cross_high=ch,
                      cross_half_span=(ch-cl)/2,
                      centre_interval="P16–P84" if len(inner) >= 5 else "Full range (3–4 ellipses)")
    return result


def plot_cut_spread(image, pa_panel, measured):
    spread = measured.get("cut_spread")
    if spread is None:
        return
    red = "#e73143"
    if spread["pa_half_range"] is not None:
        low, high = [measured["bar_pa"] + spread[key] for key in ("pa_low","pa_high")]
        x = np.mean(measured["bar_range"])
        cap = np.ptp(measured["bar_range"]) * .095
        for shift in (-180,0,180):
            a, b = low+shift, high+shift
            if b < 0 or a > 180:
                continue
            pa_panel.vlines(x,max(0,a),min(180,b),color=red,lw=2.2,zorder=6)
            pa_panel.hlines([v for v in (a,b) if 0 <= v <= 180],
                            x-cap,x+cap,color=red,lw=1.6,zorder=6)
        pa_panel.set_title(f'PA half-range {spread["pa_half_range"]:.2f}°',fontsize=9)
    if spread["cross_half_span"] is None:
        return
    x, y = measured["plot_x"], measured["plot_y"]
    angle = measured["cut_angle"]
    direction = np.array([np.cos(angle),np.sin(angle)])
    normal = np.array([-direction[1],direction[0]])
    along = spread["along_low"],spread["along_high"]
    cross = spread["cross_low"],spread["cross_high"]
    midpoint = np.mean(along)*direction + np.mean(cross)*normal
    width, height = np.ptp(along),np.ptp(cross)
    inset = image.inset_axes([.025,.035,.33,.33],zorder=7)
    inset.set_facecolor("#242424")
    for axes, origin in ((image,np.array([x,y])),(inset,np.zeros(2))):
        axes.add_patch(PatchEllipse(origin+midpoint,width,height,angle=np.rad2deg(angle),
                                   fill=False,edgecolor=red,ls=":",lw=1.5,zorder=8))
    points = measured["cut_centre_points"] - [x,y]
    inset.scatter(points[:,0],points[:,1],s=6,c="#e3e5e8",zorder=7)
    inset.plot(0,0,"+",color="#ff606b",ms=7,zorder=9)
    extent = max(float(np.max(np.abs(points))),np.linalg.norm(midpoint)+max(width,height)/2,.12)*1.15
    inset.set(xlim=(-extent,extent),ylim=(-extent,extent),aspect="equal")
    inset.set_xticks([])
    inset.set_yticks([])
    inset.text(.5,.96,f'Centre zoom\nCross half-span {spread["cross_half_span"]:.2f} px',
               transform=inset.transAxes,ha="center",va="top",fontsize=6.5,color="white")


def plot_comparison(destination, data, wcs, scale, reference, measured, profile):
    fig, axes = plt.subplots(1, 3, figsize=(12.4, 4.2), layout="constrained")
    image, pa_panel, eps_panel = axes
    lo, hi = np.nanpercentile(data, [25, 99.8])
    stretch = np.arcsinh(np.clip((data - lo) / max(hi - lo, 1e-12), 0, None) * 12)
    image.imshow(stretch, origin="lower", cmap="gray")

    for values, colour in (
        (reference, "#5af58b"),
        (measured, "#ff5158"),
    ):
        x, y = values["plot_x"], values["plot_y"]
        if x is None or y is None:
            continue
        if values.get("show_centre", True):
            image.plot(x, y, marker="+", color=colour, ms=9)
        if values["bar_radius"] is not None:
            eps_panel.axvline(values["bar_radius"], color=colour, lw=1.4)
        if values["bar_pa"] is not None:
            angle = pixel_angle(wcs, x, y, values["bar_pa"])
            radius = values["bar_radius"]
            display_radius = radius if radius is not None else reference["bar_radius"] * .6
            dx, dy = np.array([np.cos(angle), np.sin(angle)]) * display_radius / scale
            image.plot([x-dx, x+dx], [y-dy, y+dy], color=colour, lw=1.6,
                       ls="-" if radius is not None else ":")
        if values["disc_pa"] is not None and values["disc_q"] is not None:
            angle = pixel_angle(wcs, x, y, values["disc_pa"])
            diameter = 2 * reference["disc_plot_radius"] / scale
            image.add_patch(PatchEllipse(
                (x, y), diameter, diameter * values["disc_q"],
                angle=np.rad2deg(angle), fill=False, edgecolor=colour, lw=1.35, ls="--",
            ))
            pa_panel.axhline(values["disc_pa"], color=colour, lw=1, ls="--")
        if values["bar_pa"] is not None:
            pa_panel.axhline(values["bar_pa"], color=colour, lw=1)

    for accepted, colour in ((False, "#a6adb4"), (True, "#263647")):
        subset = [r for r in profile if r["accepted"] == accepted]
        for ax, field in ((pa_panel, "pa"), (eps_panel, "eps")):
            ax.scatter([r["radius"] for r in subset], [r[field] for r in subset],
                       c=colour, s=9, linewidths=0)
    if "bar_selected" in measured:
        for ax,field in ((pa_panel,"pa"),(eps_panel,"eps")):
            selected = measured["bar_selected"]
            ax.scatter([p["radius"] for p in selected],[p[field] for p in selected],
                       facecolors="none",edgecolors="#e73143",s=35,zorder=5)
        eps_panel.set_title(f'Q1 bar signature: {measured["bar_grade"]}',fontsize=9)
    reference_radius = reference["bar_radius"]
    pa_panel.axvspan(0, reference_radius, facecolor="#e5f5e8", edgecolor="#429369",
                     hatch="///", linewidth=0, alpha=.4, zorder=-3,
                     label=f"Published bar extent ({reference_radius:.1f}″)")
    pa_panel.axvline(reference_radius, color="#429369", lw=.8, zorder=1)
    for ax in (pa_panel, eps_panel):
        for (low, high), label in (
            (measured["bar_range"], "Local bar PA interval"),
            (measured["disc_range"], "Disc PA interval"),
        ):
            if low < high:
                ax.axvspan(low, high, color="#dbe3e9", alpha=.55, zorder=-2,
                           label=label if ax is pa_panel else None)
        ax.set_xlabel("Semimajor axis (arcsec)")
    pa_panel.set(ylabel="Sky PA (deg east of north)", ylim=(-3, 183))
    pa_panel.legend(loc="upper right",fontsize=7,framealpha=.95,edgecolor="#dfe6df")
    eps_panel.set(ylabel="Ellipticity")
    image.set(xlabel="Image x (cropped pixels)", ylabel="Image y (cropped pixels)")
    if "display_half" in measured:
        x,y = reference["plot_x"],reference["plot_y"]
        half = measured["display_half"]
        image.set(xlim=(max(0,x-half),min(data.shape[1]-1,x+half)),
                  ylim=(max(0,y-half),min(data.shape[0]-1,y+half)))
    plot_cut_spread(image, pa_panel, measured)
    handles = [
        Line2D([], [], color=colour, label=label)
        for colour, label in (("#5af58b", reference["label"]), ("#ff5158", "Photutils"))
    ]
    image.legend(handles=handles, loc="upper right", facecolor="#262626",
                 labelcolor="white", fontsize=8, framealpha=.9)
    fig.suptitle(f'{reference["name"]}   |   centre +   bar radius solid   bar PA only dotted   disc dashed')
    fig.savefig(destination, dpi=115)
    plt.close(fig)


def compare(job):
    row, image_dir, output, reuse, snapshot, plots = job
    name = row["name"]
    data, header = fits.getdata(image_dir / f"{name}.phot.1.fits", header=True)
    data = np.squeeze(data)
    # Use the linear celestial solution consistently. Some S4G mosaics carry
    # SIP coefficients without the CTYPE suffix, so flag that choice per row.
    wcs = WCS(header, relax=False).celestial
    sip = wcs.sip is not None
    wcs.sip = None
    scale = float(np.sqrt(abs(np.linalg.det(wcs.pixel_scale_matrix))) * 3600)
    x, y = [float(row[key]) - 1 for key in ("center_x_pix", "center_y_pix")]
    fig = FIGURES.get(name)
    disc_pa = fig[0] if fig else 144 if name == "IC0796" else float(row["disk_pa_deg"])
    bar_pa = fig[2] if fig else float(row["bar_pa_deg"])
    a = fig[3] if fig else float(row["bar_sma_arcsec"])
    disc_eps = float(row["salo_disk_ellipticity"] or "nan")
    disc_q = 1 - disc_eps if np.isfinite(disc_eps) else None
    # The legacy manifest labels these fields as pixels. The VizieR ECSV
    # table defines both radii in arcseconds, and the builder copies them raw.
    dr = [float(row[f"salo_disk_R{key}_pix"] or 0) for key in ("min", "max")]
    use_salo = dr[0] >= 1.15*a and dr[1] > dr[0]
    if not use_salo:
        dr = [1.5*a, 2.5*a]
    br = [.45*a, .85*a]
    max_radius = min(max(dr[1]*1.22, a*1.6)/scale, x-2, y-2,
                     data.shape[1]-x-3, data.shape[0]-y-3)
    if max_radius <= 3:
        raise ValueError("Catalogue centre is outside the usable image area")
    half = int(np.ceil(max_radius*1.12))
    ix, iy = max(0, int(x)-half), max(0, int(y)-half)
    crop = data[iy:int(y)+half+1, ix:int(x)+half+1]
    wcs.wcs.crpix -= [ix, iy]
    x, y = x-ix, y-iy
    centre_fallback = "centre replaced by FITS CRPIX" in row["geometry_notes"]
    reference = dict(
        name=name, plot_x=x, plot_y=y, x=x+ix+1, y=y+iy+1, disc_pa=disc_pa,
        bar_pa=bar_pa, bar_radius=a, disc_q=disc_q, disc_plot_radius=np.mean(dr),
        label=("Paper example + catalogue centre" if fig else
               "Catalogue with CRPIX centre" if centre_fallback else "Paper inputs / catalogue"),
    )
    eps = float(row["herrera_bar_ellipticity"] or .4)
    seed = max(2.1, min(a/scale*.55, max_radius*.7))
    theta = pixel_angle(wcs, x, y, bar_pa)
    fit_error = ""
    try:
        profile_path = output/"Profiles"/f"{name}.csv"
        if (reuse or snapshot is not None) and profile_path.exists():
            profile = load_profile(profile_path)
            for point in profile:
                point["x"] -= ix + 1
                point["y"] -= iy + 1
        elif snapshot is None:
            profile = fit_rows(crop, wcs, x, y, scale, max_radius, seed, np.clip(eps,.08,.85), theta)
        else:
            profile = []
    except (ArithmeticError, ValueError, IndexError, RuntimeError) as error:
        profile = []
        fit_error = str(error)
    saved_targets = {}
    if snapshot is not None:
        def identity(point):
            return tuple(point[key] for key in ("radius","x","y","pa"))

        for kind in ("bar","disc"):
            if f"Targeted {kind} isophotes" in snapshot["flags"]:
                points = load_profile(output/"Profiles"/f"{name}_{kind}_targeted.csv")
                for point in points:
                    point["x"] -= ix + 1
                    point["y"] -= iy + 1
                saved_targets[kind] = points
        # When the initial pass wrote no profile, the follow-up could write its
        # targeted points into both the main CSV and the targeted CSV.
        duplicates = {identity(point) for points in saved_targets.values() for point in points}
        profile = [point for point in profile if identity(point) not in duplicates]
    usable = [p for p in profile if p["accepted"]]
    def bar_quality(point):
        return point["accepted"] and point["eps"] > .1 and point["pa_error"] < 15

    bar = [p for p in profile if br[0] <= p["radius"] <= br[1] and bar_quality(p)]
    disc = [p for p in usable if dr[0] <= p["radius"] <= dr[1]]
    inner = [p for p in usable if max(2*scale,.10*a) <= p["radius"] <= .50*a]
    cx, cy = np.median([(p["x"], p["y"]) for p in inner], axis=0) if len(inner) >= 3 else (None,None)
    peak_range = [p for p in usable if .35*a <= p["radius"] <= 1.35*a]
    peak = max(peak_range, key=lambda p:p["eps"], default=None)
    peak_bracketed = len(peak_range) >= 3 and peak is not peak_range[0] and peak is not peak_range[-1]
    flags = []
    if centre_fallback:
        flags.append("Reference centre uses FITS CRPIX")
    if reuse or snapshot is not None:
        for kind, bounds, pa, shape, selection, quality in (
            ("bar", br, bar_pa, eps, bar, bar_quality),
            ("disc", dr, disc_pa, disc_eps, disc, lambda p: p["accepted"]),
        ):
            if snapshot is not None:
                if kind not in saved_targets:
                    continue
                detailed = saved_targets[kind]
                selection[:] = [point for point in detailed if quality(point)]
                profile.extend(detailed)
                continue
            if len(selection) >= 3 or bounds[1] >= max_radius*scale:
                continue
            targets = np.linspace(*bounds, 7) / scale
            angle = pixel_angle(wcs, x, y, pa)
            try:
                detailed = fit_rows(crop, wcs, x, y, scale, max_radius, np.mean(targets),
                                    np.clip(shape if np.isfinite(shape) else .25,.08,.85),
                                    angle, targets)
            except (ArithmeticError, ValueError, IndexError, RuntimeError):
                detailed = []
            retained = [point for point in detailed if quality(point)]
            if len(retained) >= 3:
                selection[:] = retained
                flags.append(f"Targeted {kind} isophotes")
                with (output/"Profiles"/f"{name}_{kind}_targeted.csv").open("w", newline="") as stream:
                    writer = csv.DictWriter(stream, fieldnames=list(detailed[0]))
                    writer.writeheader()
                    writer.writerows({**p, "x":p["x"]+ix+1, "y":p["y"]+iy+1} for p in detailed)
                profile.extend(detailed)
    disc_q_fit = 1-float(np.median([p["eps"] for p in disc])) if len(disc) >= 3 else None
    fit_disc_pa = axial_mean([p["pa"] for p in disc]) if len(disc) >= 3 else None
    fit_bar_pa = axial_mean([p["pa"] for p in bar]) if len(bar) >= 3 else None
    spread = max(abs(pa_difference(p["pa"],fit_disc_pa)) for p in disc) if fit_disc_pa is not None else None
    measured = dict(
        plot_x=cx if cx is not None else (x if bar or disc else None),
        plot_y=cy if cy is not None else (y if bar or disc else None),
        show_centre=cx is not None,
        disc_pa=fit_disc_pa, disc_q=disc_q_fit, bar_pa=fit_bar_pa,
        bar_radius=peak["radius"] if peak_bracketed else None,
        bar_range=br, disc_range=dr,
    )
    if snapshot is not None:
        for fitted,count,points in (("fit_bar","n_bar",bar),("fit_x","n_centre",inner),("fit_disc","n_disc",disc)):
            assert snapshot[fitted] is None or len(points) == snapshot[count], (name,count,len(points),snapshot[count])
        if snapshot["fit_x"] is None:
            cx = cy = None
            measured.update(plot_x=x,plot_y=y,show_centre=False)
        expected = (snapshot["fit_bar"],snapshot["fit_disc"],snapshot["fit_radius"],
                    snapshot["fit_x"],snapshot["fit_y"])
        recovered = (fit_bar_pa,fit_disc_pa,measured["bar_radius"],
                     cx+ix+1 if cx is not None else None,cy+iy+1 if cy is not None else None)
        assert all(a is b if a is None or b is None else np.isclose(a,b,atol=1e-8,rtol=0)
                   for a,b in zip(expected,recovered)), (name,expected,recovered)
        cross_angle = pixel_angle(wcs,cx,cy,fit_bar_pa) if cx is not None and fit_bar_pa is not None else None
        spread = cut_spread(bar,inner,fit_bar_pa,(cx,cy),cross_angle)
        measured.update(cut_spread=spread,cut_angle=cross_angle,
                        cut_centre_points=np.array([(p["x"],p["y"]) for p in inner]))
        plot_comparison(plots/f"{name}.png",crop,wcs,scale,reference,measured,profile)
        return dict(name=name, id=snapshot["id"], n_bar=snapshot["n_bar"], n_centre=snapshot["n_centre"], **spread)
    if fit_error: flags.append(f"Fit error: {fit_error}")
    if cx is None: flags.append("Centre unavailable; overlay anchored to catalogue")
    if fit_bar_pa is None: flags.append("Sparse bar interval")
    if fit_disc_pa is None: flags.append("Sparse disc interval")
    if spread is not None and spread > 15: flags.append("Disc PA varies with radius")
    if disc_q_fit is not None and disc_q_fit > .9: flags.append("Nearly round disc")
    if not peak_bracketed: flags.append("No interior ellipticity maximum")
    if not use_salo: flags.append("Trial disc interval")
    if sip: flags.append("SIP omitted")
    plot_comparison(output/"PNG"/f"{name}.png", crop, wcs, scale, reference, measured, profile)
    if profile and not (reuse and profile_path.exists()):
        with (output/"Profiles"/f"{name}.csv").open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(profile[0]))
            writer.writeheader()
            writer.writerows({**p, "x":p["x"]+ix+1, "y":p["y"]+iy+1} for p in profile)
    fig_source = "Erwin figure code"
    return dict(
        name=name, id=int(row["i_scrambled"]), ref_disc=disc_pa, ref_bar=bar_pa, ref_radius=a,
        ref_x=reference["x"], ref_y=reference["y"], ref_inc=fig[1] if fig else None,
        cat_disc=float(row["disk_pa_deg"]), cat_bar=float(row["bar_pa_deg"]),
        cat_radius=float(row["bar_sma_arcsec"]), cat_eps=disc_eps if np.isfinite(disc_eps) else None,
        cat_peak=float(row["herrera_bar_sma_ell_arcsec"]) if row["herrera_bar_sma_ell_arcsec"] else None,
        cat_inc=float(row["inclination_deg"]) if row["inclination_deg"] else None,
        fig_x=fig[4] if fig else None, fig_y=fig[5] if fig else None,
        disc_source=fig_source if fig else "Erwin 2023 §2.2" if name=="IC0796" else "Salo 2015 PA",
        bar_source=fig_source if fig else "Herrera-Endoqui 2015 PA",
        radius_source=fig_source if fig else "Herrera-Endoqui 2015 sma",
        centre_source="S4G FITS CRPIX fallback" if centre_fallback else "Salo 2015 xc, yc",
        fit_disc=fit_disc_pa, fit_bar=fit_bar_pa, fit_radius=measured["bar_radius"],
        fit_x=float(cx+ix+1) if cx is not None else None, fit_y=float(cy+iy+1) if cy is not None else None,
        fit_inc=float(np.rad2deg(np.arccos(np.clip(disc_q_fit,0,1)))) if disc_q_fit is not None else None,
        disc_delta=pa_difference(fit_disc_pa,disc_pa) if fit_disc_pa is not None else None,
        bar_delta=pa_difference(fit_bar_pa,bar_pa) if fit_bar_pa is not None else None,
        centre_offset=float(np.hypot(cx-x,cy-y)) if cx is not None else None,
        n_disc=len(disc), n_bar=len(bar), n_centre=len(inner), disc_spread=spread,
        disc_min=dr[0], disc_max=dr[1], bar_min=br[0], bar_max=br[1],
        flags="; ".join(flags) or "Review overlay",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--images", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--names", nargs="+")
    parser.add_argument("--reuse-profiles", action="store_true",
                        help="Reuse saved radial profiles and target sparsely sampled intervals")
    parser.add_argument("--cut-spread-output", type=Path,
                        help="Use saved fits to write uncertainty plots and CSV without refitting")
    args = parser.parse_args()
    snapshots = {}
    plots = None
    if args.cut_spread_output:
        snapshots = {row["name"]:row for row in json.loads((args.output/"geometry_results.json").read_text())}
        plots = args.cut_spread_output/"PNG"
        plots.mkdir(parents=True,exist_ok=True)
    else:
        for sub in ("PNG", "Profiles"):
            (args.output/sub).mkdir(parents=True, exist_ok=True)
    with (HERE/"geometry_output/s4g_image_geometry_manifest.csv").open(newline="", encoding="utf-8-sig") as stream:
        rows = [r for r in csv.DictReader(stream) if not args.names or r["name"] in args.names]
    jobs = [(r,args.images,args.output,args.reuse_profiles,
             snapshots[r["name"]] if snapshots else None,plots) for r in rows]
    results = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for result in pool.map(compare,jobs):
            results.append(result)
            print(f'{len(results)}/{len(jobs)} {result["name"]}', flush=True)
    if args.cut_spread_output:
        with (args.cut_spread_output/"cut_uncertainty.csv").open("w",newline="",encoding="utf-8-sig") as stream:
            writer = csv.DictWriter(stream,fieldnames=list(results[0]))
            writer.writeheader()
            writer.writerows(results)
        return
    (args.output/"geometry_results.json").write_text(
        json.dumps(results, indent=2, allow_nan=False), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
