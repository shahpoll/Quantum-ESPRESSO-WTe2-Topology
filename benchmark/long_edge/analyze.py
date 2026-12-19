"""Validate the +1% spinor model before interpreting the long-edge termination."""
import argparse
import csv
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re

import numpy as np

SEED = "p010_long"
N = 44
EF = 1.9745585571368112
PAIR = [27, 28]  # Model ranks 28 and 29 correspond to QE ranks 124 and 125 after excluding 96 bands.
MATCHED_HASH = "214483548ea737da88e86f633cebce4145039620671d5a3a907730700c54720e"
MAP_HASH = "51e42d9978d1650a010203a2d3e3c0b01a9fcb089e0f999747f08e6526d885f5"

def checked_rows(path, sha):
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError(f"Unexpected +1% DFT reference: {path}")
    with path.open() as f:
        return list(csv.DictReader(f, delimiter="\t"))

def read_hoppings(hr, ws):
    """Apply both the real-space point weights and orbital-pair WS translations."""
    with hr.open() as f:
        next(f)
        n, nr = int(next(f)), int(next(f))
        deg = []
        while len(deg) < nr:
            deg.extend(map(int,next(f).split()))
        data = np.loadtxt(f).reshape(nr,n*n,7)
    if len(deg) != nr or min(deg) < 1 or not np.isfinite(data).all():
        raise ValueError("Invalid Hamiltonian blocks")
    raw = {}
    for block, d in zip(data,deg):
        r = tuple(block[0,:3].astype(int))
        i,j = block[:,3:5].astype(int).T-1
        if (not np.all(block[:,:3] == r) or r in raw or min(i.min(),j.min()) < 0 or
            max(i.max(),j.max()) >= n or np.unique(i*n+j).size != n*n):
            raise ValueError("Invalid translation or orbital indices")
        h = np.empty((n,n),complex)
        h[i,j] = (block[:,5] + 1j*block[:,6])/d
        raw[r] = h
    result = defaultdict(lambda: np.zeros((n,n),complex))
    seen = set()
    with ws.open() as f:
        if "use_ws_distance=.true." not in next(f).lower().replace(" ",""):
            raise ValueError("Expected Wannier90 pair-specific translation file")
        for line in f:
            if not line.strip():
                continue
            x,y,z,i,j = map(int,line.split())
            key = (x,y,z,i,j)
            m = int(next(f))
            if key in seen or (x,y,z) not in raw or not (1 <= i <= n and 1 <= j <= n and m > 0):
                raise ValueError("Invalid WS translation record")
            seen.add(key)
            el = raw[x,y,z][i-1,j-1]/m
            for _ in range(m):
                u,v,w = map(int,next(f).split())
                # All comparisons and ribbons have kz=0; sum normal translations.
                result[x+u,y+v][i-1,j-1] += el
    if len(seen) != nr*n*n:
        raise ValueError("Missing WS translations")
    for (x,y),h in list(result.items()):
        if (-x,-y) not in result or np.max(abs(h-result[-x,-y].conj().T)) > 4e-6:
            raise ValueError("Unpaired hoppings or broken Hermiticity")
    return dict(result)

def spectrum(hops, points):
    points = np.asarray(points)
    r = np.array(list(hops))
    blocks = np.stack(list(hops.values()))
    n = blocks.shape[1]
    out = []
    for start in range(0,len(points),32):
        phases = np.exp(2j*np.pi*points[start:start+32]@r.T)
        hk = (phases@blocks.reshape(len(r),-1)).reshape(-1,n,n)
        if np.max(abs(hk-hk.conj().transpose(0,2,1))) > 4e-5:
            raise ValueError("Non-Hermitian Bloch spectrum")
        out.append(np.linalg.eigvalsh(hk))
    return np.concatenate(out)

def read_centres():
    tail = Path(SEED+".wout").read_text().rsplit("Final State",1)[-1]
    pat = r"WF centre and spread\s+(\d+)\s+\(\s*([^)]+)\)\s+([\d.Ee+-]+)"
    rows = re.findall(pat,tail)
    if [int(r[0]) for r in rows] != list(range(1,N+1)):
        raise ValueError("Missing final Wannier centres")
    centres = np.array([[float(t) for t in xyz.split(",")] for _,xyz,_ in rows])
    spreads = np.array([float(r[2]) for r in rows])
    if not np.isfinite(centres).all() or not np.isfinite(spreads).all() or min(spreads) < 0:
        raise ValueError("Invalid final centres or spreads")
    return centres,spreads

def metrics(delta):
    delta = np.asarray(delta)*1000
    return dict(n=len(delta),rms_meV=float(np.sqrt(np.mean(delta**2))),
                max_abs_meV=float(np.max(abs(delta))),p95_abs_meV=float(np.percentile(abs(delta),95)))

def extrema(e):
    return [1000*(e[:,1].min()-e[:,0].max()),1000*(e[:,1]-e[:,0]).min()]

def save(name,obj):
    Path(name).write_text(json.dumps(obj,indent=2,allow_nan=False)+"\n")

def validate(hops, reference):
    # Independent internal check on Wannier90's own path, at and away from Gamma.
    path_k = np.loadtxt(SEED+"_band.kpt",skiprows=1,ndmin=2)
    native = np.loadtxt(SEED+"_band.dat")[:,1].reshape(N,len(path_k)).T
    native_error = np.max(abs(spectrum(hops,path_k[:,:2])-native))*1000
    rows = [r for r in checked_rows(reference,MATCHED_HASH) if r["strain_tag"]=="p010"]
    k = np.array([[float(r[s]) for s in ("kx_frac","ky_frac")] for r in rows])
    dft = np.array([[float(r[s]) for s in ("band124_eV","band125_eV")] for r in rows])
    if len(rows)!=2175 or len(np.unique(k,axis=0))!=2175 or not np.isfinite(dft).all():
        raise ValueError("Incomplete reference")
    wan = spectrum(hops,k)[:,PAIR]
    training = np.all(np.isclose(k*[12,6],np.rint(k*[12,6]),atol=1e-8,rtol=0),axis=1)
    if not training.any() or training.all():
        raise ValueError("Incorrect separation of mesh and held-out momenta")
    hold = ~training
    err = wan-dft
    groups = {}
    near = []
    for j,name in enumerate(("valence","conduction")):
        mask = hold & (abs(dft[:,j]-EF)<=0.30)
        if mask.sum()<20:
            raise ValueError("Insufficient near-edge holdouts")
        score = metrics(err[mask,j])
        near.append(score)
        groups[name] = dict(near_edge=score,all_held_out=metrics(err[hold,j]),training=metrics(err[training,j]))
    centre,spread = read_centres()
    log = Path(SEED+".wout").read_text().lower()
    dis = "disentanglement convergence criteria satisfied" in log
    loc = "wannierisation convergence criteria satisfied" in log
    checks = dict(native_band_max_below_0p1_meV=bool(native_error<0.1),disentanglement=dis,localization=loc,
                  near_edge_rms_at_most_5_meV=all(g["rms_meV"]<=5 for g in near),
                  near_edge_max_at_most_10_meV=all(g["max_abs_meV"]<=10 for g in near),
                  both_gap_errors_at_most_10_meV=bool(max(abs(np.subtract(extrema(wan),extrema(dft))))<=10))
    result = dict(passed=all(checks.values()),checks=checks,native_path_points=len(path_k),
                  native_max_meV=float(native_error),held_out=int(hold.sum()),
                  reference_fermi_eV=EF,window_halfwidth_eV=0.30,by_band=groups,
                  gaps_order=["indirect","minimum_direct"],wannier_gaps_meV=extrema(wan),dft_gaps_meV=extrema(dft),
                  valence_conduction_direct_k_dft=k[[np.argmax(dft[:,0]),np.argmin(dft[:,1]),np.argmin(dft[:,1]-dft[:,0])]].tolist(),
                  valence_conduction_direct_k_wannier=k[[np.argmax(wan[:,0]),np.argmin(wan[:,1]),np.argmin(wan[:,1]-wan[:,0])]].tolist(),
                  max_spread_A2=float(spread.max()),total_spread_A2=float(spread.sum()))
    save("validation.json",result)
    np.savetxt("validation-points.tsv",np.column_stack((k,training,dft,wan)),delimiter="\t",comments="",
               header="kx\tky\ttraining\tDFT_v_eV\tDFT_c_eV\tWannier_v_eV\tWannier_c_eV")

def ribbon_matrix(hops, ky, width, home_offset):
    """Cut between whole short-axis layers referenced to the actual WF centres."""
    n = len(home_offset)
    by_dx = defaultdict(lambda: np.zeros((n,n),complex))
    gauge = home_offset[None,:]-home_offset[:,None]
    for (x,y),h in hops.items():
        for shift in np.unique(gauge):
            mask = gauge==shift
            by_dx[x+shift][mask] += np.exp(2j*np.pi*y*ky)*h[mask]
    matrix = np.zeros((width,n,width,n),complex)
    for dx,h in by_dx.items():
        for i in range(max(0,-dx),min(width,width-dx)):
            matrix[i,:,i+dx,:] += h
    matrix = matrix.reshape(width*n,width*n)
    if np.max(abs(matrix-matrix.conj().T))>4e-5:
        raise ValueError("Non-Hermitian ribbon")
    return matrix

def profiles(e,vec,width):
    # Within degenerate eigenspaces choose a left/right-resolving basis.
    n = vec.shape[0]//width
    intervals = np.split(np.arange(len(e)),np.where(np.diff(e)>1e-7)[0]+1)
    for ids in intervals:
        if len(ids)>1:
            sub = vec[:,ids]
            left,right = sub[:3*n],sub[-3*n:]
            _,rotation = np.linalg.eigh(left.conj().T@left-right.conj().T@right)
            vec[:,ids] = sub@rotation
    layer = (abs(vec.reshape(width,n,-1))**2).sum(axis=1)
    if not np.allclose(layer.sum(axis=0),1):
        raise ValueError("Ribbon probabilities failed normalization")
    return layer

def ribbons(hops,map_path):
    from scipy.linalg import eigh
    valid = json.loads(Path("validation.json").read_text())
    if not valid["passed"]:
        raise ValueError("Bulk validation failed")
    rows = checked_rows(map_path,MAP_HASH)
    centre,_ = read_centres()
    # Termination at x/a = -1/4 and W-1/4; both W/Te centre rows at 0 and 1/2 are included.
    home_offset = np.floor(centre[:,0]/(6.6497778042*0.529177210903)+0.25).astype(int)
    tol = max(valid["by_band"][s]["near_edge"]["max_abs_meV"] for s in ("valence","conduction"))/1000
    records,stable = [],[]
    for row in rows:
        ky = float(row["ky_frac"])
        kx = np.arange(1024)/1024
        pair = spectrum(hops,np.column_stack((kx,np.full_like(kx,ky))))[:,PAIR]
        levels = lambda a: np.array([a[:,0].max(),a[:,1].min()])
        v,c = levels(pair)
        mesherr = max(abs(levels(pair)-levels(pair[::2])))
        dv,dc = float(row["valence_eV"]),float(row["conduction_eV"])
        margin = max(0.001,tol,mesherr)
        projected_ok = max(abs(v-dv),abs(c-dc))<=0.010 and mesherr<=0.001
        previous = []
        for w in (24,40,64):
            H = ribbon_matrix(hops,ky,w,home_offset)
            e,vec = eigh(H,subset_by_value=(EF-.30,EF+.30),driver="evr",check_finite=False)
            if len(e)==0:
                previous = []
                continue
            layers = profiles(e,vec,w)
            current = []
            for i,en in enumerate(e):
                p = layers[:,i]
                left,right,core = p[:3].sum(),p[-3:].sum(),p[w//3:w-w//3].sum()
                edge = "left" if left>=right else "right"
                weight = max(left,right)
                clearance = min(en-max(v,dv),min(c,dc)-en)
                isolated = bool(projected_ok and clearance>margin)
                localized = bool(weight>=0.5 and core<=0.05)
                item = dict(ky=ky,width=w,energy_eV=float(en),left=float(left),right=float(right),middle=float(core),
                            edge=edge,weight=float(weight),localized=localized,isolated=isolated,
                            clearance_meV=float(1000*clearance),model_v_eV=float(v),model_c_eV=float(c),
                            dft_v_eV=dv,dft_c_eV=dc,transverse_change_meV=float(1000*mesherr))
                records.append(item)
                if localized and isolated:
                    current.append(item)
            # One-to-one matching by energy on the same edge. Check the two largest widths.
            if w==64:
                candidates = sorted((abs(a["energy_eV"]-b["energy_eV"]),i,j)
                                    for i,a in enumerate(current) for j,b in enumerate(previous)
                                    if a["edge"]==b["edge"] and abs(a["weight"]-b["weight"])<=0.05)
                used_i,used_j = set(),set()
                for diff,i,j in candidates:
                    if diff<=0.002 and i not in used_i and j not in used_j:
                        stable.append(dict(**current[i],width_shift_meV=1000*diff,
                                           weight_at_40=previous[j]["weight"]))
                        used_i.add(i)
                        used_j.add(j)
            previous = current
        print(f"Completed ky={ky:.8f}",flush=True)
    if records:
        with Path("ribbon-states.tsv").open("w") as f:
            writer = csv.DictWriter(f,records[0].keys(),delimiter="\t",lineterminator="\n")
            writer.writeheader()
            writer.writerows(records)
    save("ribbon.json",dict(widths=[24,40,64],stations=len(rows),energy_window_eV=[EF-.30,EF+.30],
                            termination_short_fraction=-0.25,converged_isolated_states=stable,
                            state_records=len(records)))

if __name__=="__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("stage",choices=["validate","ribbon"])
    ap.add_argument("--reference",type=Path,default=Path(__file__).resolve().parents[1] / "data" / "matched-band-edges.tsv")
    ap.add_argument("--map",type=Path,default=Path(__file__).resolve().with_name("projected-p010.tsv"))
    args = ap.parse_args()
    hops = read_hoppings(Path(SEED+"_hr.dat"),Path(SEED+"_wsvec.dat"))
    if next(iter(hops.values())).shape!=(N,N):
        raise ValueError("Expected 44 spinor functions")
    if args.stage=="validate":
        validate(hops,args.reference)
    else:
        ribbons(hops,args.map)
