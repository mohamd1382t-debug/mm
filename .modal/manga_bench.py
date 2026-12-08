# -*- coding: utf-8 -*-

import json
import os
import re
import subprocess

import modal

REPO = "https://github.com/mohamd1382t-debug/mm"
GPU_TYPE = os.environ.get("MODAL_GPU", "T4")

app = modal.App("manga-gpu-bench")

image = (
    modal.Image.debian_slim(python_version="3.12")
    .apt_install("git", "libgl1", "libglib2.0-0", "libgomp1")
    .pip_install(
        "onnxruntime-gpu[cuda,cudnn]==1.26.0",
        "opencv-python-headless>=4.8",
        "numpy>=1.24,<2.3",
        "rapidocr>=3.9.2",
        "rapidocr-onnxruntime>=1.3",
        "pillow>=10.0",
        "requests>=2.31",
        "arabic-reshaper>=3.0",
        "python-bidi>=0.4",
        "pymupdf>=1.24",
        "pycryptodome>=3.19",
    )
    .run_commands(
        "git clone --depth 1 " + REPO + " /root/manga",
        "cd /root/manga && MANGA_FILES_DIR=/root/models_shared "
        "python -c 'import manga' || true",
    )
)


def _clone(ref: str, work: str):
    if re.fullmatch(r"[0-9a-fA-F]{7,40}", ref or ""):
        subprocess.run(
            ["git", "clone", "--depth", "1", REPO, work],
            check=True, timeout=300)
        subprocess.run(
            ["git", "-C", work, "fetch", "--depth", "1", "origin", ref],
            check=True, timeout=300)
        subprocess.run(
            ["git", "-C", work, "checkout", "FETCH_HEAD"],
            check=True, timeout=60)
    else:
        subprocess.run(
            ["git", "clone", "--depth", "1",
             "--branch", ref or "main", REPO, work],
            check=True, timeout=300)


@app.function(image=image, gpu=GPU_TYPE, timeout=5400)
def run_bench(ref: str = "main") -> dict:
    out = {}

    def _one(tag: str, env_extra: dict) -> dict:
        work = "/root/work_" + tag
        _clone(ref, work)
        env = dict(os.environ)
        env.update(env_extra)
        env["MANGA_FILES_DIR"] = "/root/models_shared"
        env["SPEED_OUT"] = "/tmp/speed_%s.json" % tag
        p = subprocess.run(
            ["python", "-u", "scripts/bench_speed_gh.py"],
            cwd=work, env=env, capture_output=True, text=True,
            timeout=5400,
        )
        log = (p.stdout or "") + (p.stderr or "")
        data = None
        try:
            with open("/tmp/speed_%s.json" % tag, encoding="utf-8") as fh:
                data = json.load(fh)
        except Exception:
            pass
        return {"rc": p.returncode, "json": data,
                "tail": "\n".join(log.split("\n")[-60:])}

    out["gpu"] = _one("gpu", {"SPEED_GPU": "1"})
    out["cpu_ov"] = _one("cpu_ov",
                         {"MANGA_OV_OCR": "1", "MANGA_OV_THREADS": "off"})
    return out


if __name__ == "__main__":
    with app.run():
        ref = os.environ.get("BENCH_REF", "main")
        res = run_bench.remote(ref)
        for tag, title in (("gpu", "GPU"), ("cpu_ov", "CPU + OpenVINO")):
            print("═══ %s ═══" % title)
            print(json.dumps(res[tag]["json"] or {"rc": res[tag]["rc"]},
                             ensure_ascii=False, indent=1))
            print(res[tag]["tail"])
            print()
        with open("bench_modal_summary.json", "w", encoding="utf-8") as fh:
            json.dump(res, fh, ensure_ascii=False, indent=1)
        print("ذخیره شد: bench_modal_summary.json")
