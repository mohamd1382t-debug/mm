"""تست تشخیص لحن از ظاهر متن (رنگ/اندازه/ضخامت). اجرا: python scripts/test_text_look_tone.py"""
import os, sys, tempfile
from unittest import mock
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE); os.environ.setdefault("MANGA_NO_UPDATE", "1")
try:
    import arabic_reshaper, bidi  # noqa
except ImportError:
    sh = tempfile.mkdtemp(); os.makedirs(sh+"/arabic_reshaper"); os.makedirs(sh+"/bidi")
    open(sh+"/arabic_reshaper/__init__.py","w").write("def reshape(t): return t\n")
    open(sh+"/bidi/__init__.py","w").write("")
    open(sh+"/bidi/algorithm.py","w").write("def get_display(t,*a,**k): return t[::-1]\n")
    sys.path.insert(0, sh)
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import manga
MT = manga.MangaTranslator
F = os.path.join(HERE, "fonts", "Vazirmatn-Bold.ttf")
FAILS = []
def check(c, m):
    print(("PASS " if c else "FAIL ") + m); (FAILS.append(m) if not c else None)

def page(items):
    im = Image.new("RGB", (900, 700), (255, 255, 255)); d = ImageDraw.Draw(im); regs = []
    for i, (xy, txt, size, color) in enumerate(items):
        f = ImageFont.truetype(F, size); d.text(xy, txt, font=f, fill=color)
        bb = d.textbbox(xy, txt, font=f); poly = np.array([[bb[0],bb[1]],[bb[2],bb[1]],[bb[2],bb[3]],[bb[0],bb[3]]], np.float32)
        regs.append(manga.TextRegion(id=i, boxes=[poly], rect=(bb[0],bb[1],bb[2]-bb[0],bb[3]-bb[1]), ocr_polys=[poly]))
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR), regs

black, red = (0,0,0), (220,20,20)
img, regs = page([((40,40),"hello world",30,black), ((40,160),"second line",30,black),
                  ((40,280),"third line",30,black), ((40,400),"RED TEXT",30,red),
                  ((40,500),"HUGE",80,black)])
t = object.__new__(MT)
t._classify_balloon_tones(img, regs)
st = [r.bubble_style for r in regs]
print(st)
check(st[0] == st[1] == st[2] == "normal", "متن مشکیِ هم‌اندازه → normal")
check(st[3] == "shout", "متن قرمز → shout")
check(st[4] == "shout", "متن بسیار درشت‌تر از بقیه → shout")

img, regs = page([((40,40),"a b c",30,black), ((40,160),"d e f",30,black), ((40,280),"g h i",30,black), ((40,400),"RED",30,red)])
regs[3].style_locked = True; regs[3].bubble_style = "whisper"
t._classify_balloon_tones(img, regs)
check(regs[3].bubble_style == "whisper", "ناحیهٔ قفل‌شده (جوابِ مدل) دست نمی‌خورد")

os.environ["MANGA_TEXT_LOOK_TONE"] = "0"
img, regs = page([((40,40),"a b c",30,black), ((40,160),"d e f",30,black), ((40,280),"g h i",30,black), ((40,400),"RED",30,red)])
t._classify_balloon_tones(img, regs)
check(regs[3].bubble_style == "normal", "با MANGA_TEXT_LOOK_TONE=0 خاموش می‌شود")
del os.environ["MANGA_TEXT_LOOK_TONE"]

# لحنِ خشم خاموش → حتی با تشخیصِ shout فونتش اعمال نمی‌شود
t = object.__new__(MT); t.style_fonts = True
a = os.path.join(HERE,"fonts","Vazirmatn-Regular.ttf"); b = os.path.join(HERE,"fonts","Sahel-Bold.ttf")
t.font_path = a; t.font_by_style = {"normal": a, "shout": b}
t.active_tones = {"normal"}
check(os.path.basename(t._load_font(24, style="shout").path) == "Vazirmatn-Regular.ttf", "shout خاموش → فونتش نیامد")
t.active_tones = {"normal", "shout"}
check(os.path.basename(t._load_font(24, style="shout").path) == "Sahel-Bold.ttf", "shout روشن → فونتش آمد")
print("\n%d شکست" % len(FAILS)); sys.exit(1 if FAILS else 0)
