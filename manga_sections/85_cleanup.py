# BUILD-STRIP-START
class _MangaTranslatorBody_85:
# BUILD-STRIP-END

    _WM_TEXT_RE = None

    @staticmethod
    def _wm_cleanable_text(text: str) -> bool:
        import os as _os, re as _re
        try:
            if str(_os.environ.get("MANGA_CLEAN_WM", "1") or "1") \
                    .strip().lower() in ("0", "off", "false", "no",
                                         "disabled"):
                return False
        except Exception:
            pass
        try:
            if MangaTranslator._WM_TEXT_RE is None:
                MangaTranslator._WM_TEXT_RE = _re.compile(
                    r"^[A-Z0-9 .\-|&'>]{2,40}$")
                MangaTranslator._WM_DOM_RE = _re.compile(
                    r"\.(?:COM|NET|ORG|IO|CC|ME|XYZ|TO|APP|SCANS)\b")
                MangaTranslator._WM_NAME_RE = _re.compile(
                    r"\b(?:ASURA|SCANS|MANGA ?SCI|KLMANGA)\b")
        except Exception:
            return False
        t = str(text or "").strip().upper()
        t = " ".join(t.split())
        if not t or len(t) > 40:
            return False
        if not MangaTranslator._WM_TEXT_RE.match(t):
            return False
        if MangaTranslator._WM_DOM_RE.search(t):
            return True
        if "ASURA" in t or "SCANS" in t:
            return True
        return False

    def _is_non_english_script(self, text: str) -> bool:

        if not text:
            return True
        allow_en, allow_ko, allow_ja, allow_zh = self._ocr_lang_flags()

        has_latin = False
        has_hangul = False
        has_kana = False
        has_han = False
        for ch in text:
            o = ord(ch)
            if ch.isascii() and ch.isalpha():
                has_latin = True
            elif 0xAC00 <= o <= 0xD7A3:
                has_hangul = True
            elif 0x3040 <= o <= 0x30FF or 0xFF66 <= o <= 0xFF9D:
                has_kana = True
            elif (0x3400 <= o <= 0x9FFF) or (0xF900 <= o <= 0xFAFF) or (0x3000 <= o <= 0x303F):
                has_han = True

        if has_hangul and not allow_ko:
            return True
        if has_kana and not allow_ja:
            return True

        if has_han and not (allow_ja or allow_zh):
            return True

        allowed_any = (
            (has_latin and allow_en)
            or (has_hangul and allow_ko)
            or (has_kana and allow_ja)
            or (has_han and (allow_ja or allow_zh))
        )
        if not allowed_any and (has_latin or has_hangul or has_kana or has_han):
            if has_latin and not (has_hangul or has_kana or has_han):
                try:
                    latin = re.sub(r"[^A-Za-z]", "", str(text))
                    if len(latin) >= 3 and any(c in "AEIOUaeiou" for c in latin):
                        return False
                except Exception:
                    pass
            return True
        return False

    @staticmethod
    def _strip_watermark_tokens(text: str) -> str:

        t = text or ""
        t = DOMAIN_RE.sub(" ", t)
        for w in WATERMARK_PATTERNS:
            if w and re.search(r"(?i)(?<![a-z0-9])" + re.escape(w) + r"(?![a-z0-9])", t):
                t = re.sub(r"(?i)(?<![a-z0-9])" + re.escape(w) + r"(?![a-z0-9])", " ", t)
        return re.sub(r"\s{2,}", " ", t).strip(" \t.,:;!?…")

    @staticmethod
    def _dialogue_despite_watermark(text: str) -> bool:

        residue = DOMAIN_RE.sub(" ", text or "")
        if not residue.strip() or MangaTranslator._is_watermark_text(residue):
            return False
        words = [w for w in re.findall(r"[A-Za-z]{2,}", residue)
                 if any(c in "AEIOUaeiou" for c in w)]
        return len(words) >= 3

    @staticmethod
    def _classify_text(text: str) -> str:

        stripped = (text or "").strip()
        if not stripped:
            return "junk"

        if is_forbidden_sfx(stripped):
            return "sfx"

        latin_core = re.sub(r"[^A-Za-z]", "", stripped)
        _looks_promo = bool(DOMAIN_RE.search(stripped) or PROMO_RE.search(stripped))
        if not _looks_promo and len(stripped) <= 40:
            _low_probe = stripped.lower()
            for _w in WATERMARK_PATTERNS:
                if _w and _w in _low_probe:
                    _looks_promo = True
                    break
        if _looks_promo and MangaTranslator._dialogue_despite_watermark(stripped):
            return "dialogue"
        if len(latin_core) >= 3 and not _looks_promo and re.fullmatch(r"[A-Za-z][A-Za-z\s.'\-]*[.!?…~]*", stripped.replace("...", ".").replace("…", ".")):

            if any(c in "AEIOUaeiou" for c in latin_core):
                return "dialogue"
        if len(latin_core) >= 2 and not _looks_promo and stripped.endswith(("?", "!", "?!", "!?", "...?", "...!")):
            if any(c in "AEIOUaeiou" for c in latin_core):
                return "dialogue"

        low_full = stripped.lower()
        low_compact = re.sub(r"[\s.\-_]", "", low_full)
        alpha_only = re.sub(r"[^\w]", "", stripped, flags=re.UNICODE)
        words = re.findall(r"[A-Za-z\uac00-\ud7a3]+", stripped)
        has_cjk = any(
            0x2E80 <= ord(c) <= 0x9FFF or 0xF900 <= ord(c) <= 0xFAFF
            or 0x3040 <= ord(c) <= 0x30FF or 0xAC00 <= ord(c) <= 0xD7A3
            for c in stripped
        )

        dialogue_short = {
            "i", "im", "i'm", "me", "my", "you", "u", "he", "she", "we", "they",
            "no", "yes", "ok", "okay", "oh", "ah", "eh", "uh", "hm", "hmm",
            "hi", "hey", "yo", "bye", "wow", "yay", "ouch", "ow", "ugh",
            "stop", "go", "run", "help", "wait", "hold", "look", "come",
            "move", "fire", "ready", "now", "true", "lie", "die", "what",
            "why", "how", "who", "where", "when", "huh", "eh?", "ah!",
            "no!", "yes!", "ok!", "oh!", "ah!", "hey!", "wow!", "stop!",
            "go!", "run!", "help!", "wait!", "what?", "why?", "how?",
            "who?", "huh?", "no?", "yes?", "really", "sure", "fine",
            "damn", "shit", "fuck", "hell", "god", "please", "sorry",
            "thanks", "thank", "bye", "later", "never", "always", "maybe",
            "huh", "nah", "yep", "yup", "nope", "yea", "yeah", "yup",
            "one", "two", "all", "any", "out", "off", "up", "down", "in",
            "on", "at", "to", "of", "for", "and", "but", "or", "so",
            "the", "a", "an", "this", "that", "it", "its", "his", "her",
            "our", "your", "their", "us", "them", "him", "do",
            "did", "does", "is", "are", "was", "were", "be", "been",
            "have", "has", "had", "will", "would", "can", "could",
            "should", "must", "may", "might", "let", "get", "got",
            "see", "saw", "know", "knew", "think", "say", "said",
            "tell", "told", "ask", "asked", "came", "went",
            "id", "sir", "boss", "man", "boy", "girl", "kid", "guys",
            "hey!", "what!", "huh!", "no!!", "yes!!", "stop!!", "wait!!",
            "die!", "die!!", "run!", "run!!", "help!", "help!!",

            "much", "rich", "gold", "hard", "find", "gone", "took", "last",
            "tiny", "piece", "way", "need", "want", "money", "carry", "dream",
            "found", "single", "league", "hand", "look", "part",
            "tokyo", "hokkaido", "meiji", "nuggets", "flakes", "prospectors",
            "hmph", "hmpf", "pfft", "pff", "tsk", "grr", "grrr",
            "brr", "brrr", "psst", "shh", "shhh", "mph", "ngh",
            "hm", "hmm", "mm", "mmm", "err", "errm", "hmph.", "hmph!",
        }

        core = re.sub(r"[!?.…~\-]+$", "", low_full).strip()

        _lonely_func = {
            "of", "to", "in", "on", "at", "a", "an", "the", "is", "it", "as",
            "or", "so", "be", "do", "if", "by",
        }
        if len(stripped) <= 3 and core in _lonely_func and not any(c in stripped for c in "!?…"):
            return "junk"

        if core in dialogue_short or low_full in dialogue_short:
            return "dialogue"
        if alpha_only.lower() in dialogue_short:
            return "dialogue"

        if stripped.upper() == "I":
            return "dialogue"

        digits_only = re.sub(r"[^\d]", "", stripped)

        is_progress = bool(re.fullmatch(
            r"[\(\[\{]?\s*\d+\s*/\s*\d+\s*[\)\]\}]?",
            stripped,
        ))
        if is_progress:
            return "dialogue"

        if (
            re.search(r"\d+\s*화", stripped)
            or re.search(r"(?i)\b(?:ch(?:apter)?|ep(?:isode)?)\s*\.?\s*\d+", stripped)
            or re.search(r"(?i)^\d+\s*(?:화|wolat|etdt|chapter|episode)\b", stripped)
            or re.search(r"(?i)\b\d{1,3}\s*화\b", stripped)
            or (re.search(r"(?i)wolat|etdt", stripped) and re.search(r"\d", stripped))
        ):
            return "promo"

        _has_letters = source_has_letters(stripped)
        if not _has_letters:
            if stripped.isdigit() or re.fullmatch(r"[\d\s.%oO]+", stripped):
                return "junk"
            if re.fullmatch(r"[QOIl]?\d{2,}", stripped, re.I):
                return "junk"
            if re.fullmatch(r"[A-Za-z]{0,2}\d{3,}", stripped) and len(digits_only) >= 3:
                return "junk"

            if re.fullmatch(r"[A-Za-z]?\d{2,6}", stripped) and len(stripped) <= 7:
                return "sfx"
            if digits_only and len(stripped) <= 12:
                non_digit_alpha = re.sub(r"[\d\s.%oOQIl]", "", stripped, flags=re.I)
                non_digit_alpha = re.sub(r"[/()\[\]{}]", "", non_digit_alpha)
                if len(non_digit_alpha) <= 2:
                    return "junk"
            if not has_cjk and len(alpha_only) <= 1 and len(stripped) <= 3 and stripped.upper() != "I":
                return "junk"
            if not has_cjk and len(alpha_only) <= 2 and len(stripped) <= 5 and not any(
                c.isalpha() and c.isascii() for c in stripped if len(stripped) > 3
            ):
                return "junk"

        if getattr(MangaTranslator, "_title_skip_enabled", False) \
                or getattr(MangaTranslator._title_tls, "on", False):
            title_pats = getattr(MangaTranslator, "_title_skip_patterns", None) or []
            for pat in title_pats:
                if not pat or len(pat) < 6:
                    continue
                if pat not in low_compact:
                    continue
                remainder = low_compact.replace(pat, "")
                if len(remainder) <= 6 and len(low_compact) <= 40:
                    return "promo"

        if MangaTranslator._is_watermark_text(stripped):
            return "promo"
        if PROMO_RE.search(stripped):
            return "promo"
        if DOMAIN_RE.search(stripped):
            return "promo"
        if low_compact in {
            "org", "com", "net", "www", "http", "https", "wwwcom", "wwworg",
            "comto", "ink", "scans", "scan", "asura", "asuras", "asuran",
        }:
            return "promo"
        if re.fullmatch(r"(?i)[a-z0-9\-]+\.(?:" + "|".join(DOMAIN_TLDS) + r")[a-z]{0,3}", stripped):
            return "promo"
        if re.search(r"(?i)\.(?:com|org|net|io|ink)\b", stripped):
            return "promo"
        if re.search(r"(?i)((like|ike|vortex|kayn|asura|reaper)manga|manga[.\s]?(ink|unk|com|org))", stripped) and len(stripped) <= 24:
            return "promo"
        if low_compact.endswith(("com", "org", "net", "ink", "unk")) and (
            "." in stripped or "scan" in low_compact or "manga" in low_compact or "series" in low_full
        ):
            return "promo"

        if len(words) >= 2 or len(stripped) > 10:
            return "dialogue"

        hangul_chars = HANGUL_RE.findall(stripped)
        hangul_len = sum(len(h) for h in hangul_chars)
        if hangul_len >= 1 and hangul_len == len(alpha_only) and len(stripped) <= 8:
            compact_h = re.sub(r"[^\uac00-\ud7a3]", "", stripped)
            unit = compact_h[:2] if len(compact_h) >= 4 else compact_h[:1]
            if unit and re.fullmatch("(" + re.escape(unit) + ")+", compact_h):
                return "sfx"
            return "dialogue"

        if len(stripped) <= 12 and SFX_WORD_RE.match(stripped):
            if core not in dialogue_short and alpha_only.lower() not in dialogue_short:
                return "sfx"
        if has_cjk:
            return "dialogue"
        if 4 <= len(stripped) <= 24:
            _rep = re.search(r"([a-zA-Z])\1{2,}", stripped)
            _vowrun = re.search(r"[aeiouAEIOU]{3,}", stripped)
            _dvow = re.search(r"(?:aa|oo|uu|ee|ii|AA|OO|UU|EE|II)", stripped)
            _vow = sum(1 for c in stripped if c in "AEIOUaeiou")
            _has_space = re.search(r"[a-z]\s[a-z]", stripped.lower())
            _allcaps = stripped.isupper() and stripped.isalpha()
            if ((_rep or _vowrun or _vow == 0)
                    or (_dvow and _allcaps and "!" in stripped)) \
                    and not _has_space:
                _core_w = core
                if _core_w not in dialogue_short \
                        and alpha_only.lower() not in dialogue_short:
                    return "sfx"

        if (
            3 <= len(stripped) <= 12
            and stripped.isupper()
            and " " not in stripped
            and stripped.isalpha()
        ):
            upper_dialogue = {w.upper() for w in dialogue_short if w.isalpha()}
            if stripped in upper_dialogue:
                return "dialogue"

            _common_upper = {
                "CONTROL", "EVERYTHING", "ORDERS", "ORDER", "SOMETHING",
                "ANYTHING", "NOTHING", "SOMEONE", "ANYONE", "EVERYONE",
                "ANYWHERE", "EVERYWHERE", "SOMEWHERE", "WHATEVER",
                "HOWEVER", "BECAUSE", "WITHOUT", "THROUGH", "BETWEEN",
                "ANOTHER", "ALREADY", "ALWAYS", "NEVER", "REALLY",
                "PROBABLY", "CERTAINLY", "ABSOLUTELY", "COMPLETELY",
                "PERFECTLY", "EXACTLY", "ACTUALLY", "SERIOUSLY",
                "OBVIOUSLY", "FINALLY", "SUDDENLY", "QUICKLY",
                "BEFORE", "AFTER", "UNDER", "OVER", "AGAINST",
                "TOWARD", "TOWARDS", "INSIDE", "OUTSIDE", "AROUND",
                "DURING", "WITHIN", "BEHIND", "BEYOND", "ACROSS",
                "PEOPLE", "PERSON", "FRIEND", "ENEMY", "POWER",
                "POWERS", "WORLD", "PLACE", "THING", "THINGS",
                "RIGHT", "WRONG", "GREAT", "SMALL", "LARGE",
                "FIRST", "LAST", "NEXT", "OTHER", "SAME",
                "STILL", "EVEN", "JUST", "ONLY", "ALSO",
                "ABOUT", "AGAIN", "BEING", "DOING", "GOING",
                "COMING", "LOOKING", "THINKING", "KNOWING",
                "WANTING", "NEEDED", "CALLED", "TURNED", "MADE",
                "SURE", "WHEN", "WHERE", "WHICH", "WHILE",
                "THESE", "THOSE", "THERE", "THEIR", "THEM",
                "YOUR", "YOURS", "MINE", "OURS", "THEIRS",
                "REPORT", "RESISTANCE", "INFORMATION", "AUDIENCE",
                "PUPPETS", "REBELLION", "CLEANERS", "CHOKERS",
                "FESTIVAL", "VENUE", "MICROPHONE", "RANGE",
                "NORMAL", "LORD", "MOMENT", "EFFORT", "RULE",
            }
            if stripped in _common_upper:
                return "dialogue"

            has_strong_repeat = bool(re.search(r"(.)\1{2,}", stripped))
            vowel_count = sum(1 for c in stripped if c in "AEIOU")

            consonant_run = bool(re.search(r"[BCDFGHJKLMNPQRSTVWXYZ]{4,}", stripped))
            ends_with_impact = any(
                stripped.endswith(suf)
                for suf in (
                    "AC", "ACK", "AK", "UM", "OOM", "ANG", "ONG",
                    "ASH", "ISH", "USH", "AMM", "ANN",

                )
            )
            looks_invented = (
                has_strong_repeat
                or consonant_run
                or ends_with_impact
                or (vowel_count == 0 and len(stripped) >= 3)
            )

            if looks_invented:
                return "sfx"

            return "dialogue"

        if not has_cjk and len(alpha_only) <= 2 and len(stripped) <= 4 and stripped.upper() != "I":
            return "junk"

        return "dialogue"

    @staticmethod
    def _column_line_groups(idxs, bbs, rtl: bool = True):
        try:
            if len(idxs) < 4:
                return None
            lines = []
            for i in idxs:
                bb = bbs[i] if (bbs and 0 <= i < len(bbs)) else None
                if bb is None:
                    return None
                bw = float(bb[2] - bb[0])
                bh = float(bb[3] - bb[1])
                if bw <= 0 or bh <= 0:
                    return None
                if bw < bh * 1.15:
                    return None
                lines.append(((float(bb[0]) + float(bb[2])) / 2.0,
                              float(bb[1]), float(bb[3]), i))
            lines.sort(key=lambda t: t[0])
            med_h = sorted(t[2] - t[1] for t in lines)[len(lines) // 2]
            gap_thr = max(0.85 * med_h, 32.0)
            clusters = [[lines[0]]]
            for ln in lines[1:]:
                if ln[0] - clusters[-1][-1][0] > gap_thr:
                    clusters.append([ln])
                else:
                    clusters[-1].append(ln)
            clusters = [c for c in clusters if len(c) >= 2]
            if len(clusters) < 2:
                return None
            spans = [(min(t[1] for t in c), max(t[2] for t in c))
                     for c in clusters]
            for a in range(len(clusters)):
                for b in range(a + 1, len(clusters)):
                    oy = (min(spans[a][1], spans[b][1])
                          - max(spans[a][0], spans[b][0]))
                    short = min(spans[a][1] - spans[a][0],
                                spans[b][1] - spans[b][0])
                    if short <= 0 or oy < short * 0.35:
                        return None
            clusters.sort(
                key=lambda c: -(sum(t[0] for t in c) / len(c)) if rtl
                else (sum(t[0] for t in c) / len(c)))
            return [[t[3] for t in c] for c in clusters]
        except Exception:
            return None

    @staticmethod
    def _group_polys_to_lines(polys_raw) -> list:
        items = []
        for p in list(polys_raw or []):
            try:
                pp = np.asarray(p, dtype=np.float32).reshape(-1, 2)
            except Exception:
                continue
            if pp.shape[0] < 3:
                continue
            items.append([float(pp[:, 0].min()), float(pp[:, 1].min()),
                          float(pp[:, 0].max()), float(pp[:, 1].max())])
        if not items:
            return []
        items.sort(key=lambda b: (b[1], b[0]))
        lines = []
        for b in items:
            bh = max(1.0, b[3] - b[1])
            hit = None
            for ln in lines:
                oy0 = max(b[1], ln[1])
                oy1 = min(b[3], ln[3])
                ov = oy1 - oy0
                if ov > 0.45 * min(bh, ln[3] - ln[1]):
                    hit = ln
                    break
            if hit is not None:
                hit[0] = min(hit[0], b[0])
                hit[1] = min(hit[1], b[1])
                hit[2] = max(hit[2], b[2])
                hit[3] = max(hit[3], b[3])
            else:
                lines.append(list(b))
        lines.sort(key=lambda b: b[1])
        return lines

    def _lama_workers_auto(self) -> int:
        if _extract_phase_active():
            return 1
        try:
            _wa = int(os.environ.get("MANGA_LAMA_WORKERS", "0") or 0)
            if _wa > 0:
                return max(1, min(_wa, 8))
            try:
                _av = float(self._available_ram_gb())
            except Exception:
                _av = 0.0
            try:
                _cores = self._cpu_core_count()
            except Exception:
                _cores = 0
            if _cores >= 8:
                return 8 if _av >= 0.25 else 4
            if _cores >= 6:
                return 5 if _av >= 0.25 else 3
            return 2 if _av >= 0.5 else 1
        except Exception:
            return 1

    def _clean_label(self) -> str:
        return {"lama-manga": "lama.onnx", "lama-big": "big-lama"}.get(
            str(getattr(self, "clean_method", "") or "").lower(), "opencv")

    @staticmethod
    def _is_daily_quota_error(err: Exception) -> bool:

        msg = str(err)
        low = msg.lower()

        daily_markers = (
            "PerDay", "RequestsPerDay", "GenerateRequestsPerDay",
            "per day", "daily quota", "quota per day",
        )
        if any(m in msg or m.lower() in low for m in daily_markers):
            return True

        if any(x in msg for x in ("PerMinute", "PerModel", "PerHour", "rateLimit", "RateLimit")):
            return False
        if any(x in low for x in ("per minute", "per model", "rate limit", "too many requests")):
            return False
        return False

    def _ink_mask_inside_bubble(self, gray: np.ndarray, x0: int, y0: int, x1: int, y1: int) -> np.ndarray:
        crop = gray[y0:y1, x0:x1]
        ch, cw = crop.shape[:2]
        if ch < 8 or cw < 8:
            return np.zeros((ch, cw), dtype=np.uint8)
        med = float(np.median(crop))
        def _mask(dark: bool) -> np.ndarray:
            if dark:
                hard = (crop < max(100, med - 40)).astype(np.uint8) * 255
                flag = cv2.THRESH_BINARY_INV
            else:
                if med < 128:
                    bright_t = max(150, med + 60)
                else:
                    bright_t = min(180, med + 40)
                hard = (crop > bright_t).astype(np.uint8) * 255
                flag = cv2.THRESH_BINARY
            try:
                ad = cv2.adaptiveThreshold(
                    crop, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                    flag, 15, 11,
                )
                mean = cv2.boxFilter(crop, ddepth=cv2.CV_32F, ksize=(15, 15))
                flat = np.abs(crop.astype(np.float32) - mean) < 12.0
                ad[flat] = 0
            except Exception:
                ad = hard
            m = cv2.bitwise_or(hard, ad)
            return cv2.morphologyEx(
                m, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8), iterations=1
            )
        dark_ink = _mask(True)
        dark_cov = float(np.count_nonzero(dark_ink)) / float(max(1, ch * cw))
        if dark_cov > 0.45:
            bright_ink = _mask(False)
            bright_cov = float(np.count_nonzero(bright_ink)) / float(max(1, ch * cw))
            if 0 < bright_cov < dark_cov:
                return bright_ink
        return dark_ink

    @staticmethod
    def _protect_bubble_wall(ink: np.ndarray, gray_crop: np.ndarray) -> np.ndarray:
        ch, cw = ink.shape[:2]
        if ch < 12 or cw < 12:
            return ink
        border = max(6, min(20, min(ch, cw) // 7))
        protected = ink.copy()
        protected[:border, :] = 0
        protected[-border:, :] = 0
        protected[:, :border] = 0
        protected[:, -border:] = 0
        try:
            edges = cv2.Canny(gray_crop, 50, 120)
            edges = cv2.dilate(edges, np.ones((2, 2), np.uint8), iterations=1)
            n, lab, st, _ = cv2.connectedComponentsWithStats(edges, connectivity=8)
            wall = np.zeros_like(edges)
            for i in range(1, n):
                a = int(st[i, cv2.CC_STAT_AREA])
                bw = int(st[i, cv2.CC_STAT_WIDTH])
                bh = int(st[i, cv2.CC_STAT_HEIGHT])
                ls, ss = max(bw, bh), max(1, min(bw, bh))
                if ss <= 5 and ls >= max(18, int(0.25 * max(ch, cw))):
                    wall[lab == i] = 255
                elif a > 0.08 * ch * cw and ss <= 8:
                    wall[lab == i] = 255
            wall = cv2.dilate(wall, np.ones((2, 2), np.uint8), iterations=1)
            protected = cv2.bitwise_and(protected, cv2.bitwise_not(wall))
        except Exception:
            pass
        n2, lab2, st2, _ = cv2.connectedComponentsWithStats(protected, connectivity=8)
        keep = np.zeros_like(protected)
        page_a = float(max(1, ch * cw))
        for i in range(1, n2):
            a = int(st2[i, cv2.CC_STAT_AREA])
            bw = int(st2[i, cv2.CC_STAT_WIDTH])
            bh = int(st2[i, cv2.CC_STAT_HEIGHT])
            if a < 3:
                continue
            ls, ss = max(bw, bh), max(1, min(bw, bh))
            if ss <= 3 and ls >= int(0.30 * max(ch, cw)):
                continue
            if a > 0.20 * page_a:
                continue
            if ls >= int(0.70 * max(ch, cw)) and ss <= 6:
                continue
            keep[lab2 == i] = 255
        keep = cv2.dilate(keep, np.ones((2, 2), np.uint8), iterations=1)
        return keep

    @staticmethod
    def _drop_non_text_components(ink: np.ndarray, ch: int, cw: int) -> np.ndarray:
        try:
            n, lab, st, _ = cv2.connectedComponentsWithStats(ink, connectivity=8)
        except Exception:
            return ink
        keep = np.zeros_like(ink)
        crop_area = float(max(1, ch * cw))
        for i in range(1, n):
            a = int(st[i, cv2.CC_STAT_AREA])
            if a < 6:
                continue
            bw = int(st[i, cv2.CC_STAT_WIDTH])
            bh = int(st[i, cv2.CC_STAT_HEIGHT])
            if a > 0.12 * crop_area:
                continue
            if bh > 0.50 * ch or bw > 0.90 * cw:
                continue
            keep[lab == i] = 255
        return keep

    def _ink_mask_from_boxes(self, image: np.ndarray, boxes) -> Optional[np.ndarray]:
        try:
            h_img, w_img = image.shape[:2]
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            out = np.zeros((h_img, w_img), dtype=np.uint8)
            for b in boxes:
                pts = np.asarray(b, dtype=np.int32).reshape(-1, 2)
                if pts.shape[0] < 3:
                    continue
                x0, y0 = max(0, int(pts[:, 0].min())), max(0, int(pts[:, 1].min()))
                x1, y1 = min(w_img, int(pts[:, 0].max())), min(h_img, int(pts[:, 1].max()))
                if x1 - x0 < 12 or y1 - y0 < 12:
                    continue
                ink = self._ink_mask_inside_bubble(gray, x0, y0, x1, y1)
                ch, cw = ink.shape[:2]
                ink = self._protect_bubble_wall(ink, gray[y0:y1, x0:x1])
                ink = self._drop_non_text_components(ink, ch, cw)
                if int(np.count_nonzero(ink)) > 0.35 * ch * cw:
                    continue
                ink = cv2.morphologyEx(ink, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
                ink = cv2.dilate(ink, np.ones((3, 3), np.uint8), iterations=1)
                out[y0:y1, x0:x1] = cv2.bitwise_or(out[y0:y1, x0:x1], ink)
            return out
        except Exception:
            return None

    def _build_text_mask(self, image: np.ndarray, regions: List[TextRegion]) -> np.ndarray:
        h_img, w_img = image.shape[:2]
        text_mask = np.zeros((h_img, w_img), dtype=np.uint8)
        promo_sfx_mask = np.zeros((h_img, w_img), dtype=np.uint8)
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        red_mask1 = cv2.inRange(
            hsv, np.array([0, 65, 45], dtype=np.uint8),
            np.array([12, 255, 255], dtype=np.uint8)
        )
        red_mask2 = cv2.inRange(
            hsv, np.array([168, 65, 45], dtype=np.uint8),
            np.array([180, 255, 255], dtype=np.uint8)
        )
        red_frame_mask = cv2.bitwise_or(red_mask1, red_mask2)
        for region in regions:
            ocr_only = list(getattr(region, "ocr_polys", None) or [])
            polys = ocr_only or list(getattr(region, "boxes", None) or [])
            if not polys:
                continue
            if not ocr_only:
                ink_full = self._ink_mask_from_boxes(image, polys)
                if ink_full is not None and np.any(ink_full):
                    text_mask = cv2.bitwise_or(text_mask, ink_full)
                continue
            region_mask = np.zeros((h_img, w_img), dtype=np.uint8)
            points_all = []
            for poly in polys:
                try:
                    pts = np.asarray(poly, dtype=np.int32).reshape(-1, 1, 2)
                except Exception:
                    continue
                if pts.shape[0] < 3:
                    continue
                cv2.fillPoly(region_mask, [pts], 255)
                points_all.append(pts.reshape(-1, 2))
            if not np.any(region_mask):
                continue
            style = str(getattr(region, "bubble_style", "") or "").lower()
            kind = str(getattr(region, "kind", "") or "").lower()
            is_ornate = style in {
                "narrator_ornate", "fantasy_title", "ornate_narrator",
                "decorative_title", "title"
            } or kind in {"narrator_ornate", "fantasy_title", "title"}
            if is_ornate and points_all:
                pts = np.concatenate(points_all, axis=0)
                x0 = max(0, int(np.min(pts[:, 0])))
                y0 = max(0, int(np.min(pts[:, 1])))
                x1 = min(w_img, int(np.max(pts[:, 0])) + 1)
                y1 = min(h_img, int(np.max(pts[:, 1])) + 1)
                if x1 > x0 and y1 > y0:
                    rw, rh = x1 - x0, y1 - y0
                    pad_x = max(8, int(rw * 0.12))
                    pad_y = max(6, int(rh * 0.18))
                    ex0 = max(0, x0 - pad_x)
                    ey0 = max(0, y0 - pad_y)
                    ex1 = min(w_img, x1 + pad_x)
                    ey1 = min(h_img, y1 + pad_y)
                    expanded = np.zeros_like(region_mask)
                    expanded[ey0:ey1, ex0:ex1] = 255
                    red_roi = red_frame_mask[ey0:ey1, ex0:ex1]
                    expanded_roi = expanded[ey0:ey1, ex0:ex1]
                    expanded_roi[red_roi > 0] = 0
                    region_mask = cv2.bitwise_or(region_mask, expanded)
            text_mask = cv2.bitwise_or(text_mask, region_mask)
            if kind in ("promo", "sfx"):
                promo_sfx_mask = cv2.bitwise_or(promo_sfx_mask, region_mask)
        if not np.any(text_mask):
            return text_mask
        smooth_done, rest, rest_hint = self._bubble_aware_mask(image, text_mask)
        if np.any(rest):
            rest = self._grow_mask_over_halo(image, rest, rest_hint)
            rest = self._add_purple_halo_to_mask(image, rest)
            rest = self._tighten_mask_to_ink(image, rest)
            rest = self._extend_mask_by_ink_color(image, rest, rest_hint)
        text_mask = cv2.bitwise_or(smooth_done, rest)
        if np.any(promo_sfx_mask):
            big_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
            promo_sfx_dilated = cv2.dilate(
                promo_sfx_mask, big_kernel, iterations=3
            )
            text_mask = cv2.bitwise_or(text_mask, promo_sfx_dilated)
        pad = max(0, int(getattr(self, "mask_padding", 3) or 3))
        if pad > 0:
            k = 2 * pad + 1
            pad_kernel = cv2.getStructuringElement(
                cv2.MORPH_ELLIPSE, (k, k)
            )
            text_mask = cv2.dilate(text_mask, pad_kernel, iterations=1)
        return text_mask

    @staticmethod
    def _grow_mask_over_halo(image: np.ndarray, mask: np.ndarray, hint: Optional[np.ndarray] = None) -> np.ndarray:
        try:
            if mask is None or not np.any(mask):
                return mask
            H, W = mask.shape[:2]
            base = (mask > 0).astype(np.uint8)
            n, lab, st, _ = cv2.connectedComponentsWithStats(base, connectivity=8)
            out = base.copy()
            lab_img = cv2.cvtColor(image, cv2.COLOR_BGR2LAB).astype(np.float32)
            for i in range(1, n):
                bx, by = int(st[i, cv2.CC_STAT_LEFT]), int(st[i, cv2.CC_STAT_TOP])
                bw, bh = int(st[i, cv2.CC_STAT_WIDTH]), int(st[i, cv2.CC_STAT_HEIGHT])
                if bw * bh < 40:
                    continue
                line_h = max(6, min(bw, bh))
                hk = 1.0
                if hint is not None:
                    hv = int(hint[lab == i].max()) if (lab == i).any() else 0
                    if hv > 0:
                        hk = hv / 10.0
                margin = int(np.clip(round(line_h * 0.30 * hk), 7, 40))
                pad = margin * 3
                x0, y0 = max(0, bx - pad), max(0, by - pad)
                x1, y1 = min(W, bx + bw + pad), min(H, by + bh + pad)
                comp = (lab[y0:y1, x0:x1] == i).astype(np.uint8)
                allm = base[y0:y1, x0:x1]
                crop = image[y0:y1, x0:x1]
                clab = lab_img[y0:y1, x0:x1]
                k = 2 * margin + 1
                near = cv2.dilate(comp, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
                kf = 2 * margin * 2 + 1
                far = cv2.dilate(comp, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kf, kf)))
                ring = (far > 0) & (near == 0) & (allm == 0)
                if int(ring.sum()) < 30:
                    ring = (far > 0) & (comp == 0) & (allm == 0)
                if int(ring.sum()) < 30:
                    continue
                valid = (allm == 0).astype(np.float32)
                bg = np.zeros_like(clab)
                kk = max(9, (2 * margin * 2) | 1)
                for c in range(3):
                    num = cv2.blur(clab[:, :, c] * valid, (kk, kk))
                    den = cv2.blur(valid, (kk, kk))
                    bg[:, :, c] = num / np.maximum(den, 1e-3)
                ring_med = np.median(clab[ring], axis=0)
                ring_std = float(clab[ring].std(axis=0).mean())
                if ring_std < 9.0:
                    bg[:] = ring_med
                else:
                    bg = 0.5 * bg + 0.5 * ring_med
                dE = np.sqrt(((clab - bg) ** 2).sum(axis=2))
                thr = 22.0 if ring_std < 9.0 else max(30.0, ring_std * 2.2)
                cand = ((dE > thr) & (near > 0) & (allm == 0)).astype(np.uint8)
                grown = comp.copy()
                kern3 = np.ones((3, 3), np.uint8)
                for _ in range(margin):
                    nxt = cv2.dilate(grown, kern3) & (cand | grown)
                    if np.array_equal(nxt, grown):
                        break
                    grown = nxt
                add = (grown > 0) & (comp == 0)
                if not add.any():
                    continue
                cand_all = (dE > thr) & (allm == 0)
                nc, cl, cst, _ = cv2.connectedComponentsWithStats(cand_all.astype(np.uint8), connectivity=8)
                big = np.zeros(cand_all.shape, dtype=bool)
                inner = cv2.dilate(comp, cv2.getStructuringElement(
                    cv2.MORPH_ELLIPSE, (2 * max(2, margin // 2) + 1,) * 2)) > 0
                for j in range(1, nc):
                    area = int(cst[j, cv2.CC_STAT_AREA])
                    if area < 12:
                        continue
                    cj = cl == j
                    if not (cj & add).any():
                        continue
                    outside = int((cj & (near == 0)).sum())
                    if outside > 0.6 * area and area > 1.5 * int(comp.sum()) ** 0.5 * margin:
                        big |= (cj & ~inner)
                add &= ~big
                if not add.any():
                    continue
                add_u8 = add.astype(np.uint8)
                add_u8 = cv2.morphologyEx(add_u8, cv2.MORPH_CLOSE, kern3, iterations=1)
                sub = out[y0:y1, x0:x1]
                sub[add_u8 > 0] = 1
        except Exception:
            return mask
        return (out * 255).astype(np.uint8)

    @staticmethod
    def _tighten_mask_to_ink(image: np.ndarray, mask: np.ndarray) -> np.ndarray:
        try:
            if mask is None or not np.any(mask):
                return mask
            H, W = mask.shape[:2]
            base = (mask > 0).astype(np.uint8)
            n, lab, st, _ = cv2.connectedComponentsWithStats(base, connectivity=8)
            out = np.zeros_like(base)
            lab_img = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
            for i in range(1, n):
                bx, by = int(st[i, cv2.CC_STAT_LEFT]), int(st[i, cv2.CC_STAT_TOP])
                bw, bh = int(st[i, cv2.CC_STAT_WIDTH]), int(st[i, cv2.CC_STAT_HEIGHT])
                x0, y0 = max(0, bx - 12), max(0, by - 12)
                x1, y1 = min(W, bx + bw + 12), min(H, by + bh + 12)
                zone = (lab[y0:y1, x0:x1] == i)
                zone_u8 = zone.astype(np.uint8)
                area = int(zone_u8.sum())
                if area < 60:
                    out[y0:y1, x0:x1][zone] = 1
                    continue
                line_h = max(8, min(bw, bh))
                k = int(np.clip(line_h * 1.1, 21, 71)) | 1
                crop = lab_img[y0:y1, x0:x1]
                outside = (zone_u8 == 0)
                if int(outside.sum()) < 30:
                    out[y0:y1, x0:x1][zone] = 1
                    continue
                filled = crop.astype(np.float32).copy()
                ov = outside.astype(np.float32)
                kk = max(15, k // 2 * 2 + 1)
                for c in range(3):
                    num = cv2.blur(filled[:, :, c] * ov, (kk, kk))
                    den = cv2.blur(ov, (kk, kk))
                    est = num / np.maximum(den, 1e-3)
                    ch = filled[:, :, c]
                    ch[zone] = est[zone]
                    far = zone & (den < 0.02)
                    if far.any():
                        ch[far] = float(np.median(crop[:, :, c][outside]))
                bg_est = np.empty_like(crop)
                src_for_med = np.where(zone[..., None], filled, crop.astype(np.float32))
                src_for_med = np.clip(src_for_med, 0, 255).astype(np.uint8)
                bg = cv2.medianBlur(src_for_med, 5)
                bg = cv2.GaussianBlur(bg, (0, 0), max(2.0, k / 6.0)).astype(np.float32)
                bgf = np.where(zone[..., None], bg, crop.astype(np.float32))
                d = np.sqrt(((crop.astype(np.float32) - bgf) ** 2).sum(axis=2))
                ring = (cv2.dilate(zone_u8, np.ones((15, 15), np.uint8)) > 0) & outside
                if int(ring.sum()) >= 30:
                    hp = np.abs(crop.astype(np.float32) -
                                cv2.GaussianBlur(crop.astype(np.float32), (0, 0), 3.0))
                    noise = float(np.median(hp[ring].max(axis=1))) if hp[ring].size else 3.0
                    thr = max(16.0, 4.0 * noise + 6.0)
                else:
                    thr = 22.0
                ink = (d > thr) & zone
                cov = float(ink.sum()) / float(area)
                if cov < 0.015 or cov > 0.85:
                    out[y0:y1, x0:x1][zone] = 1
                    continue
                ink_u8 = ink.astype(np.uint8)
                ink_u8 = cv2.morphologyEx(ink_u8, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
                grow = int(np.clip(round(line_h * 0.08), 2, 5))
                ink_u8 = cv2.dilate(ink_u8, cv2.getStructuringElement(
                    cv2.MORPH_ELLIPSE, (2 * grow + 1, 2 * grow + 1)))
                nn, ll, ss, _ = cv2.connectedComponentsWithStats(ink_u8, connectivity=8)
                keep = np.zeros_like(ink_u8)
                for j in range(1, nn):
                    if int(ss[j, cv2.CC_STAT_AREA]) >= 6:
                        keep[ll == j] = 1
                keep &= zone_u8
                sub = out[y0:y1, x0:x1]
                sub[keep > 0] = 1
            return (out * 255).astype(np.uint8)
        except Exception:
            return mask

    @staticmethod
    def _extend_mask_by_ink_color(image: np.ndarray, mask: np.ndarray, hint: Optional[np.ndarray] = None) -> np.ndarray:
        try:
            if mask is None or not np.any(mask):
                return mask
            H, W = mask.shape[:2]
            base = (mask > 0).astype(np.uint8)
            n, lab, st, _ = cv2.connectedComponentsWithStats(base, connectivity=8)
            out = base.copy()
            lab_img = cv2.cvtColor(image, cv2.COLOR_BGR2LAB).astype(np.float32)
            for i in range(1, n):
                area0 = int(st[i, cv2.CC_STAT_AREA])
                if area0 < 80:
                    continue
                bx, by = int(st[i, cv2.CC_STAT_LEFT]), int(st[i, cv2.CC_STAT_TOP])
                bw, bh = int(st[i, cv2.CC_STAT_WIDTH]), int(st[i, cv2.CC_STAT_HEIGHT])
                line_h = max(8, min(bw, bh))
                hk = 1.0
                if hint is not None:
                    hv = int(hint[lab == i].max()) if (lab == i).any() else 0
                    if hv > 0:
                        hk = hv / 10.0
                reach = int(np.clip(line_h * 0.9 * hk, 10, 80))
                x0, y0 = max(0, bx - reach - 4), max(0, by - reach - 4)
                x1, y1 = min(W, bx + bw + reach + 4), min(H, by + bh + reach + 4)
                comp = (lab[y0:y1, x0:x1] == i)
                crop = lab_img[y0:y1, x0:x1]
                px = crop[comp]
                if px.shape[0] < 40:
                    continue
                q = (px / 24.0).astype(np.int32)
                keys = q[:, 0] * 10000 + q[:, 1] * 100 + q[:, 2]
                vals, cnts = np.unique(keys, return_counts=True)
                top = vals[np.argmax(cnts)]
                sel = keys == top
                if sel.sum() < 0.08 * px.shape[0]:
                    continue
                ink_col = px[sel].mean(axis=0)
                dil = cv2.dilate(comp.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
                ring = dil & ~comp
                if ring.sum() < 20:
                    continue
                ring_col = np.median(crop[ring], axis=0)
                if float(np.linalg.norm(ring_col - ink_col)) < 40.0:
                    continue
                dcol = np.sqrt(((crop - ink_col) ** 2).sum(axis=2))
                cand = (dcol < 26.0)
                grown = comp.astype(np.uint8)
                allowed = (cand | comp).astype(np.uint8)
                k3 = np.ones((3, 3), np.uint8)
                for _ in range(reach):
                    nxt = cv2.dilate(grown, k3) & allowed
                    if np.array_equal(nxt, grown):
                        break
                    grown = nxt
                added = (grown > 0) & ~comp
                added_n = int(added.sum())
                if added_n == 0 or added_n > 1.2 * int(comp.sum()):
                    continue
                add_u8 = cv2.dilate(added.astype(np.uint8), k3)
                sub = out[y0:y1, x0:x1]
                sub[(add_u8 > 0) & (allowed > 0)] = 1
            return (out * 255).astype(np.uint8)
        except Exception:
            return mask

    @staticmethod
    def _bubble_kind_params(crop_lab: np.ndarray, bgmask: np.ndarray, comp: np.ndarray,
                            margin: int, line_h: int, cw: int, ch: int):
        try:
            L = crop_lab[:, :, 0]
            bg_vals = L[bgmask]
            if bg_vals.size < 30:
                return "bubble_light", 0.35, 5.0
            bg_med = float(np.median(bg_vals))
            bg_std = float(np.std(bg_vals))
            ys, xs = np.where(bgmask)
            bx0, bx1, by0, by1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
            bbox_area = float(max(1, (bx1 - bx0 + 1) * (by1 - by0 + 1)))
            fill = float(bgmask.sum()) / bbox_area
            border = np.zeros_like(bgmask, dtype=bool)
            b = 2
            border[:b, :] = True; border[-b:, :] = True; border[:, :b] = True; border[:, -b:] = True
            border_bg = float((bgmask & border).sum()) / float(max(1, border.sum()))
            near = cv2.dilate(comp, cv2.getStructuringElement(
                cv2.MORPH_ELLIPSE, (2 * (margin * 3) + 1,) * 2)) > 0
            far_zone = ~(cv2.dilate(comp, cv2.getStructuringElement(
                cv2.MORPH_ELLIPSE, (2 * (margin * 3) + 1,) * 2)) > 0)
            nb = ((~bgmask) & (comp == 0)).astype(np.uint8)
            nn_, nl_, nst_, _ = cv2.connectedComponentsWithStats(nb, connectivity=8)
            wall_px = np.zeros(nb.shape, dtype=bool)
            for j in range(1, nn_):
                jx, jy = int(nst_[j, cv2.CC_STAT_LEFT]), int(nst_[j, cv2.CC_STAT_TOP])
                jw, jh = int(nst_[j, cv2.CC_STAT_WIDTH]), int(nst_[j, cv2.CC_STAT_HEIGHT])
                big_ = int(nst_[j, cv2.CC_STAT_AREA]) > 40
                if big_ and (jx <= 0 or jy <= 0 or jx + jw >= cw or jy + jh >= ch):
                    wall_px |= (nl_ == j)
            wall_near = bool((wall_px & near).sum() > 0.02 * float(max(1, near.sum())))
            wall_far = bool((wall_px & far_zone).sum() > 0.004 * float(max(1, far_zone.sum())))
            if bg_std > 12.0:
                pol = "gradient"
            elif bg_med < 95.0:
                pol = "dark"
            else:
                pol = "light"
            n_wall_comps = 0
            n_dashes = 0
            side_counts: Dict[str, int] = {}
            _ty, _tx = np.where(comp > 0)
            tcx, tcy = (float(_tx.mean()), float(_ty.mean())) if _tx.size else (cw / 2.0, ch / 2.0)
            for j in range(1, nn_):
                a_ = int(nst_[j, cv2.CC_STAT_AREA])
                jx, jy = int(nst_[j, cv2.CC_STAT_LEFT]), int(nst_[j, cv2.CC_STAT_TOP])
                jw, jh = int(nst_[j, cv2.CC_STAT_WIDTH]), int(nst_[j, cv2.CC_STAT_HEIGHT])
                if 6 <= a_ <= 200 and max(jw, jh) <= 30 and (far_zone[min(ch - 1, jy + jh // 2),
                                                                     min(cw - 1, jx + jw // 2)]):
                    n_dashes += 1
                    continue
                if a_ > 40 and (jx <= 0 or jy <= 0 or jx + jw >= cw or jy + jh >= ch):
                    ccx, ccy = jx + jw / 2.0, jy + jh / 2.0
                    dxs, dys = ccx - tcx, ccy - tcy
                    side = (("B" if dys > 0 else "T") if abs(dys) * cw >= abs(dxs) * ch
                            else ("R" if dxs > 0 else "L"))
                    side_counts[side] = side_counts.get(side, 0) + 1
            n_wall_comps = max(side_counts.values()) if side_counts else 0
            wall_chroma = 0.0
            if wall_px.any():
                wa = crop_lab[:, :, 1][wall_px] - 128.0
                wb = crop_lab[:, :, 2][wall_px] - 128.0
                wall_chroma = float(np.median(np.sqrt(wa * wa + wb * wb)))
            solidity = 1.0
            try:
                cnts, _ = cv2.findContours(bgmask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                if cnts:
                    cmax = max(cnts, key=cv2.contourArea)
                    hull_a = float(cv2.contourArea(cv2.convexHull(cmax)))
                    if hull_a > 100:
                        solidity = float(cv2.contourArea(cmax)) / hull_a
            except Exception:
                pass
            has_wall = wall_near or wall_far
            if has_wall and wall_chroma > 38.0 and pol in ("dark", "gradient"):
                return "system_window", 0.30, 4.0
            if has_wall and n_dashes >= 10:
                return "bubble_dashed", 0.30, 4.0
            if has_wall and n_wall_comps >= 2:
                return "bubble_double", 0.30, 4.0
            if wall_near:
                return "bubble_spiky", 0.25, 3.0
            if wall_far:
                if fill > 0.90 and border_bg < 0.5:
                    return ("caption_dark" if pol != "light" else "caption"), 0.35, 5.0
                if solidity < 0.82:
                    return "bubble_jagged", 0.28, 3.5
                return "bubble_" + pol, 0.35, 5.0
            return "free_" + pol, 0.45, 7.0
        except Exception:
            return "bubble_light", 0.35, 5.0

    @staticmethod
    def _art_kind(crop_lab: np.ndarray, comp: np.ndarray, margin: int):
        try:
            L = crop_lab[:, :, 0]
            k1 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * max(2, margin // 2) + 1,) * 2)
            k2 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * margin * 2 + 1,) * 2)
            k3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * margin * 3 + 1,) * 2)
            d1 = cv2.dilate(comp, k1) > 0
            d2 = cv2.dilate(comp, k2) > 0
            d3 = cv2.dilate(comp, k3) > 0
            inner = d1 & (comp == 0)
            mid = d2 & ~d1
            outer = d3 & ~d2
            if inner.sum() < 20 or outer.sum() < 20:
                return "art_text", 1.0, 1.0
            mi, mo = float(np.median(L[inner])), float(np.median(L[outer]))
            mmid = float(np.median(L[mid])) if mid.sum() > 10 else (mi + mo) / 2.0
            so = float(L[outer].std())
            sm = float(L[mid].std()) if mid.sum() > 10 else so
            edges = cv2.Canny(cv2.GaussianBlur(np.clip(L, 0, 255).astype(np.uint8), (0, 0), 1.6), 35, 90) > 0
            edens = float(edges[d2 & (comp == 0)].mean()) if (d2 & (comp == 0)).any() else 0.0
            if abs(mi - mo) > 14.0 and sm < 22.0 and edens < 0.10 and (mi - mmid) * (mmid - mo) > 0 and abs(mi - mmid) > 4.0 and abs(mmid - mo) > 4.0:
                return "glow_text", 1.8, 1.2
            if edens > 0.16:
                return "tension_text", 1.4, 1.5
            if so < 28.0 and edens < 0.10:
                return "free_textured", 1.0, 1.0
            return "art_text", 1.0, 1.0
        except Exception:
            return "art_text", 1.0, 1.0

    @staticmethod
    def _bubble_aware_mask(image: np.ndarray, mask: np.ndarray):
        done = np.zeros(mask.shape[:2], np.uint8)
        rest = np.zeros(mask.shape[:2], np.uint8)
        hint = np.zeros(mask.shape[:2], np.uint8)
        kinds_seen: Dict[str, int] = {}
        try:
            H, W = mask.shape[:2]
            base = (mask > 0).astype(np.uint8)
            n, lab, st, _ = cv2.connectedComponentsWithStats(base, connectivity=8)
            lab_img = cv2.cvtColor(image, cv2.COLOR_BGR2LAB).astype(np.float32)
            k3 = np.ones((3, 3), np.uint8)
            for i in range(1, n):
                bx, by = int(st[i, cv2.CC_STAT_LEFT]), int(st[i, cv2.CC_STAT_TOP])
                bw, bh = int(st[i, cv2.CC_STAT_WIDTH]), int(st[i, cv2.CC_STAT_HEIGHT])
                comp_full = (lab == i)
                if bw * bh < 40:
                    done[comp_full] = 1
                    continue
                line_h = max(8, min(bw, bh))
                margin = int(np.clip(round(line_h * 0.35), 6, 30))
                pad = max(56, margin * 4, int(line_h * 2.5))
                x0, y0 = max(0, bx - pad), max(0, by - pad)
                x1, y1 = min(W, bx + bw + pad), min(H, by + bh + pad)
                comp = comp_full[y0:y1, x0:x1].astype(np.uint8)
                allm = base[y0:y1, x0:x1]
                ch, cw = comp.shape
                crop = lab_img[y0:y1, x0:x1]
                near_big = cv2.dilate(comp, cv2.getStructuringElement(
                    cv2.MORPH_ELLIPSE, (2 * margin * 2 + 1,) * 2))
                ring = (near_big > 0) & (allm == 0)
                if int(ring.sum()) < 40:
                    rest[comp_full] = 1
                    continue
                def _find_bg(textured: bool):
                    sig = 2.2 if textured else 1.2
                    sm = cv2.GaussianBlur(crop, (0, 0), sig)
                    gx = cv2.Sobel(sm, cv2.CV_32F, 1, 0, ksize=3)
                    gy = cv2.Sobel(sm, cv2.CV_32F, 0, 1, ksize=3)
                    grad = np.sqrt((gx ** 2 + gy ** 2).sum(axis=2))
                    g_ring = grad[ring]
                    med_g = float(np.percentile(g_ring, 50))
                    if not textured and med_g > 7.0:
                        return None
                    if textured:
                        tau = max(10.0, 1.2 * float(np.percentile(g_ring, 85)) + 3.0)
                    else:
                        tau = max(6.0, 3.0 * med_g + 4.0)
                    smooth = (grad < tau).astype(np.uint8)
                    smooth = cv2.morphologyEx(smooth, cv2.MORPH_OPEN, k3)
                    nc, cl, cst, _ = cv2.connectedComponentsWithStats(smooth, connectivity=4)
                    if nc <= 1:
                        return None
                    ring_labels = cl[ring]
                    ring_labels = ring_labels[ring_labels > 0]
                    if ring_labels.size < 0.35 * int(ring.sum()):
                        return None
                    vals, cnts = np.unique(ring_labels, return_counts=True)
                    if float(cnts.max()) < 0.35 * int(ring.sum()):
                        return None
                    bgm = (cl == vals[int(np.argmax(cnts))])
                    if textured:
                        med_col = np.median(crop[ring], axis=0)
                        dcol = np.sqrt(((crop - med_col) ** 2).sum(axis=2))
                        lim = max(32.0, 2.5 * float(np.sqrt(((crop[ring] - med_col) ** 2).sum(axis=1)).std()))
                        bgm &= (dcol < lim)
                    return bgm
                bgmask = _find_bg(False)
                if bgmask is None:
                    ak, hm_, km_ = MangaTranslator._art_kind(crop, comp, margin)
                    bgmask = None if ak in ("art_text", "free_textured") else _find_bg(True)
                    if bgmask is None:
                        rest[comp_full] = 1
                        kinds_seen[ak] = kinds_seen.get(ak, 0) + 1
                        hint[comp_full] = int(round(hm_ * 10))
                        continue
                    kind_b, p_margin, p_keep = ak, 0.35 * hm_, 5.0 * km_
                else:
                    kind_b, p_margin, p_keep = MangaTranslator._bubble_kind_params(
                        crop, bgmask, comp, margin, line_h, cw, ch)
                nonbg = (~bgmask).astype(np.uint8)
                margin = max(5, int(round(line_h * p_margin)))
                kinds_seen[kind_b] = kinds_seen.get(kind_b, 0) + 1
                if kind_b in ("bubble_light", "bubble_dark", "caption", "caption_dark"):
                    rest[comp_full] = 1
                    continue
                zone2 = cv2.dilate(comp, k3, iterations=2)
                zone_m = cv2.dilate(comp, cv2.getStructuringElement(
                    cv2.MORPH_ELLIPSE, (2 * margin + 1,) * 2))
                small = max(2, int(round(line_h * 0.12)))
                zone_s = cv2.dilate(comp, cv2.getStructuringElement(
                    cv2.MORPH_ELLIPSE, (2 * small + 1,) * 2))
                nn, nl, nst, _ = cv2.connectedComponentsWithStats(nonbg, connectivity=8)
                result = np.zeros((ch, cw), np.uint8)
                comp_area = float(comp.sum())
                for j in range(1, nn):
                    cj = (nl == j)
                    if not (cj & (zone2 > 0)).any():
                        continue
                    a = int(nst[j, cv2.CC_STAT_AREA])
                    jx, jy = int(nst[j, cv2.CC_STAT_LEFT]), int(nst[j, cv2.CC_STAT_TOP])
                    jw, jh = int(nst[j, cv2.CC_STAT_WIDTH]), int(nst[j, cv2.CC_STAT_HEIGHT])
                    touches = (jx <= 0 or jy <= 0 or jx + jw >= cw or jy + jh >= ch)
                    if (not touches) and a <= p_keep * comp_area:
                        result[cj & (zone_m > 0)] = 1
                        if a <= 0.5 * p_keep * comp_area:
                            result[cj] = 1
                    else:
                        result[cj & (zone_s > 0)] = 1
                result = cv2.dilate(result, k3, iterations=1)
                result &= (zone_m > 0) | (cv2.dilate(result, k3) > 0)
                if int(result.sum()) < 0.01 * comp_area:
                    rest[comp_full] = 1
                    continue
                sub = done[y0:y1, x0:x1]
                sub[result > 0] = 1
        except Exception:
            return mask, np.zeros_like(mask), np.zeros(mask.shape[:2], np.uint8)
        if kinds_seen:
            print("  [*] نوع زمینه/حباب: " + "، ".join(f"{k}×{v}" for k, v in kinds_seen.items()))
        return (done * 255).astype(np.uint8), (rest * 255).astype(np.uint8), hint

    @staticmethod
    def _add_purple_halo_to_mask(image: np.ndarray, mask: np.ndarray) -> np.ndarray:
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        lower_purple = np.array([125, 40, 40], dtype=np.uint8)
        upper_purple = np.array([160, 255, 255], dtype=np.uint8)
        purple = cv2.inRange(hsv, lower_purple, upper_purple)
        near = cv2.dilate(mask, np.ones((9, 9), np.uint8), iterations=1)
        purple_near_text = cv2.bitwise_and(purple, near)
        if np.any(purple_near_text):
            mask = cv2.bitwise_or(mask, purple_near_text)
        return mask

    @staticmethod
    def _flat_fill_uniform_components(
        image: np.ndarray, mask: np.ndarray, std_thresh: float = 9.0, min_ring_px: int = 40
    ) -> Tuple[np.ndarray, np.ndarray]:
        filled = image.copy()
        remaining = np.zeros(mask.shape, dtype=np.uint8)
        if mask is None or not np.any(mask):
            return filled, remaining
        bin_mask = (mask > 0).astype(np.uint8)
        n, labels, stats, _ = cv2.connectedComponentsWithStats(bin_mask, connectivity=8)
        ring_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21))
        for i in range(1, n):
            comp = (labels == i)
            comp_u8 = comp.astype(np.uint8) * 255
            ring = cv2.dilate(comp_u8, ring_kernel, iterations=1) > 0
            ring &= ~comp
            ring_count = int(np.count_nonzero(ring))
            if ring_count < min_ring_px:
                remaining[comp] = 255
                continue
            ring_px = image[ring].astype(np.float32)
            if float(ring_px.std(axis=0).max()) > std_thresh:
                remaining[comp] = 255
                continue
            bg_color = np.median(ring_px, axis=0)
            x, y, w, h = (
                int(stats[i, cv2.CC_STAT_LEFT]), int(stats[i, cv2.CC_STAT_TOP]),
                int(stats[i, cv2.CC_STAT_WIDTH]), int(stats[i, cv2.CC_STAT_HEIGHT]),
            )
            pad = 4
            x0, y0 = max(0, x - pad), max(0, y - pad)
            x1, y1 = min(image.shape[1], x + w + pad), min(image.shape[0], y + h + pad)
            crop_comp = comp[y0:y1, x0:x1].astype(np.float32)
            feather = cv2.GaussianBlur(crop_comp, (7, 7), 0)
            feather = np.clip(feather, 0.0, 1.0)[..., None]
            crop_fill = np.full((y1 - y0, x1 - x0, 3), bg_color, dtype=np.float32)
            crop_out = filled[y0:y1, x0:x1].astype(np.float32)
            crop_out = crop_out * (1.0 - feather) + crop_fill * feather
            filled[y0:y1, x0:x1] = np.clip(crop_out, 0, 255).astype(np.uint8)
        return filled, remaining

    def _opencv_inpaint_two_pass(self, image: np.ndarray, mask: np.ndarray) -> np.ndarray:
        if mask is None or not np.any(mask):
            return image
        m = (mask > 0).astype(np.uint8) * 255
        dil_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        m_dilated = cv2.dilate(m, dil_kernel, iterations=1)
        r1 = max(5, int(getattr(self, "inpaint_radius", 3) or 3))
        out = cv2.inpaint(image, m_dilated, inpaintRadius=r1, flags=cv2.INPAINT_TELEA)
        gray0 = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        gray1 = cv2.cvtColor(out, cv2.COLOR_BGR2GRAY)
        still = ((cv2.absdiff(gray0, gray1) < 12) & (m_dilated > 0)).astype(np.uint8) * 255
        if np.any(still):
            out = cv2.inpaint(out, still, inpaintRadius=3, flags=cv2.INPAINT_NS)
        return out

    def _bc_regions(self, regions: List) -> List:
        sfx_on = bool(getattr(self, "clean_sfx", False))
        picked = []
        for r in (regions or []):
            if getattr(r, "no_touch", False):
                continue
            kd = str(getattr(r, "kind", "dialogue") or "dialogue")
            if kd == "junk":
                continue
            if kd == "promo" and not self._wm_cleanable_text(
                    str(getattr(r, "source_text", "") or "")):
                continue
            if kd == "sfx" and not sfx_on:
                continue
            picked.append(r)
        return picked

    def _bc_lama(self, crop: np.ndarray, msk: np.ndarray) -> Optional[np.ndarray]:
        try:
            lama = self._get_lama()
            if lama is None:
                return None
            pil = lama(crop, msk)
            arr = np.array(pil.convert("RGB")) if hasattr(pil, "convert") \
                else np.asarray(pil)
            arr = cv2.cvtColor(arr, cv2.COLOR_GRAY2BGR if arr.ndim == 2
                               else cv2.COLOR_RGB2BGR)
            if arr.shape[:2] != crop.shape[:2]:
                arr = cv2.resize(arr, (crop.shape[1], crop.shape[0]),
                                 interpolation=cv2.INTER_LANCZOS4)
            return arr
        except Exception as e:
            print(f"  [!] LaMa خطا ({e}) → OpenCV inpaint.", flush=True)
            return None

    def _bc_inpaint(self, image: np.ndarray, remaining: np.ndarray) -> Tuple[int, int]:
        h, w = remaining.shape[:2]
        use_lama = bool(getattr(self, "use_lama", False)) and \
            str(getattr(self, "clean_method", "") or "").lower() != "opencv"
        grouped = cv2.dilate(remaining, cv2.getStructuringElement(
            cv2.MORPH_ELLIPSE, (31, 31)))
        n, lab, st, _ = cv2.connectedComponentsWithStats(grouped, connectivity=8)
        n_lama = n_cv = 0
        for i in range(1, n):
            _raise_if_stop()
            bx, by, bw, bh = [int(v) for v in st[i, :4]]
            ctx = int(max(32, min(128, max(bw, bh) // 2)))
            x0, y0 = max(0, bx - ctx), max(0, by - ctx)
            x1, y1 = min(w, bx + bw + ctx), min(h, by + bh + ctx)
            msk = remaining[y0:y1, x0:x1].copy()
            sel = (msk > 0) & (lab[y0:y1, x0:x1] == i)
            if not sel.any():
                continue
            crop = image[y0:y1, x0:x1].copy()
            done = self._bc_lama(crop, msk) if use_lama else None
            if done is None:
                done = self._opencv_inpaint_two_pass(crop, msk)
                n_cv += 1
            else:
                n_lama += 1
            image[y0:y1, x0:x1][sel] = done[sel]
        return n_lama, n_cv

    @staticmethod
    def _cc_workers() -> int:
        try:
            _w = int(os.environ.get("MANGA_CLEAN_JOBS", "0") or 0)
            if _w > 0:
                return min(8, _w)
        except Exception:
            pass
        try:
            if _extract_phase_active():
                return 1
            _c = os.cpu_count() or 2
            if _c >= 8:
                return 4
            if _c >= 4:
                return 3
            return 2 if _c >= 2 else 1
        except Exception:
            return 1

    def _cc_job_pad(self, rw: int, rh: int) -> int:
        try:
            _p = int(getattr(self, "mask_padding", 3) or 3)
        except Exception:
            _p = 3
        return int(max(3, min(14, _p + max(rw, rh) // 60)))

    def _cc_build_jobs(self, image: np.ndarray,
                       regions: List) -> List[dict]:
        h, w = image.shape[:2]
        jobs: List[dict] = []
        _sfx_on = bool(getattr(self, "clean_sfx", False))
        for r in (regions or []):
            try:
                if getattr(r, "no_touch", False):
                    continue
                _kd = str(getattr(r, "kind", "dialogue") or "dialogue")
                if _kd in ("promo", "junk"):
                    if _kd == "promo" and self._wm_cleanable_text(
                            str(getattr(r, "source_text", "") or "")):
                        pass
                    else:
                        continue
                if _kd == "sfx" and not _sfx_on:
                    continue
                rx, ry, rw, rh = [int(v) for v in r.rect[:4]]
            except Exception:
                continue
            if rw < 8 or rh < 8:
                continue
            pad = self._cc_job_pad(rw, rh)
            x1 = max(0, rx - pad)
            y1 = max(0, ry - pad)
            x2 = min(w, rx + rw + pad + 1)
            y2 = min(h, ry + rh + pad + 1)
            if x2 - x1 < 12 or y2 - y1 < 12:
                continue
            polys = []
            for p in list(getattr(r, "ocr_polys", None) or []):
                try:
                    pp = np.asarray(p, dtype=np.float32).reshape(-1, 2)
                except Exception:
                    continue
                if pp.shape[0] >= 3:
                    polys.append(pp)
            boxes = []
            for b in list(getattr(r, "boxes", None) or []):
                try:
                    pts = np.asarray(b, dtype=np.float32).reshape(-1, 2)
                except Exception:
                    continue
                if pts.shape[0] >= 3:
                    boxes.append(pts)
            if not polys and boxes:
                _pa = float(np.abs(getattr(r, "angle", 0.0) or 0.0))
                if _pa < 3.0:
                    polys = boxes
            _cut_extra = 0
            if polys:
                try:
                    _pminx = min(float(pp[:, 0].min()) for pp in polys)
                    _pminy = min(float(pp[:, 1].min()) for pp in polys)
                    _pmaxx = max(float(pp[:, 0].max()) for pp in polys)
                    _pmaxy = max(float(pp[:, 1].max()) for pp in polys)
                    _same = (abs(_pminx - rx) < 5 and abs(_pminy - ry) < 5
                             and abs(_pmaxx - (rx + rw)) < 5
                             and abs(_pmaxy - (ry + rh)) < 5)
                    if _same:
                        _cut_extra = 6
                        x1 = min(x1, max(0, rx - _cut_extra))
                        y1 = min(y1, max(0, ry - _cut_extra))
                        x2 = max(x2, min(w, rx + rw + _cut_extra))
                        y2 = max(y2, min(h, ry + rh + _cut_extra))
                except Exception:
                    _cut_extra = 0
            for pp in polys:
                try:
                    _px1 = int(np.floor(pp[:, 0].min())) - 2
                    _py1 = int(np.floor(pp[:, 1].min())) - 2
                    _px2 = int(np.ceil(pp[:, 0].max())) + 3
                    _py2 = int(np.ceil(pp[:, 1].max())) + 3
                    x1 = min(x1, max(0, _px1))
                    y1 = min(y1, max(0, _py1))
                    x2 = max(x2, min(w, _px2))
                    y2 = max(y2, min(h, _py2))
                except Exception:
                    continue
            if x2 - x1 < 12 or y2 - y1 < 12:
                continue
            jobs.append({"x1": int(x1), "y1": int(y1),
                         "x2": int(x2), "y2": int(y2),
                         "rx1": int(rx), "ry1": int(ry),
                         "rx2": int(rx + rw), "ry2": int(ry + rh),
                         "polys": polys, "rid": int(getattr(r, "id", -1)),
                         "kind": _kd, "cut_extra": int(_cut_extra)})
        return jobs

    @staticmethod
    def _cc_merge_jobs(jobs: List[dict], gap: int = 10,
                       max_side: int = 180) -> List[dict]:
        if len(jobs) <= 1:
            return jobs
        jobs = sorted(jobs, key=lambda j: (j["y1"], j["x1"]))
        merged: List[dict] = []
        used = [False] * len(jobs)
        for i, j in enumerate(jobs):
            if used[i]:
                continue
            cur = {"x1": j["x1"], "y1": j["y1"], "x2": j["x2"],
                   "y2": j["y2"], "polys": list(j["polys"]),
                   "rid": j["rid"]}
            used[i] = True
            if (cur["x2"] - cur["x1"] > max_side
                    or cur["y2"] - cur["y1"] > max_side):
                merged.append(cur)
                continue
            again = True
            while again:
                again = False
                for k, j2 in enumerate(jobs):
                    if used[k]:
                        continue
                    if (j2["x2"] - j2["x1"] > max_side
                            or j2["y2"] - j2["y1"] > max_side):
                        continue
                    nx1 = min(cur["x1"], j2["x1"])
                    ny1 = min(cur["y1"], j2["y1"])
                    nx2 = max(cur["x2"], j2["x2"])
                    ny2 = max(cur["y2"], j2["y2"])
                    if (nx2 - nx1 > max_side or ny2 - ny1 > max_side):
                        continue
                    if (j2["x1"] - gap <= cur["x2"]
                            and j2["x2"] + gap >= cur["x1"]
                            and j2["y1"] - gap <= cur["y2"]
                            and j2["y2"] + gap >= cur["y1"]):
                        cur["x1"], cur["y1"] = nx1, ny1
                        cur["x2"], cur["y2"] = nx2, ny2
                        cur["polys"] = cur["polys"] + list(j2["polys"])
                        used[k] = True
                        again = True
                        if (cur["x2"] - cur["x1"] > max_side
                                or cur["y2"] - cur["y1"] > max_side):
                            again = False
            merged.append(cur)
        return merged

    @staticmethod
    def _cc_polys_mask(ch: int, cw: int, polys: List[np.ndarray],
                       ox: int, oy: int, grow: int = 2) -> np.ndarray:
        m = np.zeros((ch, cw), dtype=np.uint8)
        any_px = False
        for pp in polys:
            try:
                pts = np.asarray(pp, dtype=np.float32).reshape(-1, 2).copy()
            except Exception:
                continue
            if pts.shape[0] < 3:
                continue
            pts[:, 0] -= ox
            pts[:, 1] -= oy
            cv2.fillPoly(m, [np.round(pts).astype(np.int32)], 255)
            any_px = True
        if not any_px:
            return m
        if grow > 0:
            k = 2 * int(grow) + 1
            m = cv2.dilate(m, cv2.getStructuringElement(
                cv2.MORPH_ELLIPSE, (k, k)))
        return m

    @staticmethod
    def _cc_barrier(gray: np.ndarray, text_core: np.ndarray,
                    min_area: int = 60, grow: int = 2) -> np.ndarray:
        try:
            ink = (gray < 110).astype(np.uint8)
            n, lab, st, _ = cv2.connectedComponentsWithStats(
                ink, connectivity=8)
            if n <= 1:
                return np.zeros_like(gray, dtype=np.uint8)
            text_px = np.bincount(lab[text_core > 0],
                                  minlength=n).astype(np.float32)
            areas = st[:, cv2.CC_STAT_AREA].astype(np.float32)
            structure = (areas >= min_area) \
                & ((text_px / np.maximum(areas, 1.0)) < 0.5)
            structure[0] = False
            struct_px = structure[lab] & (text_core == 0)
            barrier = struct_px.astype(np.uint8) * 255
            if grow > 0:
                k = 2 * int(grow) + 1
                barrier = cv2.dilate(barrier, cv2.getStructuringElement(
                    cv2.MORPH_ELLIPSE, (k, k)))
            return barrier
        except Exception:
            return np.zeros_like(gray, dtype=np.uint8)

    @staticmethod
    def _cc_flat_fill(crop: np.ndarray, erase: np.ndarray,
                      box: tuple, margin: int = 14,
                      paper_min: int = 200, max_std: float = 6.0) -> \
            Optional[np.ndarray]:
        try:
            h, w = crop.shape[:2]
            gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
            X1, Y1 = max(0, int(box[0]) - margin), max(0, int(box[1]) - margin)
            X2, Y2 = min(w, int(box[2]) + margin + 1), min(h, int(box[3]) + margin + 1)
            m = erase[Y1:Y2, X1:X2]
            if not m.any():
                return None
            ring = cv2.bitwise_and(
                cv2.dilate(m, cv2.getStructuringElement(
                    cv2.MORPH_ELLIPSE, (17, 17))),
                cv2.bitwise_not(cv2.dilate(m, cv2.getStructuringElement(
                    cv2.MORPH_ELLIPSE, (5, 5)))))
            ok = (ring > 0) & (gray[Y1:Y2, X1:X2] >= paper_min)
            if int(ok.sum()) < 60:
                return None
            g = gray[Y1:Y2, X1:X2]
            if float(g[ring > 0].astype(np.float32).std()) > max_std:
                return None
            med = np.median(crop[Y1:Y2, X1:X2][ring > 0].reshape(-1, 3),
                            axis=0)
            out = crop.copy()
            sel = m > 0
            out[Y1:Y2, X1:X2][sel] = np.rint(med).astype(np.uint8)
            return out
        except Exception:
            return None

    def _cc_lama_call(self, crop: np.ndarray, msk: np.ndarray) -> \
            Optional[np.ndarray]:
        _cm = str(getattr(self, "clean_method", "") or "").strip().lower()
        if _cm == "opencv":
            try:
                return cv2.inpaint(crop, msk, 3, cv2.INPAINT_TELEA)
            except Exception:
                return None
        lama = self.__dict__.get("_cc_lama_obj")
        if lama is None:
            try:
                lama = self._get_lama()
            except Exception:
                lama = None
            if lama is None:
                return None
            self._cc_lama_obj = lama
        try:
            pil = lama(crop, msk)
            arr = np.array(pil.convert("RGB")) if hasattr(pil, "convert") \
                else np.asarray(pil)
            if arr.ndim == 2:
                arr = cv2.cvtColor(arr, cv2.COLOR_GRAY2BGR)
            else:
                arr = cv2.cvtColor(arr, cv2.COLOR_RGB2BGR)
            if arr.shape[:2] != crop.shape[:2]:
                arr = cv2.resize(arr, (crop.shape[1], crop.shape[0]),
                                 interpolation=cv2.INTER_LANCZOS4)
            return arr
        except Exception:
            return None

    def _cc_clean_job(self, out: np.ndarray, job: dict) -> str:
        try:
            H, W = out.shape[:2]
            rx1, ry1, rx2, ry2 = job["x1"], job["y1"], job["x2"], job["y2"]
            x1, y1, x2, y2 = rx1, ry1, rx2, ry2
            try:
                _side = min(x2 - x1, y2 - y1)
                _ctx = int(max(16, min(32, _side // 2)))
                x1 = max(0, x1 - _ctx); y1 = max(0, y1 - _ctx)
                x2 = min(W, x2 + _ctx); y2 = min(H, y2 + _ctx)
            except Exception:
                pass
            crop = self._cc_page_image[y1:y2, x1:x2] \
                if self.__dict__.get("_cc_page_image") is not None \
                else out[y1:y2, x1:x2]
            if crop is None or crop.size == 0:
                return "skip"
            ch, cw = crop.shape[:2]
            polys = list(job.get("polys") or [])
            if not polys:
                return "skip"
            m = self._cc_polys_mask(ch, cw, polys, x1, y1, grow=4)
            if int(cv2.countNonZero(m)) < 12:
                return "skip"
            gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
            if float(np.median(gray)) < 80.0:
                barrier = np.zeros_like(gray, dtype=np.uint8)
            else:
                barrier = self._cc_barrier(
                    gray, cv2.dilate(m, cv2.getStructuringElement(
                        cv2.MORPH_ELLIPSE, (5, 5))))
            erase = cv2.bitwise_and(m, cv2.bitwise_not(barrier))
            bx = (max(0, rx1 - x1 + 4), max(0, ry1 - y1 + 4),
                  min(cw, rx2 - x1 + 5), min(ch, ry2 - y1 + 5))
            _limit = np.zeros((ch, cw), np.uint8)
            _limit[bx[1]:bx[3], bx[0]:bx[2]] = 255
            erase = cv2.bitwise_and(erase, _limit)
            if int(cv2.countNonZero(erase)) < 12:
                return "skip"
            flat = self._cc_flat_fill(crop, erase, bx)
            if flat is not None:
                sel = erase > 0
                out[y1:y2, x1:x2][sel] = flat[sel]
                return "bgfill"
            cleaned = self._cc_lama_call(crop, erase)
            if cleaned is None:
                return "skip"
            sel = erase > 0
            out[y1:y2, x1:x2][sel] = cleaned[sel]
            return "lama"
        except Exception:
            return "skip"

    @staticmethod
    def _bc_is_free_text(r) -> bool:
        return "text_free" in (str(getattr(r, "det_class", "") or ""),
                               str(getattr(r, "kind", "") or ""))

    def _cc_clean_free(self, image: np.ndarray, out: np.ndarray,
                       regions: List) -> dict:
        counters = {"bgfill": 0, "lama": 0, "skip": 0}
        jobs = self._cc_merge_jobs(self._cc_build_jobs(image, regions), gap=8)
        if not jobs:
            return counters
        self._cc_page_image = image
        self._cc_lama_obj = None
        _cm = str(getattr(self, "clean_method", "") or "").strip().lower()
        if _cm != "opencv" and getattr(self, "use_lama", False):
            try:
                self._cc_lama_obj = self._get_lama()
            except Exception:
                self._cc_lama_obj = None
        _nw = max(1, min(self._cc_workers(), len(jobs)))
        if _nw > 1:
            with ThreadPoolExecutor(max_workers=_nw) as _ex:
                _futs = [_ex.submit(self._cc_clean_job, out, j) for j in jobs]
                for _f in _futs:
                    try:
                        tag = _f.result(timeout=900)
                    except Exception:
                        tag = "skip"
                    counters[tag if tag in counters else "skip"] += 1
        else:
            for j in jobs:
                _raise_if_stop()
                tag = self._cc_clean_job(out, j)
                counters[tag if tag in counters else "skip"] += 1
        self._cc_page_image = None
        return counters

    def _clean_image_page(self, image: np.ndarray,
                          regions: List, page_boxes: Optional[List] = None
                          ) -> np.ndarray:
        if image is None or image.size == 0 or not regions:
            return image.copy() if image is not None else image
        regions = self._bc_regions(regions)
        if not regions:
            return image.copy()
        _raise_if_stop()
        tc = time.time()
        free = [r for r in regions if self._bc_is_free_text(r)]
        bubbles = [r for r in regions if not self._bc_is_free_text(r)]
        out = image.copy()
        n_lama = n_cv = 0
        if bubbles:
            mask = self._build_text_mask(image, bubbles)
            dump = os.environ.get("MANGA_DUMP_MASK")
            if dump:
                cv2.imwrite(dump, mask)
            if np.any(mask):
                out, remaining = self._flat_fill_uniform_components(image, mask)
                if np.any(remaining):
                    n_lama, n_cv = self._bc_inpaint(out, remaining)
        if bubbles:
            print(f"[+] پاکسازی حباب (بر اساس شکل): {len(bubbles)} ناحیه | "
                  f"lama={n_lama} opencv={n_cv}", flush=True)
        if free:
            c = self._cc_clean_free(image, out, free)
            print(f"[+] پاکسازی متنِ بدون حباب (روشِ قبلی): {len(free)} ناحیه | "
                  f"bgfill={c['bgfill']} lama={c['lama']} skip={c['skip']}",
                  flush=True)
        print(f"[+] زمانِ پاکسازی: {time.time() - tc:.1f}s", flush=True)
        return out

    def clean_image(self, image: np.ndarray, regions: List[TextRegion],
                    page_boxes: Optional[List] = None) -> np.ndarray:
        _lk = getattr(MangaTranslator, "_page_clean_lock", None)
        if _lk is None:
            return self._clean_image_page(image, regions, page_boxes)
        with _lk:
            return self._clean_image_page(image, regions, page_boxes)
