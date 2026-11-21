#!/usr/bin/env python3
# llama-bench -ub sweep on both builds for the report's models; appends to <out>/llama_bench.csv (370 report format).
#
# Usage:
#   ./run_bench.py [--models-dir DIR] [--out DIR] [MODEL ...]     # no MODEL: all 7

import argparse, csv, json, os, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_server import MODELS, ROOT, resolve  # noqa: E402

BENCH = {"Vulkan": ROOT + "/build-vulkan/bin/llama-bench", "ROCm": ROOT + "/build-rocm/bin/llama-bench"}


def main():
    ap = argparse.ArgumentParser(description="llama-bench -ub sweep on the Vulkan and ROCm builds")
    ap.add_argument("--models-dir", default="/models/gguf", help="where the public GGUFs are (default: %(default)s)")
    ap.add_argument("--out", default=".", help="output dir for llama_bench.csv (default: %(default)s)")
    ap.add_argument("models", nargs="*", help="model names to run (default: all)")
    a = ap.parse_args()
    path = os.path.join(a.out, "llama_bench.csv")
    new = not os.path.exists(path)
    with open(path, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["model", "backend", "n_ubatch", "flash_attn", "test", "tokens_per_s", "stdev"])
        for name, gguf, tag, mtp in MODELS:
            if a.models and name not in a.models:
                continue
            gguf, _ = resolve(a.models_dir, name, gguf, tag, None)
            if not os.path.exists(gguf):
                print("skip %s: %s missing" % (name, gguf), flush=True)
                continue
            for be, binp in BENCH.items():
                print("=== %s %s" % (name, be), flush=True)
                p = subprocess.run([binp, "-m", gguf, "-ngl", "99", "-fa", "1", "-ub", "512,1024,2048", "-b", "2048",
                                    "-p", "512,4096", "-n", "128", "-r", "3", "-o", "json"], capture_output=True, text=True)
                if p.returncode != 0:
                    print("FAILED: " + p.stderr[-600:], flush=True)
                    w.writerow([name, be, "", "on", "failed", "", ""])
                    f.flush()
                    continue
                for r in json.loads(p.stdout):
                    if not r["n_prompt"] and r["n_ubatch"] != 512:
                        continue  # generation does not depend on -ub, keep one row
                    test = "pp%d" % r["n_prompt"] if r["n_prompt"] else "tg%d" % r["n_gen"]
                    w.writerow([name, be, r["n_ubatch"], "on", test, round(r["avg_ts"], 2), round(r["stddev_ts"], 2)])
                f.flush()


if __name__ == "__main__":
    main()
