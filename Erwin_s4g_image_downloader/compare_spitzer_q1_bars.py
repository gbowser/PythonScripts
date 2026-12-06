"""Apply the Q1 adaptive MER VIS bar selector to the Spitzer sample."""

import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
import json
from pathlib import Path
import sys
import warnings

import numpy as np
from astropy import log
from astropy.io import fits
from astropy.stats import sigma_clipped_stats
from astropy.wcs import WCS
from scipy.ndimage import binary_dilation, gaussian_filter, label

from compare_spitzer_geometry import cut_spread, load_profile, pa_difference, pixel_angle, plot_comparison

Q1 = Path(__file__).resolve().parents[1] / "Euclid" / "adaptive_MER_VIS"
sys.path.insert(0, str(Q1))
from fit_adaptive_MER_VIS_geometry import accepted, profile_rows, run_ellipse, select_bar_plateau


def fit_spitzer(image, wcs, x, y):
    bad = ~np.isfinite(image)
    yy, xx = np.indices(image.shape)
    radial = np.hypot(xx-x, yy-y)
    outer = image[(radial >= .75*radial.max()) & ~bad]
    if len(outer) < 100:
        outer = image[~bad]
    _, background, noise = sigma_clipped_stats(outer)
    if not np.isfinite(noise) or noise <= 0:
        return [], [], None, "Sky noise unavailable"
    data = image - background
    smooth = gaussian_filter(np.where(bad,0,data),1.5)
    labels,_ = label((smooth>1.5*noise) & ~bad)
    iy, ix = np.unravel_index(np.argmax(np.where(radial<=max(5,.025*radial.max()),smooth,-np.inf)),image.shape)
    target = labels[iy,ix]
    if not target:
        return [], [], None, "No central segmentation above background"
    galaxy = labels==target
    neighbour = (labels>0) & ~galaxy
    mask = bad | binary_dilation(neighbour,iterations=2)
    rseg = np.sqrt(galaxy.sum()/np.pi)
    dx,dy = xx-ix,yy-iy
    weights = np.where(galaxy,np.maximum(data,0),0)
    cov = np.array([[np.sum(weights*dx*dx),np.sum(weights*dx*dy)],
                    [np.sum(weights*dx*dy),np.sum(weights*dy*dy)]])
    eigenvalues,eigenvectors = np.linalg.eigh(cov)
    theta = np.arctan2(eigenvectors[1,-1],eigenvectors[0,-1]) % np.pi
    eps = np.clip(1-np.sqrt(max(eigenvalues[0],1e-9)/max(eigenvalues[1],1e-9)),.08,.8)
    margin = min(ix,iy,image.shape[1]-1-ix,image.shape[0]-1-iy)
    maximum = min(.95*margin,max(12,3.2*rseg))
    if maximum <= 3:
        return [],[],None,"Insufficient image margin"
    profile,good = [],[]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for fraction,shape,fixed in ((.5,eps,False),(.35,.2,False),(.8,eps,False),(.25,eps,True)):
            seed = max(2,min(fraction*rseg,maximum*.6))
            try:
                isos = run_ellipse(data,mask,ix,iy,seed,shape,theta,maximum,fixed)
                rows = profile_rows(isos,wcs,ix,iy,0,0,1)
            except (ArithmeticError,ValueError,IndexError,RuntimeError):
                continue
            valid = [point for point in rows if accepted(point)]
            if len(valid) > len(good):
                profile,good = rows,valid
            if len(good) >= 15:
                break
    good.sort(key=lambda p:p["sma_arcsec"])
    bright = [p for p in good if p["intensity"]>noise]
    if len(bright)<5:
        bright = [p for p in good if p["intensity"]>.5*noise]
    if len(bright)<3:
        return profile,good,None,"Fewer than three bright accepted isophotes"
    bar = select_bar_plateau(good,bright)
    return profile,good,bar,None if bar else "No Q1 bar plateau passed"


def measure(job):
    row,source,images,output,replot = job
    name = row["name"]
    log.setLevel("WARNING")
    image,header = fits.getdata(images/f"{name}.phot.1.fits",header=True)
    image = np.squeeze(image)
    wcs = WCS(header,relax=False).celestial
    wcs.sip = None
    scale = float(np.sqrt(abs(np.linalg.det(wcs.pixel_scale_matrix)))*3600)
    x,y = row["ref_x"]-1,row["ref_y"]-1
    half = min(420,max(40,int(min(x,y,image.shape[1]-1-x,image.shape[0]-1-y))))
    ix,iy = max(0,int(x)-half),max(0,int(y)-half)
    cut = image[iy:int(y)+half+1,ix:int(x)+half+1]
    wcs.wcs.crpix -= [ix,iy]
    x,y = x-ix,y-iy
    profile_output = output/"Q1 bar profiles"/f"{name}.csv"
    if replot is not None:
        profile = []
        if profile_output.exists():
            with profile_output.open(newline="",encoding="utf-8") as stream:
                for p in csv.DictReader(stream):
                    profile.append({**p,**{key:float(p[key]) for key in
                        ("sma_arcsec","ellipticity","pa_sky_deg")}})
        good = [p for p in profile if p["accepted"]=="True"]
        bar = (replot["grade"],None,float(replot["peak"]),
               [p for p in profile if p["selected_bar"]=="True"],float(replot["fit_bar"])) if replot["grade"] else None
        reason = replot["flags"].split("; ")[0] if bar is None else None
    else:
        profile,good,bar,reason = fit_spitzer(cut,wcs,x,y)
    good_ids = {id(point) for point in good}
    selected_ids = {id(point) for point in bar[3]} if bar else set()
    flags = [flag for flag in row["flags"].split("; ") if flag not in (
        "No interior ellipticity maximum","Sparse bar interval","Targeted bar isophotes","Review overlay")]
    if reason:
        flags.insert(0,reason)
    elif bar[0]=="B":
        flags.insert(0,"Q1 class B signature; review")
    if profile and replot is None:
        with profile_output.open("w",newline="",encoding="utf-8") as stream:
            writer = csv.DictWriter(stream,fieldnames=[*profile[0],"accepted","selected_bar"])
            writer.writeheader()
            writer.writerows({**p,"x_original_pix":p["x_original_pix"]+ix,
                "y_original_pix":p["y_original_pix"]+iy,"accepted":id(p) in good_ids,
                "selected_bar":id(p) in selected_ids} for p in profile)
    plot_rows = [dict(radius=p["sma_arcsec"],eps=p["ellipticity"],pa=p["pa_sky_deg"],
                      accepted=id(p) in good_ids) for p in profile]
    selected = [p for p,source_point in zip(plot_rows,profile) if id(source_point) in selected_ids]
    low,high = (bar[3][0]["sma_arcsec"],bar[3][-1]["sma_arcsec"]) if bar else (None,None)
    pa = bar[4] if bar else None
    cx = row["fit_x"]-1-ix if row["fit_x"] is not None else None
    cy = row["fit_y"]-1-iy if row["fit_y"] is not None else None
    angle = pixel_angle(wcs,cx,cy,pa) if cx is not None and pa is not None else None
    # The previously published inner centres remain the centre-comparison
    # measurements. Reproject their offsets into the newly fitted bar frame.
    inner = []
    if angle is not None:
        points = load_profile(source/"Profiles"/f"{name}.csv")
        targets = set()
        for kind in ("bar","disc"):
            target = source/"Profiles"/f"{name}_{kind}_targeted.csv"
            if f"Targeted {kind} isophotes" in row["flags"] and target.exists():
                targets.update((p["radius"],p["x"],p["y"]) for p in load_profile(target))
        for point in points:
            if (point["radius"],point["x"],point["y"]) in targets:
                continue
            if point["accepted"] and max(2*scale,.10*row["ref_radius"])<=point["radius"]<=.50*row["ref_radius"]:
                inner.append(dict(x=point["x"]-ix-1,y=point["y"]-iy-1))
        if len(inner)!=row["n_centre"]:
            raise ValueError(f"{name}: saved centre selection differs from published count")
    spread = cut_spread(selected,inner,pa,(cx,cy),angle)
    reference = dict(name=name,plot_x=x,plot_y=y,bar_pa=row["ref_bar"],bar_radius=row["ref_radius"],
        disc_pa=row["ref_disc"],disc_q=1-row["cat_eps"] if row["cat_eps"] is not None else None,
        disc_plot_radius=(row["disc_min"]+row["disc_max"])/2,label="Published reference")
    measured = dict(plot_x=cx if cx is not None else x,plot_y=cy if cy is not None else y,
        show_centre=cx is not None,bar_pa=pa,bar_radius=high,
        disc_pa=row["fit_disc"],disc_q=np.cos(np.deg2rad(row["fit_inc"])) if row["fit_inc"] is not None else None,
        bar_range=(low,high) if bar else (0,0),disc_range=(row["disc_min"],row["disc_max"]),
        cut_spread=spread,cut_angle=angle,cut_centre_points=np.array([(p["x"],p["y"]) for p in inner]),
        bar_selected=selected,bar_grade=bar[0] if bar else "no passing plateau",
        display_half=max(2.25*row["ref_radius"],reference["disc_plot_radius"]*1.17,1.3*(high or 0))/scale)
    plot_comparison(output/"PNG"/f"{name}.png",cut,wcs,scale,reference,measured,plot_rows)
    return dict(**{k:row[k] for k in ("name","id","n_centre")},n_bar=len(selected),n_good=len(good),
                bar_min=low,bar_max=high,fit_radius=high,fit_bar=pa,
                bar_delta=pa_difference(pa,row["ref_bar"]) if pa is not None else None,
                grade=bar[0] if bar else "",peak=bar[2] if bar else None,
                flags="; ".join(flags) or "Review overlay",**spread)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source",type=Path,required=True)
    parser.add_argument("--images",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--workers",type=int,default=8)
    parser.add_argument("--names",nargs="+")
    parser.add_argument("--replot",action="store_true")
    args=parser.parse_args()
    for folder in ("PNG","Q1 bar profiles"):
        (args.output/folder).mkdir(parents=True,exist_ok=True)
    rows=json.loads((args.source/"geometry_results.json").read_text())
    cached = {}
    if args.replot:
        with (args.output/"q1_bar_geometry.csv").open(newline="",encoding="utf-8-sig") as stream:
            cached = {p["name"]:p for p in csv.DictReader(stream)}
    jobs=[(row,args.source,args.images,args.output,cached.get(row["name"])) for row in rows
          if not args.names or row["name"] in args.names]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        results=[]
        for result in pool.map(measure,jobs):
            results.append(result)
            print(f'{len(results)}/{len(jobs)} {result["name"]} {result["grade"]}',flush=True)
    if args.replot:
        return
    with (args.output/"q1_bar_geometry.csv").open("w",newline="",encoding="utf-8-sig") as stream:
        writer=csv.DictWriter(stream,fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)


if __name__=="__main__":
    main()
