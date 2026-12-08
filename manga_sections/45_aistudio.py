import base64
import hashlib
import json
import os
import platform
import socket
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
import uuid

_AIS_ORIGIN = "https://aistudio.google.com"
_AIS_RPC_BASE = ("https://alkalimakersuite-pa.clients6.google.com/$rpc/"
                 "google.internal.alkali.applications.makersuite.v1."
                 "MakerSuiteService/")
_AIS_GENERATE_URL = _AIS_RPC_BASE + "GenerateContent"
_AIS_LOGGING_URL = _AIS_RPC_BASE + "GetLoggingContext"
_AIS_MODELS_URL = _AIS_RPC_BASE + "ListModels"
_AIS_PUBLIC_KEY = "AIzaSyDdP816MREB3SkjZO04QXbjsigfcI0GWOs"
_AIS_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:158.0) "
            "Gecko/20100101 Firefox/158.0")
_AIS_SAFETY = [[None, None, 7, 5], [None, None, 8, 5],
               [None, None, 9, 5], [None, None, 10, 5]]
_AIS_COOKIE_REQUIRED = ("SAPISID", "__Secure-1PSID", "__Secure-3PSID")

_WAA_ASSET_MIRRORS = (
    "https://github.com/mohamd1382t-debug/mm/releases/download/models/",
    "https://github.com/mohamd1382t-debug/mm/releases/download/models/",
    "https://gh-proxy.com/https://github.com/mohamd1382t-debug/mm/releases/download/models/",
    "https://gh-proxy.com/https://github.com/mohamd1382t-debug/mm/releases/download/models/",
)
_WAA_MIN_BYTES = 2_000_000
_WAA_READY_TIMEOUT = 420.0

_AIS_DAEMONS = {}
_AIS_DAEMON_LOCK = threading.Lock()
_AIS_CLIENTS = {}
_AIS_CLIENT_LOCK = threading.Lock()


def _ais_is_android() -> bool:
    try:
        import java
        return True
    except Exception:
        return False


def aistudio_supported() -> bool:
    v = str(os.environ.get("MANGA_AISTUDIO", "") or "").strip().lower()
    if v in ("0", "off", "no", "false", "disabled"):
        return False
    if v in ("1", "on", "yes", "true", "force"):
        pass
    if _ais_is_android():
        return False
    try:
        if sys.maxsize <= 2 ** 32:
            return False
        system = (platform.system() or "").lower()
        machine = (platform.machine() or "").lower()
        if system == "windows":
            return machine in ("amd64", "x86_64", "x64")
        if system == "linux" or not system:
            return machine in ("x86_64", "amd64", "aarch64", "arm64")
        return False
    except Exception:
        return False


def _ais_parse_cookie_text(text: str) -> dict:
    s = str(text or "").strip()
    if not s:
        return {}
    if s.startswith("[") or s.startswith("{"):
        try:
            data = json.loads(s)
        except Exception:
            return {}
        if isinstance(data, dict):
            data = data.get("cookies") or []
        out = {}
        if isinstance(data, list):
            for item in data:
                if (isinstance(item, dict) and item.get("name")
                        and item.get("value") is not None):
                    out[str(item["name"])] = str(item["value"])
        return out
    rows = []
    for line in s.splitlines():
        t = line.strip()
        if not t or (t.startswith("#") and not t.startswith("#HttpOnly_")):
            continue
        if t.startswith("#HttpOnly_"):
            t = t[len("#HttpOnly_"):]
        fields = t.split("\t")
        if len(fields) >= 7:
            rows.append(fields)
    if rows:
        google = [f for f in rows if "google" in str(f[0]).lower()]
        out = {}
        for f in (google or rows):
            name, value = f[5].strip(), f[6].strip()
            if name:
                out[name] = value
        return out
    out = {}
    for part in s.replace("\n", ";").split(";"):
        part = part.strip()
        if not part or "=" not in part:
            continue
        name, _, value = part.partition("=")
        out[name.strip()] = value.strip()
    return out


def _ais_int(value, default=0) -> int:
    try:
        return int(value)
    except Exception:
        return default


def _ais_accounts_from_payload(value: str) -> list:
    s = str(value or "").strip()
    if not s:
        return []
    if s.startswith("base64:"):
        s = s[len("base64:"):].strip()
    texts = [s]
    if s[:1] not in ("{", "["):
        try:
            dec = base64.b64decode(s + "=" * (-len(s) % 4)).decode("utf-8", "replace")
            if dec and dec.lstrip()[:1] in ("{", "["):
                texts.append(dec)
        except Exception:
            pass
    for text in texts:
        try:
            obj = json.loads(text)
        except Exception:
            continue
        if isinstance(obj, dict) and "cookie" in obj:
            inner = str(obj.get("cookie") or "").strip()
            if inner:
                label = str(obj.get("label") or "").strip()
                return [{"label": label, "authuser": _ais_int(obj.get("authuser")),
                         "cookie": inner}]
            continue
        if not isinstance(obj, dict):
            continue
        rows = obj.get("accounts")
        if isinstance(rows, dict):
            rows = rows.get("accounts") or []
        if not isinstance(rows, list) or not rows:
            continue
        out = []
        for item in rows:
            if not isinstance(item, dict):
                continue
            cookie_text = ""
            cookies = item.get("cookies")
            if isinstance(cookies, list) and cookies:
                parts = []
                for c in cookies:
                    if (isinstance(c, dict) and c.get("name")
                            and c.get("value") is not None):
                        parts.append(f"{c['name']}={c['value']}")
                if parts:
                    cookie_text = "; ".join(parts)
            elif isinstance(cookies, str) and "=" in cookies:
                cookie_text = cookies.strip()
            if not cookie_text:
                continue
            label = str(item.get("email") or item.get("label") or "").strip()
            out.append({"label": label,
                        "authuser": _ais_int(item.get("authuser")),
                        "cookie": cookie_text})
        if out:
            return out
    return []


def aistudio_normalize_cookie(value: str) -> str:
    s = str(value or "").strip()
    if not s:
        return ""
    if s.startswith("base64:"):
        s = s[len("base64:"):].strip()
    accs = _ais_accounts_from_payload(s)
    if accs:
        a = accs[0]
        obj = {"authuser": a["authuser"], "cookie": a["cookie"]}
        if a.get("label"):
            obj["label"] = a["label"]
        return json.dumps(obj, ensure_ascii=False)
    direct = ("=" in s and (";" in s or s.startswith("{") or s.startswith("[")
                            or "\t" in s or "\n" in s))
    if direct:
        return s
    try:
        raw = base64.b64decode(s + "=" * (-len(s) % 4)).decode("utf-8", "replace")
    except Exception:
        raw = ""
    if raw and "=" in raw:
        return raw
    return s


def aistudio_cookie_status(value: str):
    accs = _ais_accounts_from_payload(str(value or ""))
    if accs:
        names = []
        for a in accs:
            names.append(a["label"] or ("حساب " + str(a["authuser"] + 1)))
        cookies = _ais_parse_cookie_text(accs[0]["cookie"])
        missing = [n for n in _AIS_COOKIE_REQUIRED if not cookies.get(n)]
        if missing:
            return False, ("کوکی حساب «%s» ناقص است — این موارد پیدا نشد: " % names[0]
                           + ", ".join(missing))
        if not aistudio_supported():
            return False, ("این سیستم waasolver را پشتیبانی نمی‌کند "
                           "(arm ۳۲بیتی / ۳۲بیتی / مک) — از گزینهٔ Gemini یا custom استفاده کنید.")
        return True, ("کوکی معتبر است — %d حساب: %s — waasolver هنگام شروعِ ترجمه "
                      "خودکار دانلود و اجرا می‌شود."
                      % (len(accs), "، ".join(names[:6])))
    raw = aistudio_normalize_cookie(value)
    if not raw:
        return False, "کوکی AI Studio خالی است."
    cookies = _ais_parse_cookie_text(raw)
    missing = [n for n in _AIS_COOKIE_REQUIRED if not cookies.get(n)]
    if missing:
        return False, ("کوکی ناقص است — این موارد پیدا نشد: "
                       + ", ".join(missing))
    if not aistudio_supported():
        return False, ("این سیستم waasolver را پشتیبانی نمی‌کند "
                       "(arm ۳۲بیتی / ۳۲بیتی / مک) — از گزینهٔ Gemini یا custom استفاده کنید.")
    return True, ("کوکی معتبر است (%d مورد) — waasolver هنگام شروعِ ترجمه خودکار "
                  "دانلود و اجرا می‌شود." % len(cookies))


def _ais_cache_dir() -> str:
    base = (os.environ.get("MANGA_AISTUDIO_HOME")
            or os.path.join(os.path.expanduser("~"), ".cache", "manga_waasolver"))
    try:
        os.makedirs(base, exist_ok=True)
    except Exception:
        pass
    return base


def _ais_free_port() -> int:
    s = socket.socket()
    try:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])
    finally:
        s.close()


def _ais_binary_name() -> str:
    system = (platform.system() or "").lower()
    machine = (platform.machine() or "").lower()
    if system == "windows":
        return "waasolver-windows-amd64.exe"
    if machine in ("aarch64", "arm64"):
        return "waasolver-linux-arm64"
    return "waasolver-linux-amd64"


def _ais_download_binary(log=print) -> str:
    name = _ais_binary_name()
    path = os.path.join(_ais_cache_dir(), name)
    if os.path.isfile(path) and os.path.getsize(path) >= _WAA_MIN_BYTES:
        return path
    last = None
    for base in _WAA_ASSET_MIRRORS:
        url = base + name
        try:
            log(f"[aistudio] دانلودِ waasolver ({name}) …")
            req = urllib.request.Request(
                url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=300) as r:
                blob = r.read()
            if len(blob) < _WAA_MIN_BYTES:
                raise RuntimeError("فایل ناقص (%d بایت)" % len(blob))
            tmp = path + ".part"
            with open(tmp, "wb") as f:
                f.write(blob)
            os.replace(tmp, path)
            if os.name != "nt":
                os.chmod(path, 0o755)
            log(f"[aistudio] waasolver آماده شد "
                f"({len(blob) // 1024 // 1024} MB).")
            return path
        except Exception as e:
            last = e
    raise RuntimeError(
        f"دانلودِ waasolver ناموفق بود: {last}. "
        f"آدرس دستی: {_WAA_ASSET_MIRRORS[0] + name}")


class _AisHttpError(RuntimeError):
    def __init__(self, code: int, body: str):
        self.status = int(code)
        self.body = str(body or "")
        super().__init__(f"HTTP {self.status}: {self.body[:300]}")


class _AisDaemon:
    def __init__(self):
        self.proc = None
        self.port = 0
        self.cookie = ""
        self.log_path = os.path.join(_ais_cache_dir(), "waasolver.log")

    def _http(self, method, path, payload=None, timeout=60.0):
        url = f"http://127.0.0.1:{self.port}{path}"
        data = None
        headers = {}
        if payload is not None:
            data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            headers["Content-Type"] = "application/json"
        req = urllib.request.Request(url, data=data, headers=headers,
                                     method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                raw = r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            body = ""
            try:
                body = e.read().decode("utf-8", "replace")
            except Exception:
                pass
            raise _AisHttpError(e.code, body)
        try:
            return json.loads(raw or "{}")
        except Exception:
            return {}

    def health(self):
        try:
            return self._http("GET", "/health", timeout=5.0)
        except Exception:
            return {}

    def _log_tail(self) -> str:
        try:
            with open(self.log_path, "rb") as f:
                return f.read()[-1500:].decode("utf-8", "replace")
        except Exception:
            return ""

    def alive(self) -> bool:
        return self.proc is not None and self.proc.poll() is None

    def start(self, cookie: str, authuser: int = 0, log=print):
        binary = _ais_download_binary(log=log)
        self.port = _ais_free_port()
        self.authuser = _ais_int(authuser)
        suffix = "" if self.authuser == 0 else str(self.authuser)
        cookie_path = os.path.join(_ais_cache_dir(), "cookies%s.txt" % suffix)
        with open(cookie_path, "w", encoding="utf-8") as f:
            f.write(cookie)
        data_dir = os.path.join(_ais_cache_dir(), "data%s" % suffix)
        try:
            os.makedirs(data_dir, exist_ok=True)
        except Exception:
            pass
        cmd = [binary, "-cookie-file", cookie_path,
               "-listen", f"127.0.0.1:{self.port}",
               "-data", data_dir, "-authuser", str(self.authuser), "-lang", "en"]
        popen_kw = {}
        if os.name == "nt":
            try:
                popen_kw["creationflags"] = subprocess.CREATE_NO_WINDOW
            except Exception:
                popen_kw = {}
        log("[aistudio] راه‌اندازیِ waasolver — ساختِ VM (تا ~۱ دقیقه) …")
        with open(self.log_path, "ab") as lf:
            self.proc = subprocess.Popen(
                cmd, stdout=lf, stderr=lf, **popen_kw)
        self.cookie = cookie
        deadline = time.time() + _WAA_READY_TIMEOUT
        while time.time() < deadline:
            if self.proc.poll() is not None:
                raise RuntimeError(
                    "waasolver بسته شد: " + self._log_tail())
            h = self.health()
            if h.get("ok") and h.get("ready"):
                log("[aistudio] VM آماده است — ترجمه شروع می‌شود.")
                return
            time.sleep(0.5)
        raise RuntimeError(
            "waasolver در زمانِ معقول آماده نشد: " + self._log_tail())

    def swap_cookie(self, cookie: str, log=print):
        if cookie == self.cookie:
            return
        log("[aistudio] کوکی جدید → تعویضِ زندهٔ VM (تا ~۱ دقیقه) …")
        self._http("POST", "/cookie", {"cookie": cookie}, timeout=420.0)
        self.cookie = cookie

    def proof(self, body, timeout=300.0):
        r = self._http("POST", "/proof", {"body": body}, timeout=timeout)
        if isinstance(r, dict) and r.get("error"):
            raise RuntimeError(f"خطای waasolver: {str(r['error'])[:300]}")
        proof = str((r or {}).get("proof") or "")
        if not proof.startswith("!"):
            raise RuntimeError("waasolver پاسخِ proof معتبر نداد.")
        return proof


def _ais_ensure_daemon(cookie: str, authuser: int = 0, log=print) -> _AisDaemon:
    authuser = _ais_int(authuser)
    with _AIS_DAEMON_LOCK:
        d = _AIS_DAEMONS.get(authuser)
        if d is None or not d.alive():
            d = _AisDaemon()
            d.start(cookie, authuser=authuser, log=log)
            _AIS_DAEMONS[authuser] = d
        else:
            d.swap_cookie(cookie, log=log)
        return d


def _ais_varint(value: int) -> bytes:
    out = b""
    while True:
        bits = value & 0x7F
        value >>= 7
        out += bytes([bits | (0x80 if value else 0)])
        if not value:
            return out


def _ais_encode_fields(fields) -> bytes:
    out = b""
    for index, field in enumerate(fields or []):
        number = index + 1
        if field is None:
            continue
        if isinstance(field, str):
            payload = field.encode("utf-8")
            out += _ais_varint(number << 3 | 2) + _ais_varint(len(payload)) + payload
        elif isinstance(field, bool):
            out += _ais_varint(number << 3) + _ais_varint(1 if field else 0)
        elif isinstance(field, int):
            out += _ais_varint(number << 3) + _ais_varint(field)
    return out


class AIStudioClient:
    def __init__(self, cookie_text: str, log=print):
        authuser = 0
        raw = aistudio_normalize_cookie(cookie_text)
        try:
            obj = json.loads(raw)
        except Exception:
            obj = None
        if isinstance(obj, dict) and "cookie" in obj:
            authuser = _ais_int(obj.get("authuser"))
            raw = str(obj.get("cookie") or "").strip()
        cookies = _ais_parse_cookie_text(raw)
        missing = [n for n in _AIS_COOKIE_REQUIRED if not cookies.get(n)]
        if missing:
            raise RuntimeError(
                "کوکی AI Studio ناقص است — این موارد پیدا نشد: "
                + ", ".join(missing))
        self._lock = threading.Lock()
        self._authuser = authuser
        self._cookies = dict(cookies)
        self._session_file = os.path.join(
            _ais_cache_dir(),
            "session%s.json" % ("" if authuser == 0 else str(authuser)))
        self._load_session()
        self._daemon = _ais_ensure_daemon(raw, authuser, log=log)
        self._ext = None

    def _load_session(self):
        try:
            if os.path.isfile(self._session_file):
                with open(self._session_file, encoding="utf-8") as f:
                    saved = json.load(f)
                if isinstance(saved, dict):
                    self._cookies.update(saved)
        except Exception:
            pass

    def _save_session(self):
        try:
            with open(self._session_file, "w", encoding="utf-8") as f:
                json.dump(self._cookies, f, ensure_ascii=False)
        except Exception:
            pass

    def cookie_header(self) -> str:
        with self._lock:
            return "; ".join(f"{k}={v}" for k, v in self._cookies.items())

    def _merge_set_cookies(self, headers):
        try:
            items = headers.get_all("Set-Cookie") or []
        except Exception:
            items = []
        if not items:
            return
        with self._lock:
            for header in items:
                first = header.split(";", 1)[0]
                name, sep, value = first.partition("=")
                if sep and name.strip():
                    self._cookies[name.strip()] = value.strip()
            self._save_session()

    def auth_header(self) -> str:
        ts = int(time.time())
        with self._lock:
            parts = []
            for label, name in (("SAPISIDHASH", "SAPISID"),
                                ("SAPISID1PHASH", "__Secure-1PAPISID"),
                                ("SAPISID3PHASH", "__Secure-3PAPISID")):
                value = (self._cookies.get(name)
                         or self._cookies.get("SAPISID") or "")
                digest = hashlib.sha1(
                    f"{ts} {value} {_AIS_ORIGIN}".encode()).hexdigest()
                parts.append(f"{label} {ts}_{digest}")
        return " ".join(parts)

    @staticmethod
    def visit_id() -> str:
        return "v1_" + base64.b64encode(str(uuid.uuid4()).encode()).decode()

    def _base_headers(self) -> dict:
        return {
            "accept": "*/*",
            "accept-language": "en-US,en;q=0.5",
            "authorization": self.auth_header(),
            "content-type": "application/json+protobuf",
            "cookie": self.cookie_header(),
            "origin": _AIS_ORIGIN,
            "referer": _AIS_ORIGIN + "/",
            "user-agent": _AIS_UA,
            "x-goog-api-key": _AIS_PUBLIC_KEY,
            "x-goog-authuser": str(self._authuser),
            "x-user-agent": "grpc-web-javascript/0.1",
            "x-aistudio-visit-id": self.visit_id(),
        }

    def _post(self, url, body_text, headers, timeout):
        req = urllib.request.Request(
            url, data=body_text.encode("utf-8"), headers=headers,
            method="POST")
        try:
            return urllib.request.urlopen(req, timeout=timeout)
        except urllib.error.HTTPError as e:
            body = ""
            try:
                body = e.read().decode("utf-8", "replace")[:600]
            except Exception:
                pass
            raise _AisHttpError(e.code, body)

    def ext_header(self, force=False) -> str:
        if self._ext is not None and not force:
            return self._ext
        try:
            resp = self._post(_AIS_LOGGING_URL, "[]",
                              self._base_headers(), 30.0)
            raw = resp.read()
            resp.close()
            self._merge_set_cookies(resp.headers)
            data = json.loads(raw.decode("utf-8", "replace"))
            encoded = _ais_encode_fields(
                data if isinstance(data, list) else [])
            self._ext = base64.b64encode(encoded).decode()
        except Exception:
            self._ext = ""
        return self._ext

    def build_body(self, messages, model, system=None, temperature=1.0,
                   max_output_tokens=32768, top_p=0.95, top_k=64):
        contents = []
        for message in messages:
            role = ("model" if message.get("role") in ("model", "assistant")
                    else "user")
            contents.append([[[None, str(message.get("content", ""))]], role])
        config = [None, None, None, max_output_tokens, temperature,
                  top_p, top_k, None, None, None, None, None, None, 1]
        body = [f"models/{model}", contents, _AIS_SAFETY, config, None]
        if system and str(system).strip():
            body.append([[[None, str(system)]], "user"])
        else:
            body.append(None)
        while len(body) < 11:
            body.append(None)
        body[10] = 1
        return body

    @staticmethod
    def _explain_http(err: _AisHttpError) -> str:
        s = str(err.body or "")
        low = s.lower()
        if (err.status == 401 or "CREDENTIALS_MISSING" in s
                or "accounts.google.com" in s
                or "Isolated sign-in" in s
                or "unauthenticated" in low):
            return ("کوکی AI Studio باطل شده — با افزونهٔ مرورگر کوکی تازه "
                    "بگیر و در اپ جایگزین کن.")
        if "Region not supported" in s or "region not supported" in low:
            return ("IP شما در منطقهٔ پشتیبانی‌نشدهٔ AI Studio است — "
                    "با VPN/پروکسیِ منطقهٔ مجاز اجرا کن.")
        if err.status == 403 and ('"code":7' in s or "code 7" in low):
            return ("proof از سمت گوگل رد شد — دوباره تلاش می‌کنم؛ اگر تکرار شد "
                    "کوکی تازه بده.")
        return f"خطای HTTP {err.status} از AI Studio: {s[:220]}"

    def chat_stream(self, messages, model="gemini-2.5-flash", system=None,
                    temperature=1.0, max_output_tokens=32768,
                    top_p=0.95, top_k=64, timeout=420.0):
        headers = self._base_headers()
        ext = self.ext_header()
        if ext:
            headers["x-goog-ext-519733851-bin"] = ext
        body = self.build_body(
            messages, model, system=system, temperature=temperature,
            max_output_tokens=max_output_tokens, top_p=top_p, top_k=top_k)
        proof_err = None
        for _try in range(2):
            try:
                body[4] = self._daemon.proof(body)
                proof_err = None
                break
            except Exception as e:
                proof_err = e
                time.sleep(1.0)
        if proof_err is not None:
            raise RuntimeError(f"waasolver: {proof_err}")
        last_err = None
        for _try in range(2):
            try:
                yield from self._stream_generate(body, headers, timeout)
                return
            except _AisHttpError as e:
                last_err = e
                body[4] = self._daemon.proof(body)
        raise RuntimeError(self._explain_http(last_err))

    def _stream_generate(self, body, headers, timeout):
        payload = json.dumps(body, ensure_ascii=False)
        resp = self._post(_AIS_GENERATE_URL, payload, headers, timeout)
        texts = ""
        thoughts = ""
        seen = 0
        buffer = b""
        try:
            while True:
                chunk = resp.read(8192)
                if not chunk:
                    break
                buffer += chunk
                try:
                    root = json.loads(buffer.decode("utf-8", "replace"))
                except ValueError:
                    continue
                frames = root[0] if root and isinstance(root[0], list) else []
                while seen < len(frames):
                    frame = frames[seen]
                    seen += 1
                    text, thought = _ais_frame_text(frame)
                    texts += text
                    thoughts += thought
                    yield {"text": texts, "thoughts": thoughts}
        finally:
            try:
                resp.close()
            except Exception:
                pass

    def chat_text(self, messages, model="gemini-2.5-flash", system=None,
                  temperature=1.0, max_output_tokens=32768,
                  top_p=0.95, top_k=64, timeout=420.0):
        last = {}
        for last in self.chat_stream(
                messages, model=model, system=system,
                temperature=temperature,
                max_output_tokens=max_output_tokens, top_p=top_p,
                top_k=top_k, timeout=timeout):
            pass
        if not (last or {}).get("text", "").strip():
            raise RuntimeError("پاسخ خالی از AI Studio دریافت شد.")
        return last["text"]

    def models(self, timeout=60.0):
        headers = self._base_headers()
        resp = self._post(_AIS_MODELS_URL, "[]", headers, timeout)
        raw = resp.read()
        resp.close()
        self._merge_set_cookies(resp.headers)
        root = json.loads(raw.decode("utf-8", "replace"))
        rows = root[0] if root and isinstance(root[0], list) else []
        out = []
        for row in rows:
            if isinstance(row, list) and row and isinstance(row[0], str):
                out.append(row[0])
        return out


def _ais_frame_text(frame):
    text = ""
    thought = ""
    if isinstance(frame, list) and frame and isinstance(frame[0], list):
        for candidate in frame[0]:
            if not isinstance(candidate, list) or not candidate:
                continue
            content = candidate[0]
            if isinstance(content, list) and content and isinstance(content[0], list):
                for part in content[0]:
                    if (isinstance(part, list) and len(part) > 1
                            and isinstance(part[1], str)):
                        is_thought = len(part) > 11 and part[11] == 1
                        if is_thought:
                            thought += part[1]
                        else:
                            text += part[1]
    return text, thought


def aistudio_client_for(cookie_value: str, log=print):
    raw = aistudio_normalize_cookie(cookie_value)
    if not raw:
        raise RuntimeError("کوکی AI Studio خالی است.")
    if not aistudio_supported():
        raise RuntimeError(
            "این سیستم waasolver/AI Studio را پشتیبانی نمی‌کند "
            "(فقط ۶۴بیتیِ ویندوز/لینوکس).")
    authuser = 0
    try:
        obj = json.loads(raw)
        if isinstance(obj, dict) and "cookie" in obj:
            authuser = _ais_int(obj.get("authuser"))
    except Exception:
        pass
    key = hashlib.sha256(
        (str(authuser) + "|" + raw).encode("utf-8", "ignore")).hexdigest()[:16]
    with _AIS_CLIENT_LOCK:
        c = _AIS_CLIENTS.get(key)
        if c is None:
            c = AIStudioClient(raw, log=log)
            _AIS_CLIENTS[key] = c
        return c


def aistudio_list_models(cookie_value: str, log=print):
    client = aistudio_client_for(cookie_value, log=log)
    return client.models()
