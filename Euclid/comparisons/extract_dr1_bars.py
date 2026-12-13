"""Stages 3 and 4. Pass the Dropbox MSc Research directory as argument."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from astropy import log, units as u
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter, maximum_filter, map_coordinates
from scipy.optimize import least_squares
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

log.setLevel("WARNING")
base = Path(sys.argv[1]) / "Euclid/comparisons/spitzer_peak_shoulders"
master = pd.read_csv(base / "projected_geometry/master_geometry.csv")
out = base / "projected_profiles"
out.mkdir(exist_ok=True)
bands = ["spitzer", "euclid_vis", "euclid_h"]
labels = ["Spitzer 3.6 µm", "Euclid VIS", "Euclid H"]
target = 3.0
factor = np.sqrt(8*np.log(2))


def stars(data, row, b):
    """Fit circular Gaussian cores plus a local constant on compact sources."""
    scale = row[b+"_scale_arcsec"]
    size = [5, 5, 9][bands.index(b)]
    yy, xx = np.mgrid[-size:size+1, -size:size+1]
    sample = data[::5, ::5]
    med = np.nanmedian(sample)
    noise = 1.4826*np.nanmedian(abs(sample-med))
    y, x = np.where((data > med+20*noise) & (data == maximum_filter(data, 11)))
    dist = np.hypot(x-row[b+"_x0"], y-row[b+"_y0"])*scale
    keep = np.where(dist > max(12, row.projected_radius_arcsec*.7))[0]
    # Rank by contrast against nearby pixels.
    keep = keep[(x[keep]>=size)&(x[keep]<data.shape[1]-size)&
                (y[keep]>=size)&(y[keep]<data.shape[0]-size)]
    contrast = data[y[keep],x[keep]] - data[y[keep]+size,x[keep]]
    result = []
    for k in keep[np.argsort(contrast)[::-1][:120]]:
        z = data[y[k]+yy, x[k]+xx].astype(float)
        if not np.isfinite(z).all() or (z == 0).any():
            continue
        z -= np.median(z)
        if z.max() <= 15*noise:
            continue
        z /= z.max()

        def residual(p):
            dx, dy, sigma, amp, floor = p
            return (amp*np.exp(-((xx-dx)**2+(yy-dy)**2)/(2*sigma**2))+floor-z).ravel()

        fit = least_squares(residual, [0,0,1.5,1,0],
                            bounds=([-1,-1,.35,.3,-.5],[1,1,5,2,.5]),max_nfev=30)
        err = np.linalg.norm(fit.fun)/np.linalg.norm(z)
        fwhm = fit.x[2]*factor
        if fit.success and err < .22 and 1.3 < fwhm < size:
            result.append(dict(galaxy=row.galaxy, band=b, x=x[k], y=y[k],
                               fwhm_arcsec=fwhm*scale, relative_error=err))
    return result


if "--measure" in sys.argv:
    candidates = []
    for _, row in master.iterrows():
        for b in bands:
            data = fits.getdata(row[b+"_fits"], 0).astype("f")
            candidates.extend(stars(data, row, b))
    psf = pd.DataFrame(candidates)
    psf.to_csv(out/"compact_sources.csv", index=False)
    print(psf.groupby(["galaxy","band"]).fwhm_arcsec.agg(["count","median","std"]))
    print(psf.groupby("band").fwhm_arcsec.describe())
    sys.exit()

sources = pd.read_csv(out/"compact_sources.csv")
diagnostics = []
profiles = []


def validate(data, sample, scale, sigma):
    """Re-fit smoothed compact sources using a fixed angular fitting region."""
    measured = []
    r = int(np.ceil(4.5/scale))
    pad = r + int(np.ceil(4*sigma))
    y, x = np.mgrid[-r:r+1, -r:r+1]
    stride = max(1, round(.3/scale))
    x, y = x[::stride,::stride], y[::stride,::stride]
    for p in sample.sort_values("relative_error").itertuples():
        z = data[p.y-pad:p.y+pad+1, p.x-pad:p.x+pad+1]
        if z.shape != (2*pad+1,)*2 or not np.isfinite(z).all() or (z==0).any():
            continue
        z = gaussian_filter(z, sigma)[pad+y,pad+x]
        z = z-np.median(z)
        if z.max() <= 0:
            continue
        z = z/z.max()

        def residual(par):
            dx, dy, f, amp, floor = par
            d2 = (x*scale-dx)**2+(y*scale-dy)**2
            return (amp*np.exp(-.5*d2*(factor/f)**2)+floor-z).ravel()

        fit = least_squares(residual,[0,0,target,1,0],
                            bounds=([-1,-1,1,0,-1],[1,1,7,2,1]))
        if fit.success and np.linalg.norm(fit.fun)/np.linalg.norm(z) < .25:
            measured.append(fit.x[2])
        if len(measured)==15:
            break
    return measured


def extract(row,b):
    data, h = fits.getdata(row[b+"_fits"], 0, header=True)
    data = data.astype("f")
    w = WCS(h).celestial
    centre = w.pixel_to_world(row[b+"_x0"], row[b+"_y0"])
    pa = np.deg2rad(row.bar_pa_deg)
    s,c = np.sin(pa), np.cos(pa)
    scale = row[b+"_scale_arcsec"]
    R = row.projected_radius_arcsec
    sample = sources[(sources.galaxy==row.galaxy)&(sources.band==b)]
    fwhm = sample.fwhm_arcsec.median()
    sigma = np.sqrt(target**2-fwhm**2)/factor/scale
    checks = validate(data,sample,scale,sigma)
    if len(checks)>=3:
        sigma = np.sqrt(sigma**2+(target**2-np.median(checks)**2)/(factor*scale)**2)
        checks = validate(data,sample,scale,sigma)
    for mode in ["native","matched"]:
        step = .75 if mode=="matched" or b=="spitzer" else .1
        r = np.arange(int(1.2*R/step)+1)*step
        along = np.r_[-r[:0:-1],r]
        n = round(row.width_arcsec/scale)
        across = ((np.arange(n)+.5)/n-.5)[:,None]*row.width_arcsec
        sky = centre.spherical_offsets_by((along*s+across*c)*u.arcsec,
                                          (along*c-across*s)*u.arcsec)
        x,y = w.world_to_pixel(sky)
        pad = int(np.ceil(4*sigma))+3
        x0,y0 = int(x.min())-pad,int(y.min())-pad
        assert min(x0,y0)>=0 and x.max()+pad<data.shape[1] and y.max()+pad<data.shape[0]
        patch = data[y0:int(y.max())+pad+1,x0:int(x.max())+pad+1].copy()
        # H has zero-filled gaps. Never interpolate over or renormalise them.
        if b=="euclid_h":
            patch[patch==0] = np.nan
        if mode=="matched":
            patch = gaussian_filter(patch,sigma)
        values = map_coordinates(patch,[y-y0,x-x0],order=1)
        line = values.mean(axis=0)
        minus,plus = line[len(r)-1::-1],line[len(r)-1:]
        mean = (minus+plus)/2
        norm = (r/R>=.5)&(r/R<=.9)
        ref = np.nanmedian(mean[norm]) if np.isfinite(mean[norm]).any() else np.nan
        if not ref>0:
            ref = np.nan
        frame = pd.DataFrame(dict(galaxy=row.galaxy,band=b,mode=mode,
            radius_arcsec=r,r_over_bar=r/R,minus=minus,plus=plus,mean=mean,
            unit=h["BUNIT"],reference=ref,relative_mean=mean/ref))
        profiles.append(frame)
        inside = r<=R
        diagnostics.append(dict(galaxy=row.galaxy,band=b,mode=mode,
            centre=row[b+"_centre_method"],width_arcsec=row.width_arcsec,
            radial_step=step,across_samples=n,source_count=len(sample),
            input_fwhm=fwhm,target_fwhm=target if mode=="matched" else None,
            smoothing_sigma_px=sigma if mode=="matched" else 0,
            validation_count=len(checks) if mode=="matched" else None,
            measured_fwhm=np.median(checks) if mode=="matched" and checks else None,
            paired_fraction=np.isfinite(mean[inside]).mean(),
            centre_valid=np.isfinite(mean[0]),reference=ref))


if "--plots-only" not in sys.argv:
    for _,row in master.iterrows():
        for band in bands:
            extract(row,band)
    pd.concat(profiles).to_csv(out/"bar_profiles.csv",index=False)
    pd.DataFrame(diagnostics).to_csv(out/"resolution_checks.csv",index=False)

# Re-open the saved tables for numerical verification and plotting.
table = pd.read_csv(out/"bar_profiles.csv")
summary = pd.read_csv(out/"resolution_checks.csv")
table = table[table["mode"]=="native"]
native = summary[summary["mode"]=="native"]
assert len(native)==18 and (native.smoothing_sigma_px==0).all()
table.to_csv(out/"native_profiles.csv",index=False)
matplotlib.rcParams["path.simplify"] = False
colors = ["#b44a17","#125ba1","#47795b"]
from PIL import Image
from io import BytesIO
plots = {}
figall, grid = plt.subplots(3,2,figsize=(12,12),layout="constrained")
figall.suptitle("Projected bar profiles   /   Native resolution",fontsize=18,weight="bold")
for j,row in master.iterrows():
    name = row.galaxy
    fig, axes = plt.subplots(4,1,figsize=(11,13),layout="constrained",sharex=True)
    fig.suptitle(f"{name}   •   Native resolution   •   PA {row.bar_pa_deg:g}°     •     Bar radius {row.projected_radius_arcsec:g}″"
                 + ("     •     Spitzer centre transferred" if name=="NGC1808" else ""),
                 fontsize=17, weight="bold")
    subset = table[table.galaxy==name]
    for i,b in enumerate(bands):
        p = subset[subset.band==b]
        assert np.allclose(np.diff(p.radius_arcsec), .75 if i==0 else .1)
        r = p.r_over_bar.to_numpy()
        x = np.r_[-r[:0:-1], r]
        y = np.r_[p.minus.to_numpy()[:0:-1], p.plus.to_numpy()]
        assert np.all(np.diff(x)>0) and np.count_nonzero(x==0)==1
        assert np.isclose(p.minus.iloc[0],p.plus.iloc[0],equal_nan=True)
        assert len(p)>1 and np.allclose(p["mean"],(p.plus+p.minus)/2,equal_nan=True,rtol=1e-5,atol=1e-6)
        if i<2:
            assert p.loc[p.r_over_bar<=1,"mean"].notna().all()
            for ax in [axes[0],grid.flat[j]]:
                ax.plot(x,y/p.reference.iloc[0],color=colors[i],label=labels[i],lw=1.35 if i==0 else 1.0)
                ax.set_yscale("log")
                ax.set_ylabel("Relative intensity")
        ax = axes[i+1]
        ax.plot(x,y,color=colors[i],lw=1.25,marker="." if i==2 else None,ms=2)
        if i<2 and np.all(y>0):
            ax.set_yscale("log")
        ax.set_ylabel(labels[i]+"\n"+p.unit.iloc[0])
        if i==2:
            ax.set_xlabel("Signed distance along bar / bar radius")
            ax.text(.02,.93,"Incomplete H coverage",transform=ax.transAxes,va="top")
        if not p[["plus","minus"]].notna().any().any():
            ax.text(.5,.5,"No complete aperture samples",ha="center",transform=ax.transAxes)
    axes[0].legend(frameon=False)
    grid.flat[j].set_title(name+("   (transferred centre)" if name=="NGC1808" else ""),weight="bold")
    grid.flat[j].set_xlabel("Signed distance along bar / bar radius")
    grid.flat[j].legend(frameon=False)
    for ax in [*axes.flat,grid.flat[j]]:
        ax.set_xlim(-1.2,1.2)
        ax.set_xticks([-1,-.5,0,.5,1])
        ax.axvline(0,color="#69798c",lw=.7,alpha=.55)
        for end in (-1,1):
            ax.axvline(end,ls="--",color="#69798c",lw=1)
        ax.grid(alpha=.18)
        ax.spines[["right","top"]].set_visible(False)
    plots[f"{name}.png"] = BytesIO()
    fig.savefig(plots[f"{name}.png"],format="png",dpi=160)
    plt.close(fig)
plots["comparison.png"] = BytesIO()
figall.savefig(plots["comparison.png"],format="png",dpi=170)
plt.close(figall)
assert len(plots)==7
for buffer in plots.values():
    with Image.open(buffer) as im:
        im.verify()
for filename, buffer in plots.items():
    (out/filename).write_bytes(buffer.getvalue())
    with Image.open(out/filename) as im:
        im.verify()
print(len(table),"radial rows validated")

metrics = []
for name, g in table[table["mode"]=="matched"].groupby("galaxy"):
    p = g.pivot(index="r_over_bar",columns="band",values="relative_mean")
    ratio = p.euclid_vis / p.spitzer
    bar = ratio.loc[.3:1.]
    metrics.append(dict(galaxy=name,central_VIS_over_Spitzer=ratio.iloc[0],
                        median_absolute_percent_difference_03_to_10=100*(bar-1).abs().median(),
                        paired_bins=len(bar)))
if "--plots-only" not in sys.argv:
    pd.DataFrame(metrics).to_csv(out/"shape_comparison.csv",index=False)
(out/"README.md").write_text("""# Projected bar profiles
Run Euclid/comparisons/extract_dr1_bars.py with the MSc Research root and --measure,
then repeat without the flag. Uses projected_geometry/master_geometry.csv.
Original FITS unchanged. No sky subtraction, foreground masking or deprojection.

## Reading the plots
All seven PNGs use native_profiles.csv samples only, with no Gaussian
smoothing or common-grid resampling. The full bar_profiles.csv retains
the earlier matched rows for reference. shape_comparison.csv describes
the historical matched profiles only.
The two dashed lines mark the catalogue bar ends at −1 and +1. Zero is the
centre. Positive distances follow the catalogue PA east of north. Negative
distances show the opposite side. Each plotted point uses its own side.
The aperture is 2.25 arcsec wide, sampled at equal subinterval midpoints using
bilinear interpolation. Native radial steps are 0.75 arcsec for Spitzer and
0.10 arcsec for Euclid. Matched steps are 0.75 arcsec to about 1.2 bar radii.
bar_profiles.csv keeps the linear intensities in FITS units. For shape overlays
both sides share one divisor per band and resolution, the median of the
two-sided mean from 0.5 to 0.9 bar radii. This preserves asymmetry.
shape_comparison.csv still compares the original folded mean
curves using VIS divided by Spitzer. It reports the central ratio and median
absolute percentage deviation from unity from 0.3 through 1 bar radius.
These are descriptive quantities, not calibrated colours or significance tests.

## Resolution and limitations
compact_sources.csv lists candidate Gaussian core fits, not confirmed stars.
resolution_checks.csv gives median input FWHM in arcseconds, Gaussian kernel
sigma in pixels and post-smoothing median FWHM in arcseconds. Each 2D kernel
starts from the quadrature difference to 3 arcsec. With at least three good
post-smoothing fits the kernel variance is corrected once and measured again.
Up to 15 sources per field were checked using the same candidate pool used for
tuning. This approximates core widths only. Wings, noise and sensitivity remain
unmatched. Adjacent samples are correlated. No noise uncertainties are inferred.
NGC4133 VIS has only one validation source. NGC1808 uses the transferred Spitzer
centre. Stage 2 Spitzer SIP sensitivity reaches 0.85 arcsec for NGC1808.
H zero fills are treated as absent. Missing pixels propagate through the full
smoothing kernel and aperture. Blanks denote unavailable values. All H centres
are missing. NGC1640 and NGC4133 H have no successful post-smoothing checks.
Use H segments only as diagnostics.
""",encoding="utf-8")
