import re
import subprocess
import sys
import time

RUN_TXT = "شروع ترجمه"

LOG_PATH = ("/data/user/0/com.amirwolf.mangatranslator/"
            "files/manga.log")


def sh(*a, timeout=60):
    return subprocess.run(list(a), capture_output=True, text=True,
                          errors="replace", timeout=timeout)


def manga_log():
    for cmd in (
        ("adb", "exec-out", "cat", LOG_PATH),
        ("adb", "exec-out", "su", "0", "cat", LOG_PATH),
        ("adb", "exec-out", "run-as", "com.amirwolf.mangatranslator",
         "cat", "files/manga.log"),
    ):
        try:
            r = sh(*cmd, timeout=20)
            if r.stdout:
                return r.stdout
        except Exception:
            pass
    return ""


def screen_size():
    r = sh("adb", "shell", "wm", "size")
    m = re.search(r"(\d+)x(\d+)", r.stdout or "")
    return (int(m.group(1)), int(m.group(2))) if m else (1080, 1920)


def dump():
    sh("adb", "shell", "rm", "-f", "/sdcard/ui.xml")
    for _ in range(3):
        r = sh("adb", "shell", "uiautomator", "dump", "/sdcard/ui.xml")
        out = (r.stdout or "") + (r.stderr or "")
        if "dumped" in out or "hover" in out:
            c = sh("adb", "shell", "cat", "/sdcard/ui.xml")
            if "<node" in (c.stdout or ""):
                return c.stdout
        elif out.strip():
            print(f"[dump-raw] {out.strip()[:150]}")
        time.sleep(3)
    for _ in range(2):
        r = sh("adb", "exec-out", "uiautomator", "dump", "/dev/tty")
        s = (r.stdout or "")
        i = s.find("<?xml")
        if i < 0:
            i = s.find("<hierarchy")
        if i >= 0 and "<node" in s:
            return s[i:]
        if (s + (r.stderr or "")).strip():
            print(f"[dump-tty-raw] {((s + (r.stderr or ''))[:150]).strip()}")
        time.sleep(3)
    return ""


def blind_bottom_tap():
    w, h = screen_size()
    for _ in range(7):
        sh("adb", "shell", "input", "swipe", str(w // 2),
           str(int(h * 0.80)), str(w // 2), str(int(h * 0.12)), "700")
        time.sleep(0.7)
    time.sleep(1.2)
    sh("adb", "shell", "screencap", "-p", "/sdcard/bottom.png")
    sh("adb", "pull", "/sdcard/bottom.png", "/tmp/bottom.png")
    try:
        import cv2
        import numpy as np
        img = cv2.imread("/tmp/bottom.png")
        if img is None:
            print("[blind] screenshot خوانده نشد")
            return False
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        m1 = cv2.inRange(hsv, (0, 110, 120), (8, 255, 255))
        m2 = cv2.inRange(hsv, (172, 110, 120), (180, 255, 255))
        mask = cv2.morphologyEx(m1 | m2, cv2.MORPH_CLOSE,
                                np.ones((11, 11), np.uint8))
        n, _, stats, _ = cv2.connectedComponentsWithStats(mask)
        cands = []
        for i in range(1, n):
            x, y, bw, bh, area = stats[i]
            if bw > 320 and bh > 70 and area > 40000:
                cands.append((int(y + bh), int(x + bw // 2), int(y + bh // 2)))
        if not cands:
            print("[blind] دکمهٔ قرمزِ بزرگ پیدا نشد")
            return False
        cands.sort()
        _, cx, cy = cands[-1]
        if cy > h - 170:
            cy = h - 210
        sh("adb", "shell", "input", "tap", str(cx), str(cy))
        print(f"[blind] tapped {cx},{cy}")
        return True
    except Exception as e:
        print(f"[blind] cv2 failed: {e}")
        return False


def nodes(xml):
    for nm in re.finditer(r"<node[^>]*>", xml):
        tag = nm.group(0)
        mtext = re.search(r'text="([^"]*)"', tag)
        mdesc = re.search(r'content-desc="([^"]*)"', tag)
        mb = re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', tag)
        txt = ((mtext.group(1) if mtext else "") + " " +
               (mdesc.group(1) if mdesc else "")).strip()
        if mb:
            yield txt, tuple(int(v) for v in mb.groups())


def find_run(xml):
    best = None
    for txt, b in nodes(xml):
        if RUN_TXT in txt and (b[2] - b[0]) > 40 and (b[3] - b[1]) > 20:
            best = b
            break
    return best


def swipe_up():
    w, h = screen_size()
    sh("adb", "shell", "input", "swipe", str(w // 2), str(int(h * 0.78)),
       str(w // 2), str(int(h * 0.30)), "400")


def diagnose(xml, tag):
    try:
        with open(f"/tmp/ui_{tag}.xml", "w", encoding="utf-8") as f:
            f.write(xml)
    except Exception:
        pass
    texts = [t for t, _ in nodes(xml) if t.strip()][:40]
    print(f"[diag:{tag}] {len(texts)} texts: " + " | ".join(
        t[:28] for t in texts[:18]))


def main():
    w, h = screen_size()
    print(f"[tap-run-arm] screen {w}x{h}")
    pre_end_count = manga_log().count("END — done=")

    def job_finished_fast():
        return manga_log().count("END — done=") > pre_end_count

    for _ in range(3):
        sh("adb", "shell", "input", "swipe", str(w // 2), str(int(h * 0.3)),
           str(w // 2), str(int(h * 0.8)), "300")
        time.sleep(1)
    for attempt in range(18):
        xml = dump()
        if not xml:
            print(f"[tap-run-arm] dump failed (attempt {attempt})")
            if attempt == 11:
                print("[tap-run-arm] uiautomator بی‌فایده → فال‌بکِ تصویری")
                pre_len = len(manga_log())
                if blind_bottom_tap():
                    time.sleep(8)
                    if len(manga_log()) > pre_len:
                        print("[tap-run-arm] job started ✔ (blind)")
                        return 0
                    time.sleep(8)
                    if len(manga_log()) > pre_len:
                        print("[tap-run-arm] job started ✔ (blind, slow)")
                        return 0
                print("[tap-run-arm] blind tap نتیجه نداد")
            time.sleep(3)
            continue
        _all_nodes = list(nodes(xml))
        if any(("isn't responding" in t) or ("پاسخ نمی‌دهد" in t)
               for t, _ in _all_nodes):
            _wt = None
            for t, b_ in _all_nodes:
                if t.strip() in ("Wait", "صبر کن", "Wait for", "انتظار"):
                    _wt = b_
                    break
            if _wt:
                sh("adb", "shell", "input", "tap",
                   str((_wt[0] + _wt[2]) // 2), str((_wt[1] + _wt[3]) // 2))
                print("[tap-run-arm] launcher-ANR dialog → tapped Wait")
            else:
                sh("adb", "shell", "input", "keyevent", "4")
                print("[tap-run-arm] launcher-ANR dialog → back key")
            time.sleep(2)
            continue
        b = find_run(xml)
        if b:
            cx, cy = (b[0] + b[2]) // 2, (b[1] + b[3]) // 2
            if cy < h - 60 and cy > 60:
                sh("adb", "shell", "input", "tap", str(cx), str(cy))
                print(f"[tap-run-arm] tapped {cx},{cy}")
                time.sleep(2.5)
                xml2 = dump()
                if any("لغو ترجمه" in t for t, _ in nodes(xml2)):
                    print("[tap-run-arm] job started ✔")
                    return 0
                if job_finished_fast():
                    print("[tap-run-arm] job ran and finished fast (cached) ✔")
                    return 0
                b2 = find_run(xml2)
                if b2:
                    sh("adb", "shell", "input", "tap",
                       str((b2[0] + b2[2]) // 2), str((b2[1] + b2[3]) // 2))
                    time.sleep(2.5)
                    xml3 = dump()
                    if any("لغو ترجمه" in t for t, _ in nodes(xml3)):
                        print("[tap-run-arm] job started ✔ (retry)")
                        return 0
                    if job_finished_fast():
                        print("[tap-run-arm] fast-finish ✔ (retry)")
                        return 0
            else:
                swipe_up()
                time.sleep(1)
        else:
            diagnose(xml, f"miss_{attempt}")
            swipe_up()
            time.sleep(1)
    sh("adb", "shell", "screencap", "-p", "/sdcard/scr.png")
    sh("adb", "pull", "/sdcard/scr.png", "/tmp/scr_fail.png")
    r = sh("adb", "logcat", "-d", "-t", "400", "*:E")
    print("[tap-run-arm] --- logcat E tail ---")
    print((r.stdout or "")[-1800:])
    print("[tap-run-arm] شروع ترجمه button NOT found")
    return 1


if __name__ == "__main__":
    sys.exit(main())
