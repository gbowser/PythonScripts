"""Run with path to spitzer_peak_shoulders and --download, then without flag."""
import sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
import numpy as np
import requests
from astropy.io import fits
from astropy.wcs import WCS
from astropy import units as u
from scipy import ndimage as ndi

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"DR1/galaxy_cutouts"))
from Galaxy_image_remote import download_cutout, autostretch

base = Path(sys.argv[1])
inputs = base/"VIS_Y_J"
out = base/"VIS_H_Y_J"
(inputs/"fits").mkdir(exist_ok=True, parents=True)
out.mkdir(exist_ok=True)
master = pd.read_csv(base/"projected_geometry/master_geometry.csv").merge(
    pd.read_csv(base/"three_panel_manifest.csv")[["galaxy","field_arcsec"]],on="galaxy")
master["tile"] = master.euclid_vis_fits.str.extract(r"VIS_(\d+)")[0]
bands = ["VIS","H","Y","J"]


def path(row,b):
    if b in ("VIS","H"):
        return Path(getattr(row,"euclid_"+b.lower()+"_fits"))
    return inputs/"fits"/f"{row.galaxy}_DR1_R2_{b}_{row.tile}.fits"


def cloud(row,b,item,dest):
    """Read only the rows spanning the cutout from the public IRSA mirror."""
    import time
    url = f"https://nasa-irsa-euclid-dr1.s3.amazonaws.com/dr1/MER/{row.tile}/NISP/{item.file_name}"

    def block(start,end):
        for attempt in range(5):
            try:
                with requests.get(url,headers={"Range":f"bytes={start}-{end-1}"},stream=True,
                                  timeout=(15,60)) as response:
                    if response.status_code!=206 or not response.headers.get("Content-Range","").startswith(f"bytes {start}-{end-1}/"):
                        raise ValueError("Invalid byte range")
                    data = response.content
                    if len(data)!=end-start:
                        raise ValueError("Short byte range")
                    return data
            except (requests.RequestException,ValueError):
                if attempt==4:
                    raise
                time.sleep(2**attempt)
    raw = block(0,28800)
    header = fits.Header.fromstring(raw,sep="")
    offset = len(header.tostring())
    assert header["BITPIX"]==-32 and header["NAXIS"]==2 and header["FILTER"]=="NIR_"+b
    assert header.get("BSCALE",1)==1 and header.get("BZERO",0)==0
    width,height = header["NAXIS1"],header["NAXIS2"]
    cx,cy = np.rint(WCS(header).celestial.world_to_pixel_values(row.ra_deg,row.dec_deg)).astype(int)
    half = int(np.ceil((row.field_arcsec+16)*5))
    x0,x1 = max(0,cx-half),min(width,cx+half+1)
    y0,y1 = max(0,cy-half),min(height,cy+half+1)
    assert x0<x1 and y0<y1
    array = np.empty((y1-y0,x1-x0),dtype=">f4")
    def rows(y):
        stop = min(y+96,y1)
        data = block(offset+4*y*width,offset+4*stop*width)
        array[y-y0:stop-y0] = np.frombuffer(data,dtype=">f4").reshape(-1,width)[:,x0:x1]
    with ThreadPoolExecutor(5) as pool:
        list(pool.map(rows,range(y0,y1,96)))
    header["CRPIX1"] -= x0
    header["CRPIX2"] -= y0
    for key in ["CHECKSUM","DATASUM","EXTNAME"]:
        header.pop(key,None)
    header.add_history("IRSA DR1 crop of "+item.file_name)
    fits.writeto(dest,array,header,checksum=True)
    print("IRSA",dest.name,array.shape)


if "--download" in sys.argv:
    query = """SELECT tile_index,filter_name,file_name,file_path FROM dr1.mosaic_product
    WHERE release_name='DR1_R2' AND product_type='DpdMerBksMosaic'
    AND category='SCIENCE' AND filter_name IN ('NIR_Y','NIR_J')
    AND tile_index IN ("""+",".join(master.tile)+")"
    meta = inputs/"esa_products.csv"
    if not meta.exists():
        response = requests.post("https://eas.esac.esa.int/tap-server/tap/sync",
            data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=query),timeout=60)
        print(response.status_code,response.text[:300])
        response.raise_for_status()
        assert "tile_index" in response.text and "fits" in response.text
        meta.write_bytes(response.content)
    products = pd.read_csv(meta,dtype=str)
    print(products.shape)

    def fetch(job):
        row,b = job
        dest = path(row,b)
        if dest.exists():
            return
        item = products[(products.tile_index==row.tile)&(products.filter_name=="NIR_"+b)].iloc[0]
        if "--cloud" in sys.argv:
            cloud(row,b,item,dest)
            return
        params = dict(filepath=item.file_path+"/"+item.file_name,collection="NISP",tileindex=row.tile,
            POS=f"CIRCLE,{row.ra_deg},{row.dec_deg},{(row.field_arcsec+16)/7200}")
        try:
            download_cutout(params,dest)
            h = fits.getheader(dest)
            print(dest.name,h["FILTER"],h["NAXIS1"])
        except Exception as e:
            print(dest.name,str(e)[:200])
    jobs = [(row,b) for row in master.itertuples() for b in ("Y","J")]
    if "--cloud" in sys.argv:
        jobs = [(row,b) for row,b in jobs if row.galaxy+b in sys.argv]
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(fetch,jobs))
    missing = [path(row,b).name for row,b in jobs if not path(row,b).exists()]
    if missing:
        raise SystemExit(f"Missing cutouts: {missing}")
    sys.exit()

import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

plt.rcParams.update({"path.simplify":False,"font.size":11,"axes.spines.top":False,
                     "axes.spines.right":False,"pdf.compression":6})
colours = {"VIS":"#164778","H":"#a33880","Y":"#c35617","J":"#008477"}
previous = pd.read_csv(base/"projected_profiles/native_profiles.csv")
previous = previous[previous.band=="euclid_vis"]
checks, frames = [], []


def process(row,b,centre,ax):
    data,h = fits.getdata(path(row,b),0,header=True)
    assert str(h["FILTER"]) in (b,"NIR_"+b,"VIS_"+b)
    data = data.astype("f")
    w = WCS(h).celestial
    x,y = np.round(w.world_to_pixel(centre)).astype(int)
    scale = np.sqrt(abs(np.linalg.det(w.pixel_scale_matrix)))*3600
    assert abs(scale-.1)<.001
    info = dict(galaxy=row.galaxy,band=b,tile=row.tile,source=str(path(row,b)),
                archive="IRSA" if any("IRSA" in str(v) for v in h.get("HISTORY",[])) or "IRSA" in path(row,b).name else "ESA",
                centre_ra=centre.ra.deg,centre_dec=centre.dec.deg,x0=x,y0=y,
                centre_value=data[y,x],pixel_arcsec=scale,unit=h["BUNIT"],
                radius_arcsec=row.projected_radius_arcsec,pa_deg=row.bar_pa_deg,
                width_arcsec=row.euclid_vis_width_arcsec,field_arcsec=row.field_arcsec)
    # Screen connected zero regions near the nucleus, with 4-neighbour connectivity.
    zero = data==0
    labels,n = ndi.label(zero)
    ids = np.unique(labels[y-55:y+56,x-55:x+56])
    counts = np.bincount(labels.ravel())
    key = max(ids[ids>0],key=lambda i:counts[i],default=0)
    info["nearby_zero_pixels"] = counts[key] if key else 0
    if key and counts[key]>=1000:
        yy,xx = np.where(labels==key)
        dx,dy = (xx-x)*scale,(yy-y)*scale
        a,c,d = np.linalg.lstsq(np.c_[2*dx,2*dy,np.ones(len(dx))],dx*dx+dy*dy,rcond=None)[0]
        radius = np.sqrt(d+a*a+c*c)
        info.update(circle_radius=radius,radial_scatter=np.std(np.hypot(dx-a,dy-c)),
                    centre_miss=abs(np.hypot(a,c)-radius))
    del labels,zero
    grid = np.linspace(-.5,.5,900)*row.field_arcsec
    gx,gy = w.world_to_pixel(centre.spherical_offsets_by(-grid*u.arcsec,grid[:,None]*u.arcsec))
    data[data==0] = np.nan
    view = ndi.map_coordinates(data,[gy,gx],order=1,cval=np.nan)
    ax.imshow(autostretch(view),origin="lower",cmap="gray",vmin=0,vmax=1)
    ax.set_title("Euclid "+b,fontsize=14,weight="bold",pad=9)
    ax.axis("off")
    R = row.projected_radius_arcsec
    pa = np.deg2rad(row.bar_pa_deg)
    s,c = np.sin(pa),np.cos(pa)
    r = np.arange(int(1.2*R/.1)+1)*.1
    along = np.r_[-r[:0:-1],r]
    n = int(row.width_pixels)
    assert n == 3 and np.isclose(row.euclid_vis_width_arcsec,3*scale,rtol=.005)
    across = np.array([-1.,0.,1.])[:,None]*(row.euclid_vis_width_arcsec/3)
    sky = centre.spherical_offsets_by((along*s+across*c)*u.arcsec,
                                      (along*c-across*s)*u.arcsec)
    px,py = w.world_to_pixel(sky)
    values = ndi.map_coordinates(data,[py,px],order=1,cval=np.nan)
    line = values.mean(axis=0)
    for direction,side in [("minus",line[len(r)-1::-1]),("plus",line[len(r)-1:])]:
        good = np.flatnonzero(np.isfinite(side))
        info[direction+"_first_valid_arcsec"] = r[good[0]] if good.size else np.nan
    if b=="VIS":
        old = previous[previous.galaxy==row.galaxy]
        original = np.r_[old.minus.values[:0:-1],old.plus.values]
        np.testing.assert_allclose(line,original,rtol=2e-5,atol=1e-6)
    folded = (line[len(r)-1::-1]+line[len(r)-1:])/2
    window = folded[(r/R>=.5)&(r/R<=.9)]
    ref = np.nanmedian(window) if np.isfinite(window).any() else np.nan
    if not ref>0:
        ref = np.nan
    info.update(valid_bar_fraction=np.isfinite(line[abs(along)<=R]).mean(),
                centre_aperture_valid=np.isfinite(line[len(r)-1]),
                minus_end_valid=np.isfinite(line[np.argmin(abs(along+R))]),
                plus_end_valid=np.isfinite(line[np.argmin(abs(along-R))]),
                reference=ref,reference_pairs=np.isfinite(window).sum(),width_samples=n)
    checks.append(info)
    print(row.galaxy,b,info["centre_value"],info["nearby_zero_pixels"],
          info.get("circle_radius"),info["valid_bar_fraction"])
    frames.append(pd.DataFrame(dict(galaxy=row.galaxy,band=b,signed_arcsec=along,
        r_over_bar=along/R,intensity=line,unit=h["BUNIT"],relative=line/ref,
        width_pixels=n,width_arcsec=row.euclid_vis_width_arcsec,
        valid_fraction=np.isfinite(values).mean(axis=0))))
    return along/R,line/ref


def profile(ax,curves,b):
    for key in ("VIS",b):
        x,y = curves[key]
        ax.plot(x,y,color=colours[key],lw=1.1,label="Euclid "+key)
    ax.set_yscale("log")
    ax.set_xlim(-1.2,1.2)
    ax.set_xticks([-1,-.5,0,.5,1])
    for loc in [-1,0,1]:
        ax.axvline(loc,color="#8693a4",ls="--" if loc else "-",lw=.8)
    ax.set_ylabel("Relative intensity")
    ax.grid(alpha=.14)
    ax.legend(frameon=False,fontsize=9,loc="upper left")


if "--partial" in sys.argv:
    for row in master.itertuples():
        w = WCS(fits.getheader(path(row,"VIS"))).celestial
        centre = w.pixel_to_world(row.euclid_vis_x0,row.euclid_vis_y0)
        for b in bands:
            if path(row,b).exists():
                fig,ax = plt.subplots()
                process(row,b,centre,ax)
                plt.close(fig)
    sys.exit()

assert all(path(row,b).exists() for row in master.itertuples() for b in bands)

for folder in ["images","profiles"]:
    (out/folder).mkdir(exist_ok=True)
A4 = (11.6929,8.2677)
overview,grid = plt.subplots(6,3,figsize=(16.54,16.54),layout="constrained",sharex=True)
overview.suptitle("Euclid DR1   •   Native bar profiles   •   3-pixel strips (0.30″)",fontsize=18,weight="bold")
with PdfPages(out/"Euclid VIS H Y J images.pdf") as images, PdfPages(out/"Euclid VIS H Y J profiles.pdf") as book:
    pages = []
    for j,row in enumerate(master.itertuples()):
        w = WCS(fits.getheader(path(row,"VIS"))).celestial
        centre = w.pixel_to_world(row.euclid_vis_x0,row.euclid_vis_y0)
        fig,axs = plt.subplots(1,4,figsize=A4)
        fig.subplots_adjust(left=.025,right=.975,wspace=.05,bottom=.16,top=.82)
        fig.text(.5,.78,row.galaxy,ha="center",weight="bold",fontsize=23)
        fig.text(.5,.25,f"Field {row.field_arcsec:.1f}″   •   North up, east left   •   Independent display stretches",
                 ha="center",color="#34455a")
        curves = {b:process(row,b,centre,ax) for b,ax in zip(bands,axs)}
        fig.savefig(out/"images"/(row.galaxy+".png"),dpi=240)
        images.savefig(fig,dpi=240)
        plt.close(fig)
        fig,axs = plt.subplots(3,1,figsize=A4,layout="constrained",sharex=True)
        fig.suptitle(f"{row.galaxy}    •    3-pixel strip (0.30″)    •    PA {row.bar_pa_deg:g}°    •    Bar radius {row.projected_radius_arcsec:g}″",
                     weight="bold",fontsize=16)
        for i,b in enumerate(bands[1:]):
            profile(axs[i],curves,b)
            profile(grid[j,i],curves,b)
            grid[j,i].set_title(row.galaxy+"    /    VIS and "+b,fontsize=11,weight="bold")
            valid = np.isfinite(curves[b][1])
            if not valid.all():
                for ax in [axs[i],grid[j,i]]:
                    ax.text(.98,.92,"Gaps in "+b if valid.any() else "No normalisable "+b,
                            ha="right",va="top",transform=ax.transAxes,color="#963b23",fontsize=9)
        axs[-1].set_xlabel("Signed distance along bar / bar radius")
        fig.savefig(out/"profiles"/(row.galaxy+".png"),dpi=180)
        pages.append(fig)
    for ax in grid[-1]:
        ax.set_xlabel("Signed distance along bar / bar radius")
    overview.savefig(out/"profiles/comparison.png",dpi=175)
    book.savefig(overview)
    for fig in pages:
        book.savefig(fig)
        plt.close(fig)
    plt.close(overview)
pd.concat(frames).to_csv(out/"native_profiles.csv",index=False)
pd.DataFrame(checks).to_csv(out/"coverage.csv",index=False)
(out/"README.md").write_text("""# Euclid DR1_R2 projected bar comparisons
Reproduce with Euclid/comparisons/vis_y_j.py and the parent folder as argument,
first with --download then without. ESA MER background-subtracted science
cutouts. VIS and H paths come from projected_geometry/master_geometry.csv.
See ../VIS_Y_J/esa_products.csv and coverage.csv for provenance. For interrupted
ESA transfers use --download --cloud NGC1291Y (replace the identifier as
needed) for the matching IRSA mosaic. First valid distances in coverage.csv
are the innermost complete aperture samples on each side, in arcseconds.
Images use the same sky field in all bands and independent AutoSTF display
stretches. H, Y and J are each compared with VIS.
All profiles use the adopted VIS sky position, including the transferred
NGC1808 position. Signed distances follow the adopted projected PA towards
the positive end. Dashed lines indicate catalogue bar ends. Native 0.1″ steps,
0.30″ full strip. Average three bilinear samples at offsets −1, 0 and +1
mosaic pixel across the bar. No extra sky subtraction,
PSF smoothing, deprojection, source masks or gap filling. Exact zeros and
nonfinite samples invalidate the affected aperture, conservatively.
For relative intensity both sides use the median of available opposite-side
means at 0.5–0.9 bar radii, separately per band. This anchors the curves over
that region. Raw intensity retains FITS units. Nonpositive points cannot be
shown on logarithmic axes. Differences may include PSF and registration effects.
Coverage records the nearest input pixel at the nucleus and full aperture
availability separately. The largest 4-connected zero region touching a
±5.5″ box is counted. For at least 1000 pixels the algebraic circle radius,
radial scatter and absolute miss distance to the nucleus are in arcseconds.
A fit to a broad hole or irregular shape is not evidence of a circular arc.
""",encoding="utf8")
