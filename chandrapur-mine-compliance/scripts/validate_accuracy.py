"""Measure how often our 2026 maps are right, against points labelled by a person. Owner: Rochan.

    python -m scripts.validate_accuracy label    # opens a labelling page in the browser; every answer is saved at once
    python -m scripts.validate_accuracy score    # precision, recall and overall accuracy from the saved answers

50 random pixels are drawn from each mapped class (water, coal, healthy trees, none of these) inside the five squares
around the mines, then shuffled. The page does not show what the maps say about a point. Because the classes are very
different in size, recall and overall accuracy are weighted by the area of each class (Olofsson et al. 2014).
"""
import config.env_guards  # noqa: F401

import csv
import io
import json
import math
import os
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import numpy as np
import rasterio
from PIL import Image, ImageDraw
from pyproj import Transformer
from rasterio.windows import Window

from src import analyse as A
from src.common import contracts as C

CLASSES = ("water", "coal", "trees", "none")
NAMES = {"water": "Water", "coal": "Coal or coal dust", "trees": "Healthy trees", "none": "None of these"}
PER_CLASS = 50
SEED = 20261216
PORT = 8520
DIR = Path(os.environ.get("VALIDATION_DIR", C.PROJECT_ROOT / "data" / "validation"))
POINTS, LABELS = DIR / "points.csv", DIR / "labels.csv"


def _read_full(name: str) -> np.ndarray:
    with rasterio.open(C.raster_path(name)) as src:
        return src.read(1)


def _strata() -> tuple[dict, np.ndarray]:
    water, fcd, green = _read_full("m2_water"), _read_full("m1_fcd"), _read_full("m1_greenbelt")
    area = np.zeros(water.shape, bool)
    for geom in A._mines():
        w = A._window(geom)
        area[w.row_off:w.row_off + w.height, w.col_off:w.col_off + w.width] = True
    area &= (water != C.CLASS_NODATA) & (green != C.CLASS_NODATA)
    mapped = {"water": area & (water == 1)}
    mapped["coal"] = area & ~mapped["water"] & (fcd != C.FLOAT_NODATA) & (fcd > A.DUST_FCD_MIN)  # the unfiltered rule these points were drawn under
    mapped["trees"] = area & ~mapped["water"] & ~mapped["coal"] & (green == 1)
    mapped["none"] = area & ~mapped["water"] & ~mapped["coal"] & ~mapped["trees"]
    return mapped, fcd


def _draw(mapped: dict, wanted: dict, seed: int, avoid: np.ndarray | None = None) -> list[dict]:
    """wanted: {class: how many points}. Points inside `avoid` are never drawn."""
    rng = np.random.default_rng(seed)
    rows = []
    for name, count in wanted.items():
        mask = mapped[name] if avoid is None else mapped[name] & ~avoid
        flat = np.flatnonzero(mask)
        for i in rng.choice(flat, size=min(count, flat.size), replace=False):
            r, c = divmod(int(i), mask.shape[1])
            rows.append({"row": r, "col": c, "mapped": name, "class_pixels": int(np.count_nonzero(mapped[name]))})
    rng.shuffle(rows)
    return rows


def build_points() -> None:
    mapped, _ = _strata()
    rows = _draw(mapped, {c: PER_CLASS for c in mapped}, SEED)
    DIR.mkdir(parents=True, exist_ok=True)
    with open(POINTS, "w", newline="", encoding="utf-8") as f:
        out = csv.DictWriter(f, fieldnames=["id", "row", "col", "mapped", "class_pixels"])
        out.writeheader()
        out.writerows({"id": n, **p} for n, p in enumerate(rows))


def load_points() -> list[dict]:
    if not POINTS.exists():
        build_points()
    with open(POINTS, newline="", encoding="utf-8") as f:
        return [{"id": int(p["id"]), "row": int(p["row"]), "col": int(p["col"]), "mapped": p["mapped"],
                 "class_pixels": int(p["class_pixels"])} for p in csv.DictReader(f)]


def load_labels() -> dict[int, str]:
    if not LABELS.exists():
        return {}
    with open(LABELS, newline="", encoding="utf-8") as f:
        return {int(r["id"]): r["label"] for r in csv.DictReader(f)}


def save_labels(labels: dict[int, str]) -> None:
    tmp = LABELS.with_suffix(".tmp")
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        out = csv.writer(f)
        out.writerow(["id", "label"])
        out.writerows(sorted(labels.items()))
    os.replace(tmp, LABELS)


# ------------------------------------------------------------------ labelling page
VIEWS = {  # name: (width of the view in pixels of 10 m, bands as R,G,B, stretch)
    "close": (41, [3, 2, 1], 0.22),
    "wide": (161, [3, 2, 1], 0.22),
    "infrared": (41, [7, 3, 2], 0.40),
}


def chip(point: dict, view: str) -> bytes:
    n, bands, top = VIEWS[view]
    win = Window(point["col"] - n // 2, point["row"] - n // 2, n, n)
    with rasterio.open(C.raster_path("s2_live_10b")) as src:
        rgb = src.read(bands, window=win, boundless=True, fill_value=0.0)
    img = np.clip(np.moveaxis(rgb, 0, -1) / top, 0, 1) ** 0.8
    size = 410
    pic = Image.fromarray((img * 255).astype("uint8")).resize((size, size), Image.NEAREST)
    k = size / n
    a, b = (n // 2) * k, (n // 2 + 1) * k
    pad = 3 if view != "wide" else 9
    d = ImageDraw.Draw(pic)
    d.rectangle((a - pad - 1, a - pad - 1, b + pad + 1, b + pad + 1), outline=(0, 0, 0))
    d.rectangle((a - pad, a - pad, b + pad, b + pad), outline=(255, 255, 0), width=2)
    buf = io.BytesIO()
    pic.save(buf, "PNG")
    return buf.getvalue()


PAGE = """<!doctype html><meta charset="utf-8"><title>What is in the yellow box?</title>
<style>
 body{font-family:Segoe UI,system-ui,sans-serif;background:#f3f4f6;color:#111827;margin:0;text-align:center}
 h1{font-size:22px;margin:18px 0 4px} #count{color:#4b5563;margin-bottom:12px}
 .views{display:flex;gap:14px;justify-content:center;flex-wrap:wrap}
 figure{margin:0;background:#fff;padding:8px;border-radius:10px} figure img{width:360px;height:360px;display:block}
 figcaption{font-size:13px;color:#4b5563;padding-top:6px}
 .btns{display:flex;gap:10px;justify-content:center;margin:18px 0 8px;flex-wrap:wrap}
 button{font-size:16px;padding:11px 18px;border-radius:9px;border:1px solid #d1d5db;background:#fff;cursor:pointer}
 button:hover{border-color:#2563eb} button.on{background:#dbeafe;border-color:#2563eb}
 kbd{background:#e5e7eb;border-radius:4px;padding:1px 6px;margin-right:6px;font-size:13px}
 .help{font-size:14px;color:#374151;max-width:900px;margin:10px auto 30px;line-height:1.55;text-align:left}
 a{color:#2563eb} #done{display:none;font-size:20px;margin:60px}
</style>
<div id="work">
 <h1>What is inside the yellow box?</h1><div id="count"></div>
 <div class="views">
  <figure><img id="close"><figcaption>Close up, about 400 m across</figcaption></figure>
  <figure><img id="wide"><figcaption>Zoomed out, about 1.6 km across</figcaption></figure>
  <figure><img id="infrared"><figcaption>Infrared: plants are red, water is dark</figcaption></figure>
 </div>
 <div class="btns" id="btns"></div>
 <div><a id="maps" target="_blank">Open this spot in Google Maps</a> (only if unsure; its photo may be from another year)</div>
 <div class="help"><b>Judge the spot in the middle of the box. Go with your first impression, about 5 seconds each.</b><br>
  <b>Water</b>: lake, pit water, pond, river. Can look blue, green, brown or nearly black. Smooth, and dark in the infrared view.<br>
  <b>Coal or coal dust</b>: black or very dark grey bare ground. Coal piles, coal yards, black roads in a mine.<br>
  <b>Healthy trees</b>: dense green trees or forest, strong red in the infrared view. Crop fields are not trees.<br>
  <b>None of these</b>: fields, grass, scrub, buildings, roads, pale soil or rock.<br>
  <b>Can't tell</b>: use it freely. Those points are left out, which is better than a guess.</div>
</div>
<div id="done"><b>All done, thank you.</b><br>Your answers are saved. You can close this tab and tell Claude you're finished.<br><br>
 <button onclick="i=ids.length-1;show()">Go back and check some</button></div>
<script>
const keys={w:"water",c:"coal",t:"trees",n:"none",u:"unsure"};
const names={water:"Water",coal:"Coal or coal dust",trees:"Healthy trees",none:"None of these",unsure:"Can't tell"};
let ids=[],links={},labels={},i=0,busy=false;
const $=x=>document.getElementById(x);
function show(){
 const fin=i>=ids.length; $("work").style.display=fin?"none":"block"; $("done").style.display=fin?"block":"none";
 if(fin)return;
 const id=ids[i];
 for(const v of ["close","wide","infrared"]) $(v).src=`/chip/${id}/${v}.png`;
 $("count").textContent=`Spot ${i+1} of ${ids.length}  ·  ${Object.keys(labels).length} answered`;
 $("maps").href=links[id];
 for(const b of document.querySelectorAll("#btns button")) b.classList.toggle("on",!!b.dataset.l&&labels[id]===b.dataset.l);
}
async function answer(l){
 if(busy||i>=ids.length)return; busy=true;
 const id=ids[i];
 try{
  const r=await fetch("/label",{method:"POST",body:JSON.stringify({id:id,label:l})});
  if(!r.ok) throw new Error(r.status);
  labels[id]=l; i++; show();
 }catch(e){alert("That answer was not saved. Is the program still running? ("+e+")")}
 busy=false;
}
for(const [k,l] of Object.entries(keys)){
 const b=document.createElement("button"); b.dataset.l=l; b.innerHTML=`<kbd>${k.toUpperCase()}</kbd>${names[l]}`;
 b.onclick=()=>{b.blur();answer(l)}; $("btns").appendChild(b);
}
const back=document.createElement("button"); back.innerHTML="<kbd>&larr;</kbd>Back";
back.onclick=()=>{back.blur();if(i>0){i--;show()}}; $("btns").appendChild(back);
document.addEventListener("keydown",e=>{
 if(e.repeat||e.ctrlKey||e.metaKey||e.altKey)return;
 if(e.key==="ArrowLeft"){if(i>0){i--;show()}return}
 const l=keys[e.key.toLowerCase()]; if(l)answer(l);
});
fetch("/state").then(r=>r.json()).then(s=>{
 ids=s.ids;links=s.links;labels=s.labels;
 i=ids.findIndex(id=>!(id in labels)); if(i<0)i=ids.length; show();
});
</script>
"""


def serve() -> None:
    points = {p["id"]: p for p in load_points()}
    labels = load_labels()
    lock = threading.Lock()
    to_wgs = Transformer.from_crs(C.CRS, 4326, always_xy=True)
    links = {}
    for i, p in points.items():
        lon, lat = to_wgs.transform(C.GRID_BOUNDS[0] + (p["col"] + 0.5) * C.PIXEL_SIZE_M, C.GRID_BOUNDS[3] - (p["row"] + 0.5) * C.PIXEL_SIZE_M)
        links[i] = f"https://www.google.com/maps/@{lat:.6f},{lon:.6f},400m/data=!3m1!1e3"

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def _send(self, body: bytes, kind: str):
            try:
                self.send_response(200)
                self.send_header("Content-Type", kind)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            except ConnectionError:
                pass  # the browser moved on to the next spot before this image finished

        def do_GET(self):
            parts = self.path.strip("/").split("/")
            if self.path == "/":
                self._send(PAGE.encode(), "text/html; charset=utf-8")
            elif self.path == "/state":
                self._send(json.dumps({"ids": sorted(points), "links": links, "labels": labels}).encode(), "application/json")
            elif len(parts) == 3 and parts[0] == "chip" and parts[1].isdigit() and int(parts[1]) in points and parts[2].removesuffix(".png") in VIEWS:
                self._send(chip(points[int(parts[1])], parts[2].removesuffix(".png")), "image/png")
            else:
                self.send_error(404)

        def do_POST(self):
            try:
                data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                i, label = int(data["id"]), data["label"]
                if self.path != "/label" or i not in points or label not in (*CLASSES, "unsure"):
                    raise ValueError
            except (ValueError, KeyError, TypeError):
                self.send_error(400)
                return
            with lock:
                labels[i] = label
                save_labels(labels)
            self._send(b"{}", "application/json")

    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    url = f"http://127.0.0.1:{PORT}"
    print(f"Labelling page: {url}   ({len(labels)} of {len(points)} answered)   Ctrl+C to stop.", flush=True)
    if not os.environ.get("NO_BROWSER"):
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


# ------------------------------------------------------------------ results
def _wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    p = k / n
    mid, half = p + z * z / (2 * n), z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (mid - half) / (1 + z * z / n), (mid + half) / (1 + z * z / n)


def score() -> None:
    points, labels = load_points(), load_labels()
    used = [p for p in points if labels.get(p["id"]) in CLASSES]
    unsure = sum(labels.get(p["id"]) == "unsure" for p in points)
    print(f"{len(labels)} of {len(points)} points answered, {unsure} marked can't tell, {len(used)} used\n")
    if not used:
        return
    pixels = {p["mapped"]: p["class_pixels"] for p in points}
    counts = np.zeros((4, 4), int)  # rows: what our map says, columns: what the person said
    for p in used:
        counts[CLASSES.index(p["mapped"]), CLASSES.index(labels[p["id"]])] += 1
    print("our map says \\ person says".ljust(28) + "".join(c.rjust(8) for c in CLASSES))
    for i, c in enumerate(CLASSES):
        print(c.ljust(28) + "".join(str(v).rjust(8) for v in counts[i]))

    n = counts.sum(1)
    weight = np.array([pixels.get(c, 0) for c in CLASSES], float)
    weight[n == 0] = 0
    weight /= weight.sum()
    share = weight[:, None] * counts / np.maximum(n, 1)[:, None]
    print("\nclass               when we say it, we are right (95% range)    of what is really there, we find")
    for i, c in enumerate(CLASSES):
        if n[i] == 0:
            print(f"{NAMES[c]:20s}no points answered yet")
            continue
        lo, hi = _wilson(counts[i, i], n[i])
        real = share[:, i].sum()
        recall = f"{100 * share[i, i] / real:5.0f}%" if real else "    -"
        print(f"{NAMES[c]:20s}{100 * counts[i, i] / n[i]:5.0f}%  ({100 * lo:.0f}-{100 * hi:.0f}%, {n[i]} points)              {recall}")
    print(f"\noverall, weighted by area: {100 * np.trace(share):.0f}%")


# ------------------------------------------------------------------ fresh check of the small-patch filter
FRESH_SEED = 20261217


def use_fresh_files() -> None:
    """Point this script at a separate set of points, drawn for the small-patch check, and make them if they do not exist."""
    global POINTS, LABELS
    POINTS, LABELS = DIR / "fresh_points.csv", DIR / "fresh_labels.csv"
    if POINTS.exists():
        return
    mapped, _ = _strata()
    old = np.zeros(mapped["coal"].shape, bool)
    for p in load_points_from(DIR / "points.csv"):
        old[max(p["row"] - 5, 0):p["row"] + 6, max(p["col"] - 5, 0):p["col"] + 6] = True  # not on or next to a point already labelled
    rows = _draw(mapped, {c: PER_CLASS for c in mapped}, FRESH_SEED, avoid=old)
    with open(POINTS, "w", newline="", encoding="utf-8") as f:
        out = csv.DictWriter(f, fieldnames=["id", "row", "col", "mapped", "class_pixels"])
        out.writeheader()
        out.writerows({"id": n, **p} for n, p in enumerate(rows))


def load_points_from(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return [{"row": int(p["row"]), "col": int(p["col"])} for p in csv.DictReader(f)]


def score_fresh() -> None:
    """Of the fresh coal points: how many are really coal with no filter, and how many with the filter on."""
    use_fresh_files()
    print("ALL FOUR CLASSES, FRESH POINTS (coal drawn from the rule without the filter)\n")
    score()
    print("\n\nCOAL: WITHOUT AND WITH THE SMALL-PATCH FILTER\n")
    points, labels = load_points(), load_labels()
    coal = [p for p in points if p["mapped"] == "coal" and labels.get(p["id"]) in CLASSES]
    unsure = sum(labels.get(p["id"]) == "unsure" for p in points if p["mapped"] == "coal")
    if not coal:
        print("no fresh coal points answered yet")
        return
    fcd = _read_full("m1_fcd")
    kept = A.dust_mask(fcd)
    print(f"{len(coal)} fresh coal points used, {unsure} marked can't tell\n")
    print("rule".ljust(34) + "points kept".rjust(12) + "really coal".rjust(13) + "right when flagged (95% range)".rjust(36) + "real coal kept".rjust(16))
    real_all = sum(labels[p["id"]] == "coal" for p in coal)
    for name, subset in (("no filter (before)", coal), (f"patches of {A.DUST_MIN_PATCH_PX}+ px (now)", [p for p in coal if kept[p["row"], p["col"]]])):
        ok = sum(labels[p["id"]] == "coal" for p in subset)
        if not subset:
            print(name.ljust(34) + "0".rjust(12))
            continue
        lo, hi = _wilson(ok, len(subset))
        print(name.ljust(34) + str(len(subset)).rjust(12) + str(ok).rjust(13)
              + f"{100 * ok / len(subset):.0f}% ({100 * lo:.0f}-{100 * hi:.0f}%)".rjust(36) + f"{ok}/{real_all}".rjust(16))


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) == 2 else ""
    if command == "label":
        serve()
    elif command == "score":
        score()
    elif command == "label-fresh":
        use_fresh_files()
        serve()
    elif command == "score-fresh":
        score_fresh()
    else:
        sys.exit("usage: python -m scripts.validate_accuracy label | score | label-fresh | score-fresh")
