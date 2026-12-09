"""تست فونت لحن‌ها: چک‌باکس → فرمان → موتور → رندر (۹ فونت، چند لحن هم‌زمان).

اجرا: python scripts/test_font_tones.py
فونت‌های بسته با فایل‌های جایگزین (استندین) ساخته می‌شوند؛ شناسایی با نام فایلِ
بارگذاری‌شده انجام می‌شود. بدون شبکه و بدون gradio واقعی اجرا می‌شود."""
import os, sys, shutil, tempfile, itertools, argparse
from unittest import mock

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
os.environ.setdefault("MANGA_NO_UPDATE", "1")
try:
    import arabic_reshaper, bidi  # noqa
except ImportError:
    sh = tempfile.mkdtemp()
    os.makedirs(sh + "/arabic_reshaper"); os.makedirs(sh + "/bidi")
    open(sh + "/arabic_reshaper/__init__.py", "w").write("def reshape(t): return t\n")
    open(sh + "/bidi/__init__.py", "w").write("")
    open(sh + "/bidi/algorithm.py", "w").write("def get_display(t,*a,**k): return t[::-1]\n")
    sys.path.insert(0, sh)
try:
    import gradio  # noqa
except ImportError:
    sys.modules["gradio"] = mock.MagicMock()

from fontTools.ttLib import TTFont
import manga_app as app
import manga
MT = manga.MangaTranslator
FAILS = []
def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond: FAILS.append(msg)

# ── فونت‌های جایگزین ─────────────────────────────────────────────
TMP = tempfile.mkdtemp(prefix="fonttest_")
FD = os.path.join(TMP, "fonts"); os.makedirs(FD)
src_pool = ["Vazirmatn-Regular", "Vazirmatn-Bold", "Vazirmatn-Medium", "Sahel-Bold",
            "Samim-Bold", "Tanha", "Nahid", "Gandom", "Parastoo"]
bundles = app.FONT_BUNDLES
check(len(bundles) == 9, "۹ فونت در FONT_BUNDLES تعریف شده")
check({b[1].lower() for b in bundles} == set(MT.TONE_BUNDLE_FONT_FILES),
      "فهرست فونت‌های بسته در موتور با FONT_BUNDLES یکی است")
for (slot, fname, _d, _u), srcn in zip(bundles, src_pool):
    shutil.copy(os.path.join(HERE, "fonts", srcn + ".ttf"), os.path.join(FD, fname))
# فونت‌های واقعیِ پروژه: Amiri و Shabnam
for real in ("Amiri-Regular.ttf", "Shabnam-Bold.ttf"):
    shutil.copy(os.path.join(HERE, "fonts", real), os.path.join(FD, real))
# فونت نوعِ AFSANEH: فاقد رقم و «» … (علتِ ریشه‌ایِ باگ)
f = TTFont(os.path.join(HERE, "fonts", "Sahel-Bold.ttf"))
for t in f["cmap"].tables:
    for cp in list(t.cmap):
        if cp in range(0x30, 0x3A) or cp in range(0x6F0, 0x6FA) or cp in (0xAB, 0xBB, 0x2026):
            del t.cmap[cp]
f.save(os.path.join(FD, "AFSANEH.ttf"))
# فونت‌های بی‌طرفِ غیر بسته (برای فالبک)
shutil.copy(os.path.join(HERE, "fonts", "Vazirmatn-Regular.ttf"), os.path.join(FD, "Vazirmatn-Regular.ttf"))
app.FONT_DIR = FD

slots = [b[0] for b in bundles]
fname_of = {b[0]: b[1] for b in bundles}
MAIN = os.path.join(FD, "AFSANEH.ttf")

def plan_for(on, uploads=None):
    uploads = uploads or {}
    return app.build_tone_font_plan(slots, [uploads.get(s) for s in slots],
                                    [s in on for s in slots], font_dir=FD)

def make_engine(plan):
    """ساختِ مترجم دقیقاً مثل 99_cli با فلگ‌های برنامه."""
    ap = argparse.ArgumentParser()
    flags = plan["flags"]
    a = argparse.Namespace()
    t = object.__new__(MT)
    t.font_path = MAIN; t.style_fonts = True
    t.font_by_style = {k: MAIN for k in ["normal", "shout", "comedy_shout", "whisper", "sun_thought", "thought",
        "free_text", "system", "monster", "cry", "fear", "broadcast", "letter", "narrator",
        "square_thought", "black", "explosion", "sfx", "normal_irregular", "internal_monologue",
        "narrator_ornate", "fantasy_title", "dark_panel", "robot", "telephone", "singing",
        "onomatopoeia", "double_outline"]}
    given = {flags[i][len("--font-"):].replace("-", "_"): flags[i + 1] for i in range(0, len(flags), 2)}
    given = {("free_text" if k == "free" else k): v for k, v in given.items()}
    # همان نگاشتِ 99_cli
    alias = {"normal_irregular": "normal", "internal_monologue": "thought", "narrator_ornate": "narrator",
             "fantasy_title": "narrator", "dark_panel": "black", "robot": "monster", "telephone": "broadcast",
             "singing": "comedy_shout", "double_outline": "normal"}
    for st in list(t.font_by_style):
        base = alias.get(st, st)
        if base in given:
            t.font_by_style[st] = given[base]
    if "normal" in given:
        t.font_path = given["normal"]
    t.active_tones = {MT._tone_slot(x) for x in plan["active"]} | {"normal"}
    return t

def used(t, style):
    return os.path.basename(t._load_font(24, style=style).path)

# ── ۱) تکی: هر ۹ لحن روشن → فونتِ خودش؛ خاموش → هرگز فونتِ خودش ──
for slot in slots:
    for on_state in (True, False):
        on = {slot} if on_state else set(s for s in slots if s != slot)
        t = make_engine(plan_for(on))
        got = used(t, slot)
        if on_state:
            check(got == fname_of[slot], f"[{slot}] روشن → {fname_of[slot]} (گرفت {got})")
        else:
            check(got != fname_of[slot], f"[{slot}] خاموش → فونتش اعمال نشد (گرفت {got})")
            check(got not in MT.TONE_BUNDLE_FONT_FILES - {fname_of.get('normal','').lower()} or got == fname_of["normal"],
                  f"[{slot}] خاموش → فونتِ لحنِ خاموشِ دیگر/فالبکِ تصادفی نیامد ({got})")

# ── ۲) هم‌زمان: چند لحن روشن، بقیه خاموش ──
combos = [{"shout", "whisper", "thought"}, {"shout", "letter"}, {"normal", "narrator", "system", "free_text"},
          {"comedy_shout", "shout"}, set(slots), set()]
for on in combos:
    t = make_engine(plan_for(on))
    for s in slots:
        got = used(t, s)
        if s in on:
            check(got == fname_of[s], f"combo{sorted(on)} [{s}] روشن → {fname_of[s]}")
        else:
            normal_font = fname_of["normal"] if "normal" in on else "AFSANEH.ttf"
            check(got == normal_font, f"combo{sorted(on)} [{s}] خاموش → {normal_font} (گرفت {got})")

# ── ۳) سناریوی دقیقِ گزارش: letter خاموش + shout (AFSANEH) روشن ──
on = {s for s in slots if s != "letter"}
t = make_engine(plan_for(on))
check(used(t, "shout") == "AFSANEH.ttf", "shout روشن → AFSANEH.ttf (بدون جایگزینیِ Amiri)")
check(used(t, "letter") != "Amiri-Regular.ttf", "letter خاموش → Amiri اعمال نشد")
for s in slots:
    check(used(t, s) != "Amiri-Regular.ttf" or s == "letter" and False, f"[{s}] هرگز Amiri نشد (letter خاموش)")
t2 = make_engine(plan_for(set(slots)))
check(used(t2, "letter") == "Amiri-Regular.ttf", "letter روشن → Amiri-Regular.ttf")

# ── ۴) فونتِ اصلی == فایلِ لحنِ shout (تداخل) ──
t = make_engine(plan_for({"shout"}))
check(used(t, "shout") == "AFSANEH.ttf" and "shout" in t.active_tones, "AFSANEH هم اصلی هم shout: shout فعال می‌ماند")
t = make_engine(plan_for({"whisper"}))
check("shout" not in t.active_tones and used(t, "shout") == "AFSANEH.ttf", "shout خاموش: با فونتِ عادی/اصلی (نه فونتِ دیگر)")

# ── ۵) آپلودِ کاربر روی لحنِ روشن/خاموش ──
up = os.path.join(TMP, "user_upload.ttf"); shutil.copy(os.path.join(HERE, "fonts", "Tanha.ttf"), up)
p = plan_for({"letter"}, {"letter": up})
check(p["flags"][:2] == ["--font-letter", up], "آپلودِ لحنِ روشن بر فایلِ سرور اولویت دارد")
p = plan_for(set(), {"letter": up})
check(p["flags"] == [] and "letter" in p["off"], "آپلودِ لحنِ خاموش نادیده گرفته می‌شود")
p = plan_for({"letter"}); 
os.rename(os.path.join(FD, "Amiri-Regular.ttf"), os.path.join(FD, "Amiri-Regular.bak"))
p2 = plan_for({"letter"})
check(p2["missing"] == ["letter"] and p2["flags"] == [], "لحنِ روشنِ بدونِ فایل → missing و بدونِ فلگ")
os.rename(os.path.join(FD, "Amiri-Regular.bak"), os.path.join(FD, "Amiri-Regular.ttf"))

# ── ۶) هماهنگیِ اندیس‌ها: slots/files/enables با طول‌های ناجور ──
p = app.build_tone_font_plan(slots, [], [True] * 3, font_dir=FD)
check(len(p["off"]) == 6 and len(p["flags"]) // 2 == 3, "طولِ کوتاهِ enables: بقیه خاموش حساب می‌شوند")

# ── ۷) کش: برچسبِ پوشهٔ خروجی/امضای فصل با تغییرِ لحن عوض می‌شود ──
import hashlib
def sig(t): return hashlib.sha256(repr(sorted(t._effective_font_map().items())).encode()).hexdigest()
a1 = sig(make_engine(plan_for({"shout"}))); a2 = sig(make_engine(plan_for({"shout", "letter"})))
a3 = sig(make_engine(plan_for({"shout"})))
check(a1 != a2 and a1 == a3, "نقشهٔ فونتِ مؤثر با روشن/خاموش‌شدنِ لحن عوض می‌شود و پایدار است")
src95 = open(os.path.join(HERE, "manga_sections", "95_run.py"), encoding="utf-8").read()
check("_fnt-" in src95 and "_effective_font_map" in src95, "پوشهٔ out و امضای فصل شاملِ فونتِ مؤثر است")

# ── ۸) رندرِ واقعی یک حباب با هر ۹ لحن ──
import numpy as np
from PIL import Image, ImageDraw
t = make_engine(plan_for(set(slots)))
hashes = {}
for s in slots:
    f = t._load_font(40, style=s)
    im = Image.new("L", (400, 80), 0); ImageDraw.Draw(im).text((10, 10), "سلام دنیا", font=f, fill=255)
    hashes[s] = (os.path.basename(f.path), hash(im.tobytes()))
check(len({h[0] for h in hashes.values()}) == 9, "هر ۹ لحن با ۹ فایلِ متفاوت رندر شد")

# ── ۹) فونتِ فاقدِ رقم/نشانه رد نمی‌شود، فونتِ بدونِ حروف رد می‌شود ──
check(MT._font_covers(MAIN), "فونتِ فاقدِ رقم/نشانه ولی دارایِ حروف پذیرفته می‌شود")
check(not MT._font_covers(MAIN, strict=True), "حالتِ strict همان کمبود را گزارش می‌کند")
bad = TTFont(os.path.join(HERE, "fonts", "Vazirmatn-Regular.ttf"))
for tb in bad["cmap"].tables:
    for cp in list(tb.cmap):
        if 0x600 <= cp <= 0x6FF or 0xFB50 <= cp <= 0xFEFF: del tb.cmap[cp]
badp = os.path.join(TMP, "nolatin.ttf"); bad.save(badp)
# بدونِ شبیه‌ساز reshaper، فقط وقتی معتبر است که حروف پایه بررسی شوند
t = make_engine(plan_for({"shout"})); 
alt = t._cover_fallback_font(badp)
check(os.path.basename(alt) not in MT.TONE_BUNDLE_FONT_FILES, f"فالبک هرگز فونتِ بسته نیست ({os.path.basename(alt)})")

shutil.rmtree(TMP, ignore_errors=True)
print("\n%d شکست" % len(FAILS)); sys.exit(1 if FAILS else 0)
