const AI_URL = "https://aistudio.google.com/";
const NOISE_DOMAINS = [
  "google.com", "gstatic.com", "googleapis.com", "googleusercontent.com",
  "google.org", "example.com", "example.org", "example.net",
  "w3.org", "schema.org", "gmail.google.com"
];

function pickGoogleCookies(all) {
  return (all || [])
    .filter((c) => /(^|\.)google\.com$/.test(String(c.domain || "").replace(/^\./, ""))
             || String(c.domain || "").indexOf("googleusercontent") >= 0)
    .map((c) => ({
      name: c.name,
      value: c.value,
      domain: c.domain,
      path: c.path || "/",
      secure: !!c.secure,
      httpOnly: !!c.httpOnly,
      expires: Math.floor(c.expirationDate || 0)
    }));
}

function jarSignature(cookies) {
  const get = (n) => (cookies.find((c) => c.name === n) || {}).value || "";
  return get("SID") + "|" + get("SAPISID") + "|" + get("__Secure-1PSID");
}

function hasLogin(cookies) {
  const names = cookies.map((c) => c.name);
  return names.includes("SID") && names.includes("SAPISID");
}

function extractEmails(text) {
  const found = String(text || "").match(/[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}/g) || [];
  const seen = {};
  const out = [];
  for (const e of found) {
    const low = e.toLowerCase();
    const domain = low.split("@")[1];
    if (NOISE_DOMAINS.includes(domain)) continue;
    if (seen[low]) continue;
    seen[low] = 1;
    out.push(low);
  }
  return out;
}

function fetchWithTimeout(url, ms) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), ms);
  return fetch(url, { credentials: "include", redirect: "follow", signal: controller.signal })
    .finally(() => clearTimeout(timer));
}

async function listAccountsEmails() {
  const url = "https://accounts.google.com/ListAccounts?continue="
    + encodeURIComponent(AI_URL) + "&rtn=" + encodeURIComponent(AI_URL);
  try {
    const resp = await fetchWithTimeout(url, 30000);
    if (!resp.ok) return [];
    const text = await resp.text();
    return extractEmails(text).slice(0, 10);
  } catch (e) {
    return [];
  }
}

async function probeAistudioAccount(n) {
  try {
    const resp = await fetchWithTimeout(AI_URL + "?authuser=" + n, 30000);
    if (String(resp.url || "").indexOf("accounts.google.com") >= 0) return null;
    const html = await resp.text();
    const emails = extractEmails(html);
    return { authuser: n, email: emails[0] || null };
  } catch (e) {
    return null;
  }
}

async function discoverAccounts() {
  const emails = await listAccountsEmails();
  if (emails.length) {
    return emails.map((e, i) => ({ authuser: i, email: e }));
  }
  const out = [];
  for (let n = 0; n < 10; n++) {
    const r = await probeAistudioAccount(n);
    if (!r) break;
    out.push(r);
  }
  return out;
}

async function getJar(storeId) {
  const query = storeId ? { url: AI_URL, storeId: storeId } : { url: AI_URL };
  try {
    return pickGoogleCookies(await chrome.cookies.getAll(query));
  } catch (e) {
    return [];
  }
}

async function getStores() {
  try {
    if (chrome.cookies && chrome.cookies.getAllCookieStores) {
      return (await chrome.cookies.getAllCookieStores()) || [];
    }
  } catch (e) {}
  return [];
}

function setStatus(kind, title, detail) {
  document.getElementById("statusDot").className = "dot " + kind;
  document.getElementById("statusTitle").textContent = title;
  document.getElementById("statusDetail").textContent = detail || "";
}

function toast(message, isError) {
  const el = document.getElementById("toast");
  el.textContent = message;
  el.className = isError ? "err" : "";
  setTimeout(() => el.classList.add("hidden"), 4000);
}

function renderAccounts(accounts) {
  const box = document.getElementById("accountList");
  if (!accounts.length) {
    box.classList.add("hidden");
    return;
  }
  box.classList.remove("hidden");
  box.innerHTML = accounts.map((a) => {
    const name = a.email || "بدون نام";
    const au = (typeof a.authuser === "number") ? a.authuser : 0;
    return '<div class="acc"><span>' + name.replace(/[<>&]/g, "") + "</span>"
      + '<span class="meta">authuser ' + au + " · " + (a.cookies || []).length + " کوکی</span></div>";
  }).join("");
}

function toBase64(text) {
  const bytes = new TextEncoder().encode(text);
  let bin = "";
  for (const b of bytes) bin += String.fromCharCode(b);
  return btoa(bin);
}

async function grabAll() {
  const currentJar = await getJar();
  const accounts = [];

  if (currentJar.length && hasLogin(currentJar)) {
    const found = await discoverAccounts();
    if (found.length) {
      for (const a of found) {
        accounts.push({
          email: a.email || ("حساب " + (a.authuser + 1)),
          authuser: a.authuser,
          cookies: currentJar
        });
      }
    } else {
      accounts.push({ email: "حساب 1", authuser: 0, cookies: currentJar });
    }
  }

  const currentSig = jarSignature(currentJar);
  const stores = await getStores();
  let profileNo = 0;
  for (const s of stores) {
    const jar = await getJar(s.id);
    if (!jar.length || !hasLogin(jar)) continue;
    if (currentSig && jarSignature(jar) === currentSig) continue;
    profileNo++;
    accounts.push({ email: "پروفایل " + profileNo, authuser: 0, cookies: jar });
  }

  return { accounts: accounts, currentJar: currentJar };
}

async function runCapture() {
  const button = document.getElementById("btnGrab");
  const out = document.getElementById("out");
  button.disabled = true;
  setStatus("busy", "در حال دریافت همهٔ جیمیل‌ها…",
           "سایت باز می‌شود، حساب‌ها تک‌تکِ تک چک می‌شوند — چند لحظه صبر کن.");
  try {
    if (!chrome.cookies) {
      setStatus("bad", "دسترسی به کوکی نیست",
               "این مرورگر به chrome.cookies دسترسی نمی‌دهد — از کرومِ دسکتاپ یا کاناریِ اندروید استفاده کن.");
      return;
    }
    const r = await grabAll();
    const accounts = r.accounts;
    if (!accounts.length) {
      let detail = "هیچ کوکیِ لاگین گوگل در این مرورگر پیدا نشد.";
      if (r.currentJar.length) {
        detail = r.currentJar.length + " کوکیِ گوگل پیدا شد اما کوکیِ لاگین (SID/SAPISID) میان آن‌ها نیست.";
      }
      detail += " اول در همین مرورگر وارد aistudio.google.com شو و دوباره بزن.";
      setStatus("bad", "جیمیلی پیدا نشد", detail);
      out.value = "";
      renderAccounts([]);
      return;
    }
    renderAccounts(accounts);
    const payload = { v: 2, accounts: accounts };
    const b64 = toBase64(JSON.stringify(payload));
    out.value = b64;
    const names = accounts.map((a) => (a.email || "بدون نام")).join("، ");
    let copied = false;
    try {
      await navigator.clipboard.writeText(b64);
      copied = true;
    } catch (e) {}
    setStatus("ok",
              accounts.length + " جیمیل گرفته و " + (copied ? "کپی شد" : "آماده شد"),
              "حساب‌ها: " + names + " — خروجی در اپ (بخش AI Studio) بچسبان و «ثبت و ذخیرهٔ همهٔ جیمیل‌ها» را بزن.");
    toast((copied ? "کپی شد — " : "") + accounts.length + " جیمیل");
  } catch (e) {
    setStatus("bad", "خطا", String((e && e.message) || e));
  } finally {
    button.disabled = false;
  }
}

document.getElementById("btnGrab").addEventListener("click", runCapture);
