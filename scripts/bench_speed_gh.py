import builtins
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ.setdefault("MANGA_FILES_DIR", ROOT)

import manga

import cv2
from manga import MangaTranslator

OUT = os.environ.get("SPEED_OUT", "/tmp/speed.json")
IMGS = ["img6.jpg", "img2.webp", "4e2e77.webp"]
report = {"extract": {}, "clean": {}, "engine": "", "engine_errors": 0}

_ERR = {"n": 0}
_orig_print = builtins.print


def _spy_print(*a, **kw):
    try:
        s = " ".join(str(x) for x in a)
        if "خطای موتور OCR" in s:
            _ERR["n"] += 1
    except Exception:
        pass
    return _orig_print(*a, **kw)


builtins.print = _spy_print


def _mk_tr(method="lama-manga"):
    _gpu = str(os.environ.get("SPEED_GPU", "")).strip() == "1"
    return MangaTranslator(
        api_key=["dummy"], provider="gemini", ocr_langs=["en"],
        font_path=os.path.join(ROOT, "fonts", "Vazirmatn-Bold.ttf"),
        reading_order="rtl", gpu=_gpu, clean_method=method,
        det_confidence=0.16, min_confidence=0.12,
        two_pass_ocr=False, img_format="jpg", clean_only=True,
    )


tr = _mk_tr()
report["engine"] = type(getattr(tr.ocr, "engine", None)).__name__
_regions_cache = {}

_PHASE = {"ocr": [0, 0.0], "det_only": [0, 0.0], "rec_only": [0, 0.0],
          "bubble_det": [0, 0.0]}


def _spy_attr(obj, name, key):
    _orig = getattr(obj, name)

    def _w(*a, **kw):
        t0 = time.time()
        try:
            return _orig(*a, **kw)
        finally:
            _PHASE[key][0] += 1
            _PHASE[key][1] += time.time() - t0
    setattr(obj, name, _w)


try:
    _spy_attr(tr.ocr, "ocr", "ocr")
    _spy_attr(tr.ocr, "det_only", "det_only")
    _spy_attr(tr.ocr, "rec_only", "rec_only")
    if getattr(tr, "det", None) is not None:
        _spy_attr(tr.det, "detect", "bubble_det")
except Exception as _he:
    _orig_print(f"[!] هوکِ فازها نشد: {_he}")

for name in IMGS:
    src = os.path.join(ROOT, "ci_imgs", name)
    img = cv2.imread(src)
    if img is None:
        _orig_print(f"[skip] {name}")
        continue
    _e0 = _ERR["n"]
    _p0 = {k: list(v) for k, v in _PHASE.items()}
    t0 = time.time()
    regions, _dbg, _ctx = tr.extract_regions_phase(img)
    dt = time.time() - t0
    _ph = {k: (round(_PHASE[k][1] - _p0[k][1], 2),
               _PHASE[k][0] - _p0[k][0]) for k in _PHASE}
    _regions_cache[name] = (img, regions)
    report["extract"][name] = {
        "s": round(dt, 1), "regions": len(regions or []),
        "engine_errors": _ERR["n"] - _e0, "phases": _ph,
    }
    _orig_print(f"[SPEED] extract {name}: {dt:.1f}s "
                f"regions={len(regions or [])} engine={report['engine']} "
                f"phases={_ph}", flush=True)

import numpy as np

rng = np.random.default_rng(42)


def _crop(kind: str, h=520, w=520):
    if kind == "noise":
        base = rng.integers(0, 255, (h, w, 3), dtype=np.uint8)
        base = cv2.GaussianBlur(base, (5, 5), 0)
        base = cv2.addWeighted(base, 0.6,
                               cv2.GaussianBlur(base, (0, 0), 8), 0.4, 0)
    else:
        base = np.zeros((h, w, 3), np.uint8)
        for _ in range(60):
            c = tuple(int(v) for v in rng.integers(20, 240, 3))
            x, y = int(rng.integers(0, w)), int(rng.integers(0, h))
            cv2.circle(base, (x, y), int(rng.integers(10, 60)), c, -1)
        base = cv2.GaussianBlur(base, (7, 7), 0)
    txt = "THE POWER AWAKENS"
    for dx in (-3, 0, 3):
        for dy in (-3, 0, 3):
            if dx or dy:
                cv2.putText(base, txt, (60 + dx, 260 + dy),
                            cv2.FONT_HERSHEY_SIMPLEX, 1.3, (10, 10, 10), 8)
    cv2.putText(base, txt, (60, 260), cv2.FONT_HERSHEY_SIMPLEX, 1.3,
                (255, 255, 255), 4)
    return base


try:
    tr._get_lama()
except Exception as _le:
    _orig_print(f"[!] پیش‌بارگذاری LaMa نشد: {_le}")

for kind in ("noise", "art"):
    crop = _crop(kind)
    h, w = crop.shape[:2]
    poly = np.array([[50, 210], [480, 210], [480, 290], [50, 290]],
                    dtype=np.float32)
    job = {"x1": 0, "y1": 0, "x2": int(w), "y2": int(h),
           "rx1": 0, "ry1": 0, "rx2": int(w), "ry2": int(h),
           "polys": [poly], "rid": -1}
    out = crop.copy()
    tr.__dict__.pop("_cc_page_image", None)
    t0 = time.time()
    tag = tr._cc_clean_job(out, job)
    dt = time.time() - t0
    report["clean"][kind] = {"tag": tag, "s": round(dt, 2)}
    _orig_print(f"[SPEED] clean-path {kind}: {tag} {dt:.2f}s", flush=True)

if "img6.jpg" in _regions_cache:
    img, regions = _regions_cache["img6.jpg"]
    regs = [r for r in (regions or [])
            if r.kind == "dialogue" and (r.source_text or "").strip()]
    t0 = time.time()
    tr.clean_image(img, regs)
    dt = time.time() - t0
    report["clean"]["img6_page"] = {"s": round(dt, 1), "crops": len(regs)}
    _orig_print(f"[SPEED] clean-page img6: {dt:.1f}s crops={len(regs)}",
                flush=True)

report["engine_errors"] = _ERR["n"]
builtins.print = _orig_print
tot_ext = round(sum(v["s"] for v in report["extract"].values()), 1)
print("\n══════════ جدولِ سرعت ══════════", flush=True)
print(f"موتور: {report['engine']} | ارورهای موتور: "
      f"{report['engine_errors']} (باید ۰ باشد)", flush=True)
for k, v in report["extract"].items():
    print(f"  استخراج {k:14s}: {v['s']:6.1f}s | {v['regions']} ناحیه "
          f"| ارور={v['engine_errors']}", flush=True)
print(f"  مجموعِ استخراج: {tot_ext}s", flush=True)
for k, v in report["clean"].items():
    _tag = v.get("tag", "page")
    print(f"  پاکسازی {k:14s}: {v['s']}s ({_tag})", flush=True)
ok = report["engine_errors"] == 0 and all(
    v["regions"] > 0 for v in report["extract"].values())
print(f"\n[SPEED-RESULT] {'PASS ✅' if ok else 'FAIL ❌'}", flush=True)

try:
    with open(OUT, "w") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
except Exception:
    pass
sys.exit(0 if ok else 3)
