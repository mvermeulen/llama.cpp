#!/usr/bin/env python3
# Run scripts/bench-vs-ollama.py one engine at a time on the report's 7 models and sample peak VRAM/GTT above idle
# during each run. Appends to <out>/server_runs.csv (columns as in the 395 report, plus a note column).
#
# Usage:
#   ./run_server.py [--models-dir DIR] [--out DIR] [MODEL ...]     # no MODEL: all 7
#
# Models marked "ollama" use Ollama's own GGUF (resolved with `ollama show --modelfile`), the others a public GGUF
# under --models-dir (see MODELS for the file names, from the Hugging Face repos listed in ../index.html).
# Needs build-vulkan and build-rocm (scripts/build-ryzen-ai*.sh) and a running Ollama with the tags pulled.

import argparse, csv, glob, json, os, statistics, subprocess, sys, threading, time

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
BASE = "-ngl 99 -ub 2048 -b 2048"
SERVERS = {"Vulkan": ROOT + "/build-vulkan/bin/llama-server", "ROCm": ROOT + "/build-rocm/bin/llama-server"}

# name, GGUF under --models-dir or "ollama", Ollama tag, MTP: None, "head" (built in) or a draft GGUF under --models-dir
MODELS = [
    ("Qwen3.5-9B", "qwen3.5-9b-Q4_K_M/Qwen3.5-9B-Q4_K_M.gguf", "qwen3.5:9b", None),
    ("gpt-oss-20b", "gpt-oss-20b-MXFP4/gpt-oss-20b-MXFP4.gguf", "gpt-oss:20b", None),
    ("Mistral-Small-24B", "ollama", "mistral-small:24b", None),
    ("Qwen3.8-27B", "ollama", "qwen3.8:27b-mtp-q4_K_M", "head"),
    ("Gemma-4-26B-A4B", "gemma-4-26b-a4b-Q4_K_M/gemma-4-26B-A4B-it-Q4_K_M.gguf", "gemma4:26b",
     "gemma-4-26b-a4b-Q4_K_M/mtp-gemma-4-26B-A4B-it-Q8_0.gguf"),
    ("Qwen3-Coder-30B-A3B", "ollama", "qwen3-coder:30b", None),
    ("Qwen3.6-35B-A3B", "qwen3.6-35b-a3b-Q4_K_M/Qwen3.6-35B-A3B-Q4_K_M.gguf", "qwen3.6:35b",
     "qwen3.6-35b-a3b-Q4_K_M/mtp-Qwen3.6-35B-A3B-Q8_0.gguf"),
]
FIELDS = ["model", "engine", "backend", "config", "prompt_tokens", "prompt_tps", "prompt_sd", "gen_tps", "gen_sd",
          "peak_vram_gib", "peak_gtt_gib", "n_predict", "runs", "note"]


def amdgpu_dev():
    for c in sorted(glob.glob("/sys/class/drm/card[0-9]*")):
        drv = os.path.join(c, "device", "driver")
        if os.path.exists(drv) and os.path.basename(os.path.realpath(drv)) == "amdgpu":
            return os.path.join(c, "device")
    sys.exit("no amdgpu card found")


def ollama_gguf(tag):
    # the first FROM line is the model weights; a second one (projector) or DRAFT line is not used here
    out = subprocess.run(["ollama", "show", "--modelfile", tag], capture_output=True, text=True, check=True).stdout
    return next(line.split(None, 1)[1].strip() for line in out.splitlines() if line.startswith("FROM /"))


class Sampler(threading.Thread):
    def __init__(self, dev):
        super().__init__(daemon=True)
        self.dev = dev
        self.idle = (self.rd("vram"), self.rd("gtt"))
        self.peak = [0, 0]
        self.stop = False

    def rd(self, kind):
        with open(os.path.join(self.dev, "mem_info_%s_used" % kind)) as f:
            return int(f.read())

    def run(self):
        while not self.stop:
            self.peak = [max(self.peak[0], self.rd("vram") - self.idle[0]), max(self.peak[1], self.rd("gtt") - self.idle[1])]
            time.sleep(0.5)


def run(out, dev, model, engine, backend, config, args, n=[0]):
    n[0] += 1
    js = os.path.join(out, "json", "%s_%s_%s_%d.json" % (model, engine, backend, n[0]))
    os.makedirs(os.path.dirname(js), exist_ok=True)
    time.sleep(5)  # let memory from the previous run drain
    s = Sampler(dev)
    s.start()
    p = subprocess.run([sys.executable, ROOT + "/scripts/bench-vs-ollama.py", "--json", js, "--log-dir", out + "/logs"] + args)
    s.stop = True
    s.join()
    row = dict(model=model, engine=engine, backend=backend, config=config, n_predict=256, runs=3)
    if p.returncode != 0 or not os.path.exists(js):
        print("FAILED %s %s %s" % (model, engine, backend), flush=True)
        return dict(row, note="failed")
    r = json.load(open(js))["results"][0]
    return dict(row, prompt_tokens=r["prompt_tokens"],
                prompt_tps=round(statistics.mean(r["pp"]), 1), prompt_sd=round(statistics.stdev(r["pp"]), 1),
                gen_tps=round(statistics.mean(r["tg"]), 2), gen_sd=round(statistics.stdev(r["tg"]), 2),
                peak_vram_gib=round(s.peak[0] / 2**30, 1), peak_gtt_gib=round(s.peak[1] / 2**30, 1), note=r.get("device", ""))


def resolve(models_dir, name, gguf, tag, mtp):
    path = ollama_gguf(tag) if gguf == "ollama" else os.path.join(models_dir, gguf)
    draft = os.path.join(models_dir, mtp) if mtp and mtp != "head" else None
    return path, draft


def main():
    ap = argparse.ArgumentParser(description="bench-vs-ollama.py on the report models with peak VRAM/GTT sampling")
    ap.add_argument("--models-dir", default="/models/gguf", help="where the public GGUFs are (default: %(default)s)")
    ap.add_argument("--out", default=".", help="output dir for server_runs.csv, json/ and logs/ (default: %(default)s)")
    ap.add_argument("models", nargs="*", help="model names to run (default: all)")
    a = ap.parse_args()
    dev = amdgpu_dev()
    os.makedirs(a.out + "/logs", exist_ok=True)
    path = os.path.join(a.out, "server_runs.csv")
    new = not os.path.exists(path)
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, FIELDS)
        if new:
            w.writeheader()
        for name, gguf, tag, mtp in MODELS:
            if a.models and name not in a.models:
                continue
            gguf, draft = resolve(a.models_dir, name, gguf, tag, mtp)
            missing = [p for p in (gguf, draft) if p and not os.path.exists(p)]
            if missing:
                print("skip %s: %s missing" % (name, " ".join(missing)), flush=True)
                continue
            jobs = [("llama.cpp", be, "-ngl 99 -fa on -ub 2048 -b 2048", ["--gguf", gguf, "--server", "%s=%s:%s" % (be, srv, BASE)])
                    for be, srv in SERVERS.items()]
            jobs.append(("Ollama", "ROCm", "service settings: FA + q8_0 KV", ["--ollama-model", tag]))
            if mtp:
                spec = "--spec-type draft-mtp" + (" -md " + draft if draft else "")
                shown = "--spec-type draft-mtp" + (" -md " + os.path.basename(draft) if draft else "")
                jobs += [("llama.cpp", be, "-ngl 99 -fa on -ub 2048 -b 2048 " + shown,
                          ["--gguf", gguf, "--server", "%s=%s:%s %s" % (be, srv, BASE, spec)]) for be, srv in SERVERS.items()]
            for engine, be, config, args in jobs:
                print("=== %s %s %s %s" % (name, engine, be, config), flush=True)
                w.writerow(run(a.out, dev, name, engine, be, config, args))
                f.flush()


if __name__ == "__main__":
    main()
