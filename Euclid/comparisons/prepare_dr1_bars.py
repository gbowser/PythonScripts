"""Prepare projected, matched bar footprints. Run with the research root as argument."""
import csv
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from astropy import log, units as units
from astropy.coordinates import SkyCoord
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import map_coordinates
from scipy.optimize import minimize

root = Path(sys.argv[1])
base = root / "Euclid/comparisons/spitzer_peak_shoulders"
geom = root / "Shoulder_Recognition_Erwin/Objective_1/geometry_comparison_20261203"
out = base / "projected_geometry"
out.mkdir(exist_ok=True)
log.setLevel("WARNING")


def records(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def save(name, rows):
    with (out / name).open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    assert len(records(out / name)) == len(rows)


def symmetry(data, xy, matrix, radius):
    # Compare opposite points on concentric rings about a trial centre.
    r = np.linspace(0.75, radius, 24)[:, None]
    angle = np.linspace(0, np.pi, 48, endpoint=False)
    offsets = matrix @ np.array([r*np.cos(angle), r*np.sin(angle)]).reshape(2, -1)

    def loss(delta):
        centre = (xy + matrix @ delta)[:, None]
        a, b = [map_coordinates(data, (centre + sign*offsets)[::-1], order=1,
                                cval=np.nan) for sign in (1, -1)]
        err = np.abs(a-b)
        if np.isfinite(err).mean() < 0.95:
            return 1e30
        return np.nanmean(err)

    fit = minimize(loss, [0., 0.], method="Powell", bounds=[(-3, 3)]*2,
                   options={"xtol": 0.003})
    return fit.x if fit.success and fit.fun < 1e30 else np.full(2, np.nan)


def process(path, band, target, pa, radius, axes, fallback):
    data, header = fits.getdata(path, 0, header=True)
    data = data.astype('=f4', copy=False)
    w = WCS(header).celestial
    xy = np.array(w.world_to_pixel(target))
    # Tangent-plane basis at catalogue position, east and north per arcsec.
    matrix = np.array(w.world_to_pixel(target.spherical_offsets_by(
        np.array([1, 0])*units.arcsec, np.array([0, 1])*units.arcsec))) - xy[:, None]
    scale = 1 / np.sqrt(abs(np.linalg.det(matrix)))
    width = 2.25 if band.startswith("Spitzer") else 0.30
    assert np.isclose(3*scale,width,rtol=.005)
    inner, outer = [symmetry(data, xy, matrix, r) for r in (4, 9)]
    spread = np.linalg.norm(inner-outer)
    reliable = spread <= 0.5 and np.linalg.norm(inner) <= 1.5
    if reliable:
        centre = xy + matrix @ inner
        method = "4″ symmetry"
        if band == "Euclid H":
            method = "Surrounding light"
    else:
        assert fallback is not None
        centre = np.array(w.world_to_pixel(fallback))
        method = "Spitzer transfer" if band == "Euclid VIS" or name == "NGC1808" else "VIS transfer"
    sky = w.pixel_to_world(*centre)
    info = dict(centre_ra_deg=sky.ra.deg, centre_dec_deg=sky.dec.deg,
                x0=centre[0], y0=centre[1], scale_arcsec=scale, width_arcsec=width,
                centre_method=method,
                inner_east=inner[0], inner_north=inner[1], outer_east=outer[0],
                outer_north=outer[1], spread_arcsec=spread, fits=path)
    s, c = np.sin(np.deg2rad(pa)), np.cos(np.deg2rad(pa))

    def pixels(e, n):
        e, n = np.broadcast_arrays(e, n)
        return np.array(w.world_to_pixel(sky.spherical_offsets_by(e*units.arcsec, n*units.arcsec)))

    def bar(u, v):
        return pixels(s*u+c*v, c*u-s*v)

    for sign, side in [(-1, "minus"), (1, "plus")]:
        end = bar(sign*radius, 0.)
        info[side+"_x0"], info[side+"_y0"] = end
        u = sign*np.linspace(0.95*radius, 1.05*radius, int(.2*radius/scale)+2)
        v = np.linspace(-width/2, width/2, int(2*width/scale)+2)[:, None]
        x, y = bar(u, v)
        edge = min(x.min(), y.min(), data.shape[1]-1-x.max(), data.shape[0]-1-y.max())
        info[side+"_margin_arcsec"] = edge*scale
        samples = map_coordinates(data, [y, x], order=0, cval=np.nan)
        info[side+"_finite_fraction"] = np.isfinite(samples).mean()
        info[side+"_nonzero_fraction"] = (np.isfinite(samples) & (samples != 0)).mean()
    # Check local linear approximation and SIP sensitivity over bar.
    pts = bar(np.array([-radius, 0, radius]), 0.)
    info["linear_error_arcsec"] = scale*np.linalg.norm(
        pts-centre[:, None]-(matrix @ [s, c])[:, None]*[-radius, 0, radius], axis=0).max()
    no_sip = w.deepcopy()
    no_sip.sip = None
    info["sip_difference_arcsec"] = w.pixel_to_world(*pts).separation(
        no_sip.pixel_to_world(*pts)).arcsec.max()
    for i, (ax, half) in enumerate(zip(axes, [radius*1.25, 6])):
        grid = np.linspace(-half, half, 640)
        x, y = pixels(-grid, grid[:, None])
        view = map_coordinates(data, [y, x], order=1, cval=np.nan)
        lo, hi = np.nanpercentile(view, [2, 99.94]) if np.isfinite(view).any() else (0, 1)
        display = np.arcsinh(50*np.clip((view-lo)/max(hi-lo, 1e-15), 0, 1))
        ax.imshow(display, origin="lower", cmap="gray", extent=(-half, half)*2)
        for v in [-width/2, width/2, 0]:
            u = np.array([-radius, radius])
            ax.plot(-s*u-c*v, c*u-s*v, color="#58e4ff" if v else "#ffb443",
                    lw=0.8, ls="-" if v else "--")
        ax.scatter([-s*radius, s*radius], [c*radius, -c*radius], facecolors="none",
                   edgecolors="#ffb443", s=65)
        ax.scatter(0, 0, marker="+", color="#ff5783", s=90)
        if i:
            de, dn = sky.spherical_offsets_to(target)
            ax.scatter(-de.arcsec, dn.arcsec, facecolors="none", edgecolors="lime", s=80)
            ax.set_title(f"{info['centre_method']}   |   {("spread %.2f″" % spread) if reliable else "fit rejected"}", fontsize=10)
        else:
            ax.set_title(band, weight="bold")
        ax.set(xlim=(-half, half), ylim=(-half, half), xticks=[], yticks=[])
    info["coverage"] = "full" if all(info[a+"_margin_arcsec"] >= 0 and
        info[a+"_nonzero_fraction"] == 1 for a in ("minus","plus")) else "partial"
    return info


catalogue = {a["name"]: a for a in records(base/"spitzer_peak_shoulders.csv")}
reference = {a["name"]: a for a in json.loads((geom/"geometry_results.json").read_text())}
master, checks = [], []
for row in records(base/"three_panel_manifest.csv"):
    name = row["galaxy"]
    cat, ref = catalogue[name], reference[name]
    target = SkyCoord(float(cat["ra_deg"]), float(cat["dec_deg"]), unit="deg")
    pa, radius = ref["ref_bar"], ref["ref_radius"]
    assert np.isclose(radius, float(cat["bar_sma_arcsec"]))
    eps = ref["cat_eps"]
    item = dict(galaxy=name, ra_deg=target.ra.deg, dec_deg=target.dec.deg,
                disc_pa_deg=ref["ref_disc"], salo_eps=eps,
                provisional_thin_i_deg=np.degrees(np.arccos(1-eps)),
                bar_pa_deg=pa, projected_radius_arcsec=radius, width_pixels=3,
                source="S4G catalogue via geometry_results.json", geometry_errors="unavailable")
    fig, axs = plt.subplots(2, 3, figsize=(13, 9.8))
    fig.subplots_adjust(left=.025, right=.975, top=.89, bottom=.085, wspace=.04, hspace=.14)
    fig.suptitle(f"{name}   /   Bar PA {pa:g}°   •   Radius {radius:g}″   •   3 pixels (Spitzer 2.25″, Euclid 0.30″)",
                 fontsize=18, weight="bold")
    fig.text(.5,.934, f"North up, east left     |     Upper field {2.5*radius:g}″     |     Lower field 12″",
             ha="center")
    fallback = None
    for j, (key, label) in enumerate([("spitzer","Spitzer 3.6 µm"), ("euclid_vis","Euclid VIS"),
                                       ("euclid_h","Euclid H")]):
        info = process(row[key+"_fits"], label, target, pa, radius, axs[:, j], fallback)
        fallback = SkyCoord(info["centre_ra_deg"], info["centre_dec_deg"], unit="deg")
        checks.append(dict(galaxy=name, band=key, **info))
        for k in ["x0","y0","scale_arcsec","width_arcsec","centre_method","fits"]:
            item[key+"_"+k] = info[k]
        print(name, key, *np.round([info[k] for k in ("inner_east","inner_north","spread_arcsec",
              "minus_nonzero_fraction","plus_nonzero_fraction","sip_difference_arcsec")], 3))
    master.append(item)
    fig.text(.5,.035,"Amber dashed axis and bar ends     •     Cyan aperture edges     •     Pink adopted centre     •     Green catalogue centre",
             ha="center", fontsize=12)
    fig.savefig(out/f"{name}.png", dpi=190)
    plt.close(fig)
assert len(master) == 6 and len(checks) == 18
save("master_geometry.csv", master)
save("centre_and_end_checks.csv", checks)

