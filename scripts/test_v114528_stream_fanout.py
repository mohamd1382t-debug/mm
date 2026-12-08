import sys, types, threading, time, json

ar = types.ModuleType("arabic_reshaper")
ar.reshape = lambda s: s
sys.modules["arabic_reshaper"] = ar
bidi = types.ModuleType("bidi")
bidi_alg = types.ModuleType("bidi.algorithm")
bidi_alg.get_display = lambda s: s
sys.modules["bidi"] = bidi
sys.modules["bidi.algorithm"] = bidi_alg
req_stub = types.ModuleType("requests")
sys.modules.setdefault("requests", req_stub)

import os
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEC = os.path.join(HERE, "manga_sections")
STRIP_S, STRIP_E = "# BUILD-STRIP-START", "# BUILD-STRIP-END"
names = [l.strip() for l in open(os.path.join(SEC, "MANIFEST"))
         if l.strip() and not l.startswith("#")]
parts = []
for n in names:
    out, stripping = [], False
    for ln in open(os.path.join(SEC, n), encoding="utf-8").read().split("\n"):
        if ln.strip() == STRIP_S:
            stripping = True; continue
        if stripping:
            if ln.strip() == STRIP_E:
                stripping = False
            continue
        out.append(ln)
    if out and out[-1] == "":
        out = out[:-1]
    parts.append("\n".join(out))
src = "\n".join(parts)

mod = types.ModuleType("manga_test_mod")
sys.modules["manga_test_mod"] = mod
ns = mod.__dict__
ns["__file__"] = os.path.join(HERE, "manga.py")
exec(compile(src, "combined", "exec"), ns)
MangaTranslator = ns["MangaTranslator"]
print("[1] combined module exec'd OK; MangaTranslator:", MangaTranslator)

inst = object.__new__(MangaTranslator)
inst.provider_type = "gemini"
inst.provider = "gemini"
inst.model_name = "test-model"
inst.prompt_mode = "professional"
inst.custom_instruction = ""
inst.max_retries = 1
inst.request_delay = 0
inst.api_timeout = 30.0
inst._g_schema_off = False
inst._style_retry_mode = False
inst._name_glossary = None
inst._glossary_dirty = False
inst._mt_dupe_memo = {}
inst._mt_dupe_lock = threading.Lock()
inst._api_lock = threading.Lock()
inst._daily_fail_streak = 0
inst._daily_fail_model = ""
inst._rate_key_streak = 0
inst._cascade_full_cycles = 0
inst._same_model_timeout_retries = 0
inst._last_good_model = ""

inst._get_system_instruction = lambda: "SYS"
inst._style_ref_samples = lambda: []
inst._glossary_prompt_block = lambda: ""
inst._brief_prompt_block = lambda: ""
inst._note_style_samples = lambda *a, **k: None
inst._is_bad_translate_model = lambda m: False
inst._note_model_ok = lambda *a, **k: None
inst._thread_model = lambda: "test-model"
inst._ocr_lang_flags = lambda: (True, False, False)
inst._force_translate_missing = lambda regions: 0
inst._glossary_note_names = lambda *a, **k: None
inst._is_censored_translation = lambda fa: False
inst._cleanup_translation = lambda t: t

class R:
    id = 0
    kind = "dialogue"
    def __init__(self, s, pi):
        self.source_text = s
        self.translated_text = ""
        self.bubble_style = ""
        self.page_index = pi
        self.page_file = f"page_{pi+1:02d}.png"

a = R("I agree.", 0)
b = R("I agree.", 1)
c = R("I agree.", 2)
scope = [a, b, c]
batch = [a]
full_text = json.dumps([
    {"filename": "p1", "translations": [
        {"id": 1, "en_text": "I agree.", "fa_text": "من هم موافقqm."}]},
], ensure_ascii=False)

results = {"twin_filled_during_stream": False}

def fake_translate(user_prompt, system_instruction, *, timeout=None, on_item=None):
    page1 = {"filename": "p1", "translations": [
        {"id": 1, "en_text": "I agree.", "fa_text": "من هم موافقqm."}]}
    if on_item is not None:
        on_item([page1])
        if (b.translated_text or "").strip() and (c.translated_text or "").strip():
            results["twin_filled_during_stream"] = True
    time.sleep(0.1)
    return full_text

inst._translate_with_gemini = fake_translate

inst._translate_regions_batch(batch, scope=scope)

print("[2] twin filled DURING stream:", results["twin_filled_during_stream"])
print("[3] a:", repr(a.translated_text))
print("[4] b:", repr(b.translated_text))
print("[5] c:", repr(c.translated_text))
ok = results["twin_filled_during_stream"] \
    and a.translated_text == b.translated_text == c.translated_text == "من هم موافقqm."
print("RESULT:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
