import subprocess
import sys
import time

DEADLINE_MIN = int(sys.argv[1]) if len(sys.argv) > 1 else 45

LOG_PATH = ("/data/user/0/com.amirwolf.mangatranslator/"
            "files/manga.log")


def read_log():
    for cmd in (
        ("adb", "exec-out", "cat", LOG_PATH),
        ("adb", "exec-out", "su", "0", "cat", LOG_PATH),
        ("adb", "exec-out", "run-as", "com.amirwolf.mangatranslator",
         "cat", "files/manga.log"),
    ):
        try:
            r = subprocess.run(list(cmd), capture_output=True, text=True,
                               errors="replace", timeout=120)
            if r.stdout:
                return r.stdout
        except Exception:
            pass
    return ""


def main():
    deadline = time.time() + DEADLINE_MIN * 60
    last_len = 0
    while time.time() < deadline:
        try:
            log = read_log()
        except Exception as e:
            print(f"[wait-arm] log read failed: {e}")
            time.sleep(20)
            continue
        if len(log) != last_len:
            last_len = len(log)
            tail = log.strip().splitlines()[-1:] or [""]
            print(f"[wait-arm] {DEADLINE_MIN}min budget | tail: "
                  f"{tail[0][:120]}", flush=True)
        if "=== END" in log and "done=True" in log:
            print("[wait-arm] engine finished ✔")
            print(log[-4000:])
            return 0
        if "=== END" in log and "error=True" in log:
            print("[wait-arm] engine reported ERROR ✘")
            print(log[-4000:])
            return 1
        time.sleep(20)
    print("[wait-arm] TIMEOUT — engine never finished ✘")
    try:
        print(read_log()[-4000:])
    except Exception:
        pass
    return 1


if __name__ == "__main__":
    sys.exit(main())
