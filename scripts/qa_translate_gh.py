
# QA واقعی ترجمه روی GitHub Actions:
#   ۱) کلِ فصل در «همان یک درخواست اول» ترجمه شود (شمارشِ دقیقِ درخواست‌ها)
#   ۲) تک‌تکِ جمله‌های کلِ فصل ممیزی شود (نه نمونهٔ ۱۲تایی) — با قضاوتِ
#      خودِ مدلِ داوری + نشانه‌های سبکیِ برنامه‌ای
#   ۳) هر دو پرامپت (professional / lite) تست شود
import builtins
import glob
import json
import os
import re
import sys
import time
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ.setdefault("MANGA_FILES_DIR", ROOT)

import manga
from manga import MangaTranslator

PROVIDER = os.environ.get("QA_PROVIDER", "gemini")
KEYS = os.environ.get("QA_KEY", "")
BASE = os.environ.get("QA_BASE", "")
MODEL = os.environ.get("QA_MODEL", "")
LANGS = [x for x in re.split(r"[\s,]+", os.environ.get("QA_LANGS", "en")) if x]
OUT_DIR = os.environ.get("QA_OUT_DIR", "/tmp/qa_out")
OUT = os.environ.get("QA_OUT", "/tmp/qa.json")
JUDGE_PROVIDER = os.environ.get("QA_JUDGE_PROVIDER", PROVIDER)
JUDGE_KEY = os.environ.get("QA_JUDGE_KEY", KEYS)
JUDGE_BASE = os.environ.get("QA_JUDGE_BASE", BASE)
JUDGE_MODEL = os.environ.get("QA_JUDGE_MODEL", MODEL)
PROMPT_MODES = [m for m in re.split(
    r"[\s,]+", os.environ.get("QA_PROMPT_MODES", "professional")) if m]
try:
    JUDGE_ENABLED = os.environ.get("QA_JUDGE", "1").strip().lower() \
        not in ("0", "off", "false", "no")
except Exception:
    JUDGE_ENABLED = True
try:
    PAGES = int(os.environ.get("QA_PAGES", "0") or 0)
except Exception:
    PAGES = 0
MAX_TOKENS_MODE = (os.environ.get("QA_MAX_TOKENS", "auto") or "auto").strip().lower()
try:
    EXPECT_REQ = int(os.environ.get("QA_EXPECT_REQUESTS", "1") or 1)
except Exception:
    EXPECT_REQ = 1
# ۰ = هر دو پرامپت را تست نکن؛ فقط همان یک پرامپت (سریع‌تر)

_IMG_COUNT = {"n": 0}
_REQ = {"n": 0, "ok": 0, "log": []}


def _parse_entry(e: str):
    e = e.strip().strip('"').strip("'")
    if "|" in e:
        u, _, langs = e.rpartition("|")
        ll = [x for x in re.split(r"[+]+", langs.strip()) if x]
        if u and ll:
            return u, ll
        return e, None
    return e, None


ENTRIES = [_parse_entry(u) for u in re.split(
    r"[\s,]+", os.environ.get("QA_URLS", "")) if u.strip()]
URLS = [(u, ll) for u, ll in ENTRIES if u]

FONT = os.path.join(ROOT, "fonts", "Vazirmatn-Bold.ttf")

report = {
    "provider": PROVIDER,
    "model": MODEL or "(default)",
    "base": BASE or "(official)",
    "pages_cap": PAGES,
    "max_tokens": MAX_TOKENS_MODE,
    "expect_requests": EXPECT_REQ,
    "prompt_modes": PROMPT_MODES,
    "urls": [],
}

if PAGES >= 0 and hasattr(MangaTranslator, "_download_images_from_url"):
    _orig_dl = MangaTranslator._download_images_from_url

    def _capped_dl(url, dest_dir, *a, **kw):
        paths = _orig_dl(url, dest_dir, *a, **kw)
        if isinstance(paths, list):
            _IMG_COUNT["n"] = len(paths)
            if PAGES > 0 and len(paths) > PAGES:
                print(f"    [*] QA cap: {len(paths)} pages -> first {PAGES}.")
                return paths[:PAGES]
        return paths

    MangaTranslator._download_images_from_url = staticmethod(_capped_dl)

# ---- شمارشِ دقیقِ درخواست‌های ترجمه ----
# فقط فراخوان‌های واقعیِ ترجمه (Gemini :generateContent/:streamGenerateContent،
# chat/completions، responses، anthropic messages) شمرده می‌شوند؛ دانلودِ
# مدل‌ها/فونت‌ها و لینک‌های تصویر در این شمار نیستند.
_API_URL_MARKERS = (
    ":generateContent", ":streamGenerateContent",
    "/chat/completions", "/responses", "/messages",
)


def _is_api_url(u: str) -> bool:
    u = str(u or "")
    return any(k in u for k in _API_URL_MARKERS)


def _patch_request_counting():
    """شمارشِ درخواست‌های HTTPِ ترجمه — urllib + httpx + httpx2 (SDK گوگل)."""
    import urllib.request as _ur
    _orig_open = _ur.urlopen

    def _note(url: str):
        try:
            if _is_api_url(url):
                _REQ["n"] += 1
                _REQ["log"].append({"i": _REQ["n"],
                                    "url": str(url)[:120],
                                    "t": round(time.time() - _T0, 1)})
        except Exception:
            pass

    def _counting_open(req, *a, **kw):
        try:
            _note(str(getattr(req, "full_url", "") or req))
        except Exception:
            pass
        return _orig_open(req, *a, **kw)

    _ur.urlopen = _counting_open

    # SDK گوگل (google-genai) با httpx یا httpx2 می‌رود — send هر دو را
    # می‌پوشانیم و فقط پاسخِ ۲۰۰ را «درخواستِ موفقِ ترجمه» می‌شماریم.
    for _mod_name in ("httpx", "httpx2"):
        try:
            _mod = __import__(_mod_name)
        except Exception:
            continue
        for _cls_name in ("Client", "AsyncClient"):
            _cls = getattr(_mod, _cls_name, None)
            if _cls is None or not hasattr(_cls, "send"):
                continue
            try:
                _orig_send = _cls.send

                def _make(_orig_send):
                    def _counting_send(self, request, *a, **kw):
                        _u = str(getattr(request, "url", ""))
                        _note(_u)
                        _resp = _orig_send(self, request, *a, **kw)
                        try:
                            if _is_api_url(_u) and getattr(
                                    _resp, "status_code", 0) == 200:
                                _REQ["ok"] = int(_REQ.get("ok", 0)) + 1
                        except Exception:
                            pass
                        return _resp
                    return _counting_send

                _cls.send = _make(_orig_send)
            except Exception:
                pass


_T0 = time.time()
_patch_request_counting()

_orig_qrd = getattr(MangaTranslator, "_quota_retry_delay", None)


def _qrd_patched(err):
    try:
        m = re.search(r"retry\s+in\s+(\d+)\s*s", str(err), re.I)
        if m:
            return float(m.group(1)) + 3.0
    except Exception:
        pass
    if _orig_qrd is not None:
        try:
            return _orig_qrd(err)
        except Exception:
            return 0.0
    return 0.0


if _orig_qrd is not None:
    MangaTranslator._quota_retry_delay = staticmethod(_qrd_patched)

ok_any = False
_ALL_LINES: list = []   # تک‌تکِ خطوطِ کلِ فصل برای ممیزی کامل
_orig_print = print


def _qa_print(*a, **kw):
    try:
        s = " ".join(str(x) for x in a)
        m = re.match(r"\s*← بالن\[(\d+)\](?:\s*\(([^)]*)\))?\s*:\s*(.*)$", s)
        if m and m.group(3).strip():
            _ALL_LINES.append({"id": m.group(1),
                               "style": (m.group(2) or "").strip(),
                               "fa": m.group(3).strip()})
            return _orig_print(*a, **kw)
        m2 = re.match(r"\s*↺ دوبله\[(\d+)\](?:\s*\(([^)]*)\))?\s*:\s*(.*)$", s)
        if m2 and m2.group(3).strip():
            _rid = m2.group(1)
            for _smp in _ALL_LINES:
                if _smp.get("id") == _rid:
                    _smp["fa"] = m2.group(3).strip()
                    _smp["rewritten"] = True
                    break
            else:
                _ALL_LINES.append({"id": _rid,
                                   "style": (m2.group(2) or "").strip(),
                                   "fa": m2.group(3).strip(),
                                   "rewritten": True})
        return _orig_print(*a, **kw)
    except Exception:
        return _orig_print(*a, **kw)


print = _qa_print
builtins.print = _qa_print

try:
    _BOOKISH_M = list(manga._GEMINI_BOOKISH_MARKERS)
    _CASUAL_M = list(manga._GEMINI_CASUAL_MARKERS)
except Exception:
    _BOOKISH_M = []
    _CASUAL_M = []


def _fa_style_verdict(text: str) -> str:
    try:
        t = str(text or "").replace("\u200c", "").replace("\u200f", "")
        _b = sum(1 for m in _BOOKISH_M
                 if str(m).replace("\u200c", "") in t)
        _c = sum(1 for m in _CASUAL_M
                 if str(m).replace("\u200c", "") in t)
        if _b >= 2 or (_b and not _c):
            return "bookish"
        if _c:
            return "casual"
        return "neutral"
    except Exception:
        return "?"


# ---------- داورِ مدل: خطوطِ فصل را «بسته‌ای» قضاوت می‌کند ----------
_JUDGE_SYSTEM = (
    "تو داورِ دوبلهٔ فارسی هستی. شماره‌دار خطوطِ دیالوگِ فارسی به تو "
    "داده می‌شود. برای هر خط فقط با یک کلمه حکم کن: SPOKEN یعنی این "
    "جمله را می‌شود با دهان، در یک صحنهٔ دوبلهٔ واقعی گفت؛ BOOK یعنی "
    "ساختار یا واژگانش نوشتاری/کتابی است و هیچ ایرانیِ واقعی همین‌طور "
    "حرف نمی‌زند. پاسخ فقط JSON: [{\"i\": شماره, \"v\": \"SPOKEN\"|\"BOOK\"}] "
    "برای همهٔ خطوط، هیچ خطی جا نینداز. هیچ چیز دیگری ننویس.")


class _Judge:
    BATCH = 30  # ۳۰ خط در همان یک درخواستِ داوری

    def __init__(self):
        self.ok = False
        self.n_req = 0
        self.n_line = 0
        if not JUDGE_ENABLED:
            return
        try:
            self.tr = MangaTranslator(
                api_key=JUDGE_KEY,
                provider=JUDGE_PROVIDER,
                ocr_langs=LANGS,
                api_base=JUDGE_BASE or None,
                model_name=JUDGE_MODEL or None,
                font_path=FONT,
                reading_order="rtl",
                gpu=False,
                fake_translate=False,
                clean_only=False,
                debug=False,
                max_workers=1,
                max_tokens_mode=MAX_TOKENS_MODE,
            )
            self.ok = True
        except Exception as _e:
            print(f"[!] داورِ مدل آماده نشد ({str(_e)[:90]}) — "
                  "فقط نشانه‌های برنامه‌ای.")

    def ask_batch(self, lines: list) -> dict:
        """یک درخواست برای تا ۳۰ خط؛ خروجی {id: 'spoken'|'book'}"""
        out: dict = {}
        if not self.ok or not lines:
            return out
        payload = "\n".join(
            f"{k}. {str(ln.get('fa') or '')[:200]}"
            for k, ln in enumerate(lines, 1))
        try:
            _before = _REQ["n"]
            _before_ok = _REQ.get("ok", 0)
            text = self.tr._translate_via_provider(
                "LINES:\n" + payload + "\nVERDICTS (JSON):",
                _JUDGE_SYSTEM, structured=False, timeout=120.0)
            self.n_req += 1
            self.n_line += len(lines)
            _REQ["n"] = _before  # درخواستِ داور در شمارِ ترجمه حساب نمیشود
            _REQ["ok"] = _before_ok
        except Exception:
            _REQ["n"] = _before
            _REQ["ok"] = _before_ok
            return out
        m = re.search(r"\[[\s\S]*\]", str(text or ""))
        if not m:
            return out
        try:
            items = json.loads(m.group(0))
        except Exception:
            return out
        for it in (items if isinstance(items, list) else []):
            try:
                i = int(it.get("i"))
                v = str(it.get("v") or "").strip().upper()
                if 1 <= i <= len(lines):
                    out[lines[i - 1].get("id")] = (
                        "book" if "BOOK" in v else
                        "spoken" if "SPOKEN" in v else "")
            except Exception:
                continue
        return out


_JUDGE = None


def _audit_all_lines(u_rec: dict) -> None:
    """ممیزیِ تک‌تکِ جمله‌های کلِ فصل — برنامه‌ای + داورِ بسته‌ایِ مدل."""
    global _JUDGE
    lines = u_rec.get("all_lines") or []
    n_b = 0
    n_c = 0
    flagged = []
    for ln in lines:
        v = _fa_style_verdict(ln.get("fa"))
        ln["style_verdict"] = v
        if v == "bookish":
            n_b += 1
            flagged.append(ln)
        elif v == "casual":
            n_c += 1
    u_rec["style_counts"] = {
        "total": len(lines), "bookish": n_b, "casual": n_c,
        "neutral": len(lines) - n_b - n_c}
    # داورِ مدل: فقط «جمله‌های واقعی» — تک‌واژه‌ها/افکت صوتی/امضاها
    # (نویسنده، طراحی، رمان اصلی...) حکمِ کتابی ندارند و حذف میشوند
    if _JUDGE is None:
        _JUDGE = _Judge()
    _SIGN_RE = re.compile(
        r"^(رمان|اقتباس|طراحی|illustrat|adaptat|original|story|art)"
        r"|[:/|]", re.I)
    _real = [ln for ln in lines
             if len(str(ln.get("fa") or "").split()) >= 3
             and not _SIGN_RE.search(str(ln.get("fa") or ""))]
    u_rec["style_counts"]["judge_skipped"] = len(lines) - len(_real)
    if _JUDGE.ok and _real:
        print(f"    [*] داورِ مدل: {len(_real)} جملهٔ واقعی در بسته‌های "
              f"{_JUDGE.BATCH}تایی قضاوت میشود…")
        _j_book = 0
        _line_by_id = {ln.get("id"): ln for ln in lines}
        for off in range(0, len(_real), _JUDGE.BATCH):
            chunk = _real[off:off + _JUDGE.BATCH]
            verdicts = _JUDGE.ask_batch(chunk)
            for ln in chunk:
                j = verdicts.get(ln.get("id"), "")
                if j:
                    ln["judge"] = j
                    if j == "book":
                        _j_book += 1
                        if ln.get("style_verdict") != "bookish":
                            flagged.append(ln)
        u_rec["style_counts"]["judge_book"] = _j_book
        u_rec["style_counts"]["judge_asked"] = _JUDGE.n_line
        u_rec["style_counts"]["judge_requests"] = _JUDGE.n_req
    # خلاصهٔ نهاییِ خطوطِ مشکل‌دار — همه، بدون سقف
    u_rec["flagged_lines"] = [
        {"id": ln.get("id"), "fa": str(ln.get("fa"))[:160],
         "style_verdict": ln.get("style_verdict"),
         "judge": ln.get("judge", "")}
        for ln in flagged]


for i, (url, per_langs) in enumerate(URLS, 1):
    langs = per_langs or LANGS
    for pm in PROMPT_MODES:
        u_rec = {"url": url, "langs": langs, "prompt_mode": pm,
                 "ok": False, "error": "",
                 "n_images": 0, "n_dialogues": 0, "n_translated": 0,
                 "requests": -1, "all_lines": [], "out_files": 0}
        report["urls"].append(u_rec)
        out_path = os.path.join(OUT_DIR, f"u{i}_{pm}")
        os.makedirs(out_path, exist_ok=True)
        _ALL_LINES.clear()
        _IMG_COUNT["n"] = 0
        _REQ["n"] = 0
        _REQ["ok"] = 0
        _REQ["log"].clear()
        print(f"\n=== QA URL {i}/{len(URLS)} [{pm}]: {url} | "
              f"langs={langs} ===")
        tr = None
        try:
            tr = MangaTranslator(
                api_key=KEYS,
                provider=PROVIDER,
                ocr_langs=langs,
                api_base=BASE or None,
                model_name=MODEL or None,
                font_path=FONT,
                reading_order="rtl",
                gpu=False,
                fake_translate=False,
                clean_only=False,
                debug=False,
                max_workers=1,
                prompt_mode=pm,
                max_tokens_mode=MAX_TOKENS_MODE,
            )
            t0 = time.time()
            # QA باید ترجمهٔ «تازه» را بسنجد؛ حافظهٔ ترجمهٔ میان‌ماندگار
            # (translation_cache.json) بینِ فصل/مدل‌ها باعث می‌شود بدونِ
            # درخواستِ مدل، ترجمهٔ قبلی بازشود. برای QA خاموشش می‌کنیم.
            try:
                tr._load_dupe_memo_file = lambda: None
                tr.save_dupe_memo_file = lambda: None
                tr._mt_dupe_memo = {}
            except Exception:
                pass
            tr.run(url, out_path, resume=False)
            u_rec["minutes"] = round((time.time() - t0) / 60.0, 2)
            ok_any = True
        except SystemExit:
            ok_any = True
        except Exception as e:
            u_rec["error"] = f"{e}"[:300]
            traceback.print_exc()
        u_rec["requests"] = _REQ["n"]
        u_rec["ok_requests"] = _REQ["ok"]
        u_rec["stream_calls"] = int(getattr(tr, "_mt_stream_calls", 0) or 0)
        u_rec["stream_ok"] = int(getattr(tr, "_mt_stream_ok", 0) or 0)
        u_rec["rescue_calls"] = int(getattr(tr, "_mt_rescue_calls", 0) or 0)
        u_rec["requests_log"] = _REQ["log"][:40]
        u_rec["all_lines"] = list(_ALL_LINES)
        cache = out_path + ".cache"
        trans_path = os.path.join(cache, "trans.json")
        try:
            with open(trans_path, encoding="utf-8") as f:
                items = (json.load(f) or {}).get("items") or {}
            for k, v in (items or {}).items():
                fa = str(v.get("t") or "").strip()
                if fa:
                    u_rec["n_translated"] += 1
                else:
                    u_rec["n_dialogues"] += 1
            u_rec["n_dialogues"] += u_rec["n_translated"]
        except Exception as e:
            if not u_rec["error"]:
                u_rec["error"] = f"trans.json: {e}"[:200]
        u_rec["n_images"] = _IMG_COUNT["n"]
        try:
            u_rec["out_files"] = len(glob.glob(os.path.join(
                out_path + ".cache", "out*", "**", "*.*"), recursive=True))
        except Exception:
            pass
        try:
            _prev_dir = os.path.join(OUT_DIR, f"u{i}_{pm}_preview")
            os.makedirs(_prev_dir, exist_ok=True)
            _imgs = sorted(glob.glob(os.path.join(
                out_path + ".cache", "out*", "**", "*.*"), recursive=True))
            for _im in _imgs[:2]:
                try:
                    import shutil as _sh
                    _sh.copy(_im, os.path.join(
                        _prev_dir, os.path.basename(_im)))
                except Exception:
                    pass
        except Exception:
            pass
        u_rec["ok"] = (u_rec["n_translated"] > 0) \
            and (u_rec["n_dialogues"] > 0)
        # قانونِ «یک درخواست برای کل فصل»: فقط استریمِ «کامل»شده شمرده
        # می‌شود؛ چرخشِ کلید روی 429 درخواستِ اضافهٔ ترجمه نیست و جدا
        # گزارش می‌شود.
        _rescue = int(u_rec.get("rescue_calls", 0) or 0)
        _ok_n = (int(u_rec.get("stream_ok", 0) or 0) + _rescue) \
            or int(u_rec.get("ok_requests", 0) or 0)
        _all_n = (int(u_rec.get("stream_calls", 0) or 0) + _rescue) \
            or int(u_rec.get("requests", 0) or 0)
        u_rec["one_request"] = (_ok_n == EXPECT_REQ)
        u_rec["no_extra_attempts"] = (_all_n == EXPECT_REQ)
        if not u_rec["one_request"]:
            print(f"    [QA][FAIL] stream_ok={u_rec.get('stream_ok')} "
                  f"rescue={_rescue} expected={EXPECT_REQ} — ترجمه در "
                  f"«یک» درخواستِ موفق انجام نشد.")
        elif not u_rec["no_extra_attempts"]:
            print(f"    [QA][WARN] attempts={_all_n} "
                  f"ok={_ok_n} — چرخشِ کلید/تلاشِ مجدد بخاطرِ سهمیه، "
                  f"نه شکستنِ فصل.")
        # ممیزیِ کاملِ همهٔ جمله‌ها — بدون سقف
        try:
            _audit_all_lines(u_rec)
        except Exception as _e:
            print(f"[!] ممیزی سبک ناموفق: {str(_e)[:90]}")
        # حجمِ گزارش را کنترل کنیم: خطوطِ سالم حذف، فقط شمارش میماند
        _sc = u_rec.get("style_counts") or {}
        print(f"    [QA] stream={u_rec.get('stream_calls')}/"
              f"ok={u_rec.get('stream_ok')} "
              f"rescue={u_rec.get('rescue_calls')} "
              f"(one_request={u_rec['one_request']}) "
              f"dialogues={u_rec['n_dialogues']} "
              f"translated={u_rec['n_translated']} "
              f"bookish={_sc.get('bookish', '?')} "
              f"judge_book={_sc.get('judge_book', '?')}")
        u_rec.pop("all_lines", None)

report["total_minutes"] = round((time.time() - _T0) / 60.0, 2)
report["ok_any"] = ok_any
report["n_ok"] = sum(1 for u in report["urls"] if u.get("ok"))
report["n_one_request"] = sum(
    1 for u in report["urls"] if u.get("one_request"))
report["all_ok"] = all(
    u.get("ok") and u.get("one_request") for u in report["urls"]
) if report["urls"] else False

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(report, f, ensure_ascii=False, indent=1)

print("=== QA REPORT ===")
print(json.dumps(report, ensure_ascii=False, indent=1)[:8000])
print(f"=== QA SUMMARY: ok={report['n_ok']}/{len(report['urls'])} "
      f"one_request={report['n_one_request']}/{len(report['urls'])} "
      f"all_ok={report['all_ok']} ===")
if not report["all_ok"]:
    sys.exit(1)
