#!/usr/bin/env python3
# Build ../index.html from ../data/*.csv, reusing the style and tooltip script of the 395 page (branch mev_ryzen395,
# fetched from origin) and comparing against its server_runs.csv. The report text is written for the 390 results.
#
# Usage:
#   ./gen_report.py
import csv, io, math, os, re, subprocess, sys
from html import escape

DOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
ROOT = os.path.abspath(os.path.join(DOC, "..", ".."))
p395 = subprocess.run(["git", "-C", ROOT, "show", "origin/mev_ryzen395:docs/ryzen-ai-395/index.html"], capture_output=True, text=True, check=True).stdout
STYLE = re.search(r"<style>.*?</style>", p395, re.S).group(0).replace("mev_ryzen370 / mev_ryzen495 pages", "mev_ryzen370 / mev_ryzen395 / mev_ryzen495 pages")
SCRIPT = re.search(r"<div id=tip hidden></div>\s*<script>.*?</script>", p395, re.S).group(0)
r395 = list(csv.DictReader(io.StringIO(subprocess.run(["git", "-C", ROOT, "show", "origin/mev_ryzen395:docs/ryzen-ai-395/data/server_runs.csv"], capture_output=True, text=True, check=True).stdout)))

runs = list(csv.DictReader(open(DOC + "/data/server_runs.csv")))
bench = list(csv.DictReader(open(DOC + "/data/llama_bench.csv")))
MODELS = ["Qwen3.5-9B", "gpt-oss-20b", "Mistral-Small-24B", "Qwen3.8-27B", "Gemma-4-26B-A4B", "Qwen3-Coder-30B-A3B", "Qwen3.6-35B-A3B"]
INFO = {  # type, params, ollama tag, ollama file loads, llama.cpp file, size GiB
    "Qwen3.5-9B": ("dense", "9.7", "qwen3.5:9b", "no", "lmstudio-community Qwen3.5-9B-Q4_K_M", 5.2),
    "gpt-oss-20b": ("MoE", "21 / 3.6", "gpt-oss:20b", "no", "ggml-org gpt-oss-20b-MXFP4", 11.3),
    "Mistral-Small-24B": ("dense", "24", "mistral-small:24b", "yes", "Ollama's file", 13.3),
    "Qwen3.8-27B": ("dense", "27", "qwen3.8:27b-mtp-q4_K_M", "yes", "Ollama's file (has the MTP head)", 15.7),
    "Gemma-4-26B-A4B": ("MoE", "26 / 4", "gemma4:26b", "no", "lmstudio-community gemma-4-26B-A4B-it-Q4_K_M + ggml-org mtp-gemma-4-26B-A4B-it-Q8_0", 15.6),
    "Qwen3-Coder-30B-A3B": ("MoE", "30 / 3", "qwen3-coder:30b", "yes", "Ollama's file", 17.3),
    "Qwen3.6-35B-A3B": ("MoE", "35 / 3", "qwen3.6:35b", "no", "ggml-org Qwen3.6-35B-A3B-Q4_K_M + mtp-Qwen3.6-35B-A3B-Q8_0", 19.1),
}
OLLAMA_MTP = {"Qwen3.8-27B", "Gemma-4-26B-A4B"}  # Ollama drafts with MTP on these (seen in its log)
MTP_MODELS = ["Qwen3.8-27B", "Gemma-4-26B-A4B", "Qwen3.6-35B-A3B"]


def get(rows, model, engine, backend, mtp=False):
    for r in rows:
        if r["model"] == model and r["engine"] == engine and r["backend"] == backend and ("draft-mtp" in r["config"]) == mtp:
            return r
    return None


def f(r, k):
    return float(r[k])


def gm(xs):
    return math.exp(sum(math.log(x) for x in xs) / len(xs))


def pct(a, b):
    return 100 * (a / b - 1)


# ---- headline numbers
plain = {m: {be: get(runs, m, "llama.cpp", be) for be in ("Vulkan", "ROCm")} for m in MODELS}
mtp = {m: {be: get(runs, m, "llama.cpp", be, True) for be in ("Vulkan", "ROCm")} for m in MTP_MODELS}
oll = {m: get(runs, m, "Ollama", "ROCm") for m in MODELS}


def best(m, be):
    return mtp[m][be] if m in mtp else plain[m][be]


vk_vs_ol = gm([f(best(m, "Vulkan"), "gen_tps") / f(oll[m], "gen_tps") for m in MODELS])
vk_vs_rc = gm([f(plain[m]["Vulkan"], "gen_tps") / f(plain[m]["ROCm"], "gen_tps") for m in MODELS])
fastest = max(((f(best(m, "Vulkan"), "gen_tps"), m) for m in MODELS))
gen_vs_395 = gm([f(plain[m]["Vulkan"], "gen_tps") / f(get(r395, m, "llama.cpp", "Vulkan"), "gen_tps") for m in MODELS])
pp_vs_395 = gm([f(plain[m]["Vulkan"], "prompt_tps") / f(get(r395, m, "llama.cpp", "Vulkan"), "prompt_tps") for m in MODELS])
rc_pp_vs_395 = gm([f(plain[m]["ROCm"], "prompt_tps") / f(get(r395, m, "llama.cpp", "ROCm"), "prompt_tps") for m in MODELS])
peak = max(max(f(plain[m][be], "peak_vram_gib") for be in ("Vulkan", "ROCm")) for m in MODELS)
peak_ol = max(f(oll[m], "peak_vram_gib") for m in MODELS)
print("vk/ol %.3f vk/rc %.3f fastest %s gen395 %.3f pp395 %.3f rcpp395 %.3f peak %.1f peakol %.1f" % (vk_vs_ol, vk_vs_rc, fastest, gen_vs_395, pp_vs_395, rc_pp_vs_395, peak, peak_ol), file=sys.stderr)


# ---- charts
def ticks(vmax, step):
    return [i * step for i in range(int(vmax // step) + 1)]


def bar(x0, y, w, h, cls, tip, r=4.0):
    if w <= 0:
        return ""
    r = min(r, w, h / 2)
    return ('<path d="M%.1f %.1fh%.1fa%.1f %.1f 0 0 1 %.1f %.1fv%.1fa%.1f %.1f 0 0 1 -%.1f %.1fh-%.1fz" class="%s" data-tip="%s"><title>%s</title></path>\n'
            % (x0, y, w - r, r, r, r, r, h - 2 * r, r, r, r, r, w - r, cls, escape(tip), escape(tip)))


def axis(left, right, top, bottom, vmax, step, fmt="%g"):
    out = ""
    for t in ticks(vmax, step):
        x = left + (right - left) * t / vmax
        out += '<line x1="%.1f" x2="%.1f" y1="%d" y2="%d" class="grid"/>\n<text x="%.1f" y="12" class="tick" text-anchor="middle">%s</text>\n' % (x, x, top, bottom, x, fmt % t)
    return out


def speed_chart(key, label, vmax, step, order, valfmt):
    left, right, top = 190.0, 700.0, 22
    gh = 57
    H = top + gh * len(order) - 4
    s = '<div class=scroll><svg viewBox="0 0 760 %d" role="img" aria-label="%s" class="chart">\n' % (H, label) + axis(left, right, 18, H, vmax, step)
    for i, m in enumerate(order):
        y = top + gh * i
        s += '<text x="180" y="%.1f" class="lbl" text-anchor="end">%s</text>\n' % (y + 26.5, m)
        series = [("s-vk", "llama.cpp Vulkan", best(m, "Vulkan")), ("s-rc", "llama.cpp ROCm", best(m, "ROCm")), ("s-ol", "Ollama (ROCm)", oll[m])]
        top_v = max(f(r, key) for _, _, r in series)
        for j, (cls, name, r) in enumerate(series):
            v = f(r, key)
            note = " MTP draft" if "draft-mtp" in r["config"] else (" built-in MTP" if name.startswith("Ollama") and m in OLLAMA_MTP else "")
            w = (right - left) * v / vmax
            s += bar(left, y + 15 * j, w, 13, cls, "%s - %s%s: %s tok/s" % (m, name, note, valfmt % v))
            if v == top_v:
                s += '<text x="%.1f" y="%.1f" class="val">%s</text>\n' % (left + w + 10, y + 15 * j + 10.5, ("%.0f" if v >= 100 else "%.1f") % v)
    return s + "</svg></div>"


def mem_chart():
    left, right, top, vmax = 250.0, 730.0, 38, 35.0
    gh = 62
    H = top + gh * len(MODELS) - 36 + 22
    sc = (right - left) / vmax
    s = '<div class=scroll><svg viewBox="0 0 760 %d" role="img" aria-label="Peak GPU memory by location, GiB" class="chart">\n' % H + axis(left, right, 18, H, vmax, 5)
    cx = left + 32 * sc
    s += '<line x1="%.1f" x2="%.1f" y1="18" y2="%d" class="cap"/>\n<text x="%.1f" y="30" class="caplbl" text-anchor="end">32 GiB carve-out</text>\n' % (cx, cx, H, cx - 5)
    for i, m in enumerate(MODELS):
        y = top + gh * i
        s += '<text x="150" y="%.1f" class="lbl" text-anchor="end">%s</text>\n' % (y + 25.5, m)
        for j, (name, r) in enumerate([("Vulkan", plain[m]["Vulkan"]), ("ROCm", plain[m]["ROCm"]), ("Ollama (ROCm)", oll[m])]):
            yy = y + 15 * j
            full = "llama.cpp " + name if not name.startswith("Ollama") else name
            s += '<text x="242" y="%.1f" class="eng" text-anchor="end">%s</text>\n' % (yy + 10, name)
            v, g = f(r, "peak_vram_gib"), f(r, "peak_gtt_gib")
            wv = v * sc
            s += bar(left, yy, wv, 12, "m-vram", "%s - %s: %.1f GiB in the carve-out (VRAM)" % (m, full, v))
            if g >= 0.05:
                s += bar(left + wv + 4, yy, g * sc, 12, "m-gtt", "%s - %s: %.1f GiB in shared RAM (GTT)" % (m, full, g))
    return s + "</svg></div>"


# ---- tables
def all_models_table():
    rows = ""
    for m in MODELS:
        t, p, *_ = INFO[m]
        o, v, r = oll[m], plain[m]["Vulkan"], plain[m]["ROCm"]
        bv = best(m, "Vulkan")
        tg = [f(o, "gen_tps"), f(v, "gen_tps"), f(r, "gen_tps")]
        pp = [f(o, "prompt_tps"), f(v, "prompt_tps"), f(r, "prompt_tps")]
        mx_t, mx_p = max(tg), max(pp)
        cell = lambda x, mx, fm: '<td class=n>%s</td>' % ("<b>" + fm % x + "</b>" if x == mx else fm % x)
        mtpcell = '<td class=n><b>%.1f</b></td>' % f(bv, "gen_tps") if m in mtp else '<td class=n class=dim>&ndash;</td>'
        ch = pct(f(bv, "gen_tps"), f(o, "gen_tps"))
        rows += ('<tr><th scope=row>%s</th><td>%s</td><td class=n>%s</td>%s%s%s%s<td class=n><span class=%s>%+.0f%%</span></td>%s%s%s</tr>\n'
                 % (m, t, p, cell(tg[0], mx_t, "%.1f") + ("<sup>MTP</sup>" if m in OLLAMA_MTP else ""), cell(tg[1], mx_t, "%.1f"), cell(tg[2], mx_t, "%.1f"),
                    mtpcell, "good" if ch > 0 else "bad", ch, cell(pp[0], mx_p, "%.0f"), cell(pp[1], mx_p, "%.0f"), cell(pp[2], mx_p, "%.0f")))
    rows = rows.replace("</td><sup>MTP</sup>", " <sup>MTP</sup></td>").replace("class=n class=dim", "class=\"n dim\"")
    return rows


def mem_table():
    rows = ""
    for m in MODELS:
        cells = "".join('<td class=n>%s</td><td class=n>%s</td>' % (r["peak_vram_gib"], r["peak_gtt_gib"]) for r in (plain[m]["Vulkan"], plain[m]["ROCm"], oll[m]))
        rows += "<tr><th scope=row>%s</th>%s</tr>\n" % (m, cells)
    return rows


def mtp_table():
    rows = ""
    acc = {"Qwen3.8-27B": "", "Gemma-4-26B-A4B": "74-80%", "Qwen3.6-35B-A3B": "70-74%"}
    for m in MTP_MODELS:
        draft = "built-in MTP head" if m == "Qwen3.8-27B" else "<code>-md</code> ggml-org <code>mtp-*-Q8_0.gguf</code>"
        for be in ("Vulkan", "ROCm"):
            a, b = plain[m][be], mtp[m][be]
            rows += ('<tr><th scope=row>%s</th><td>llama.cpp %s</td><td>%s</td><td class=n>%.1f</td><td class=n><b>%.1f</b> &plusmn; %.1f</td><td class=n><span class=good>%+.0f%%</span></td><td class=n>%.0f</td><td class=n>%.0f</td></tr>\n'
                     % (m, be, draft, f(a, "gen_tps"), f(b, "gen_tps"), f(b, "gen_sd"), pct(f(b, "gen_tps"), f(a, "gen_tps")), f(a, "prompt_tps"), f(b, "prompt_tps")))
        o = oll[m]
        rows += ('<tr><th scope=row>%s</th><td>Ollama (ROCm)</td><td>%s</td><td class="n dim">&ndash;</td><td class=n>%.1f</td><td class="n dim">&ndash;</td><td class="n dim">&ndash;</td><td class=n>%.0f</td></tr>\n'
                 % (m, "built in" if m in OLLAMA_MTP else "none", f(o, "gen_tps"), f(o, "prompt_tps")))
    return rows


def ub_table():
    d = {}
    for r in bench:
        d[(r["model"], r["backend"], r["test"], r["n_ubatch"])] = float(r["tokens_per_s"])
    rows = ""
    for m in MODELS:
        for be in ("Vulkan", "ROCm"):
            vals = [d[(m, be, "pp4096", u)] for u in ("512", "1024", "2048")]
            mx = max(vals)
            c = "".join('<td class=n>%s</td>' % ("<b>%.0f</b>" % v if v == mx else "%.0f" % v) for v in vals)
            g = pct(vals[2], vals[0])
            rows += ('<tr><th scope=row>%s</th><td>%s</td><td>%s</td>%s<td class=n><span class=%s>%+.0f%%</span></td><td class=n>%.1f</td></tr>\n'
                     % (m, INFO[m][0], be, c, "good" if g >= 1 else ("bad" if g <= -1 else "dim"), g, d[(m, be, "tg128", "512")]))
    return rows


def vs395_table():
    rows = ""
    for m in MODELS:
        a, b = plain[m]["Vulkan"], get(r395, m, "llama.cpp", "Vulkan")
        c, e = plain[m]["ROCm"], get(r395, m, "llama.cpp", "ROCm")
        rows += ('<tr><th scope=row>%s</th><td class=n>%.1f</td><td class=n>%.1f</td><td class=n>%+.0f%%</td><td class=n>%.0f</td><td class=n>%.0f</td><td class=n>%+.0f%%</td><td class=n>%.0f</td><td class=n>%.0f</td><td class=n>%+.0f%%</td></tr>\n'
                 % (m, f(b, "gen_tps"), f(a, "gen_tps"), pct(f(a, "gen_tps"), f(b, "gen_tps")),
                    f(b, "prompt_tps"), f(a, "prompt_tps"), pct(f(a, "prompt_tps"), f(b, "prompt_tps")),
                    f(e, "prompt_tps"), f(c, "prompt_tps"), pct(f(c, "prompt_tps"), f(e, "prompt_tps"))))
    return rows


def files_table():
    return "".join('<tr><th scope=row>%s</th><td><code>%s</code></td><td>%s</td><td>%s</td><td class=n>%.1f</td></tr>\n'
                   % (m, INFO[m][2], INFO[m][3], escape(INFO[m][4]), INFO[m][5]) for m in MODELS)


with open(DOC + "/data/models.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["model", "type", "params_b_total_active", "quant", "llama_cpp_file_gib", "ollama_tag", "ollama_file_loads_in_llama_cpp", "llama_cpp_file"])
    for m in MODELS:
        t, p, tag, loads, fn, sz = INFO[m]
        w.writerow([m, t, p, "MXFP4" if m == "gpt-oss-20b" else "Q4_K_M", sz, tag, loads, fn])

order_tg = sorted(MODELS, key=lambda m: -f(best(m, "Vulkan"), "gen_tps"))
order_pp = sorted(MODELS, key=lambda m: -max(f(best(m, be), "prompt_tps") for be in ("Vulkan", "ROCm")))
q36v, q36r = mtp["Qwen3.6-35B-A3B"]["Vulkan"], plain["Qwen3.6-35B-A3B"]["Vulkan"]
gmv, gmp = mtp["Gemma-4-26B-A4B"]["Vulkan"], plain["Gemma-4-26B-A4B"]["Vulkan"]
q38v, q38p = mtp["Qwen3.8-27B"]["Vulkan"], plain["Qwen3.8-27B"]["Vulkan"]

html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Ryzen AI Max 390 LLM Benchmarks</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&family=Space+Grotesk:wght@500;600&display=swap">
{STYLE}

</head>
<body>

<div class=wrap>
<header>
  <div class=eyebrow>llama.cpp branch mev_ryzen390 &middot; 2026-11-21</div>
  <h1>Ryzen AI Max PRO 390 LLM benchmarks</h1>
  <p class=muted>The same seven models from 9B to 35B parameters as the mev_ryzen395 report, run fully on the integrated GPU with llama.cpp (Vulkan and ROCm) and compared against Ollama, on the smaller Strix Halo part with 64 GB and a 32 GiB BIOS VRAM carve-out. Peak GPU memory was sampled during every run, and three models were also run with MTP speculative decoding.</p>
  <div class=specs><span>CPU: 12C/24T Zen 5, AVX-512</span><span>GPU: Radeon 8050S, gfx1151, 32 CUs</span><span>Memory: 64 GB, 256-bit; 32 GiB carve-out + 30.4 GiB system RAM, 15.2 GiB GTT</span><span>ROCm 10.2 (HIP 7.17) &middot; Mesa 26.0.8 RADV &middot; Ollama 0.40.16</span></div>
</header>

<div class=tiles>
  <div class=tile><span class=v>3 of 3</span><span class=k>engines put the model in the carve-out (Vulkan, ROCm, Ollama)</span></div>
  <div class=tile><span class=v>{fastest[0]:.1f}</span><span class=k>tok/s generation, {fastest[1]} on Vulkan with an MTP draft (fastest)</span></div>
  <div class=tile><span class=v>{pct(vk_vs_ol, 1):+.0f}%</span><span class=k>Vulkan generation vs Ollama, geometric mean of 7 models, MTP where available</span></div>
  <div class=tile><span class=v>{pct(gen_vs_395, 1):+.0f}%</span><span class=k>Vulkan generation vs the 395 (same models); prompts {pct(pp_vs_395, 1):+.0f}%</span></div>
</div>

<section>
  <h2>Recommended settings</h2>
  <div class=rec>
    <p>Serve models with the Vulkan build; it generates fastest on every model. Add an MTP draft where one exists, it is the biggest single gain.</p>
    <pre>./scripts/check-ryzen-ai.sh             # read-only setup check
./scripts/build-ryzen-ai-vulkan.sh      # -> build-vulkan

build-vulkan/bin/llama-server -m model.gguf -ngl 99 -fa on -ub 2048 -b 2048 --jinja
#   + --spec-type draft-mtp                       model with an MTP head (Qwen3.8-27B):  {f(q38p,'gen_tps'):.1f} -> {f(q38v,'gen_tps'):.1f} tok/s
#   + --spec-type draft-mtp -md mtp-*.gguf        ggml-org draft (Gemma-4-26B-A4B):     {f(gmp,'gen_tps'):.1f} -> {f(gmv,'gen_tps'):.1f} tok/s
#                                                 ggml-org draft (Qwen3.6-35B-A3B):     {f(q36r,'gen_tps'):.1f} -> {f(q36v,'gen_tps'):.1f} tok/s</pre>
    <p class=muted>The largest model here peaked at {peak:.1f} GiB in the carve-out with llama.cpp ({peak_ol:.1f} GiB with Ollama) at 16k context, so about 10 GiB is left for longer contexts.</p>
  </div>
</section>

<section>
  <h2>Findings</h2>
  <ul class=find>
    <li><b>All three engines use the carve-out.</b> Unlike the 395, where llama.cpp ROCm and Ollama put every model in shared RAM (GTT), here ROCm and Ollama place it in VRAM like Vulkan does. ROCm appears to use the larger of the two memory pools: here it reports the 32 GiB carve-out as device memory, since GTT is at its default of half the 30.4 GiB the OS sees (15.2 GiB); the 395 had <code>ttm.pages_limit</code> raised so ROCm reported 100 GiB of GTT.</li>
    <li><b>Generation matches the 395, prompts do not.</b> Both parts have the same 256-bit memory bus, and generation is memory bound: Vulkan generation is {pct(gen_vs_395,1):+.0f}% vs the 395 (geometric mean). Prompt processing is compute bound and the 8050S has 32 CUs against 40: Vulkan prompts are {pct(pp_vs_395,1):+.0f}%, ROCm {pct(rc_pp_vs_395,1):+.0f}%.</li>
    <li><b>Vulkan generates fastest on every model</b>, {pct(vk_vs_rc,1):+.0f}% over llama.cpp ROCm (geometric mean, 5-38% per model). The gap is largest on the MoE models and smallest on the dense ones.</li>
    <li><b>ROCm now leads on prompts for the dense models.</b> ROCm processes prompts 3-6% faster than Vulkan in the server runs on Qwen3.5-9B, Mistral-Small-24B, Qwen3.8-27B and Gemma-4-26B-A4B, and 7-12% faster in llama-bench at 4096 tokens. Vulkan leads on gpt-oss-20b (+8%) and Qwen3.6-35B-A3B (+2%); Qwen3-Coder-30B-A3B is within 2.5% either way. On the 395 Vulkan led or tied on every model.</li>
    <li><b>Ollama now drafts with MTP on Gemma-4 and Qwen3.8.</b> The current <code>gemma4:26b</code> pulls a separate 0.46 GB MTP draft (74-78% acceptance in Ollama's log), which lifts it to {f(oll['Gemma-4-26B-A4B'],'gen_tps'):.1f} tok/s, ahead of plain llama.cpp ({f(gmp,'gen_tps'):.1f}). With ggml-org's public draft and <code>--spec-type draft-mtp -md</code>, llama.cpp Vulkan reaches {f(gmv,'gen_tps'):.1f} tok/s.</li>
    <li><b>MTP drafts add 36-103% generation.</b> Most on the dense Qwen3.8-27B (Vulkan {f(q38p,'gen_tps'):.1f} -> {f(q38v,'gen_tps'):.1f}), 36-40% on the Vulkan MoE runs and 61-72% on ROCm. Prompt speed drops 0.5-6%.</li>
    <li><b><code>-ub 2048</code> helps MoE models, not dense ones on ROCm.</b> At 4096 prompt tokens it gains 11-27% over <code>-ub 512</code> on MoE models with Vulkan and 3-15% with ROCm; dense models change by -4 to +13%, and ROCm is 1-4% slower on all three dense models.</li>
  </ul>
</section>

<section>
  <h2>Where the model lives</h2>
  <p class=muted>Peak memory above idle during each run, sampled every 0.5 s from <code>mem_info_vram_used</code> and <code>mem_info_gtt_used</code>. Teal is the BIOS carve-out (VRAM), gold is shared system RAM (GTT). Hover a bar for its value.</p>
  <div class=legend><span><i style="background:var(--vram)"></i>carve-out (VRAM)</span><span><i style="background:var(--gtt)"></i>shared RAM (GTT)</span></div>
  {mem_chart()}
</section>

<section>
  <h2>Generation speed</h2>
  <p class=muted>llama-server and Ollama, 256 tokens generated after a 2.5-2.9k token prompt, mean of 3 runs after a warm-up, context 16384. llama.cpp runs use <code>-ngl 99 -fa on -ub 2048 -b 2048</code>, plus <code>--spec-type draft-mtp</code> for Qwen3.8-27B, Gemma-4-26B-A4B and Qwen3.6-35B-A3B. Ollama drafts with MTP on Qwen3.8-27B and Gemma-4-26B-A4B. The fastest engine in each group is labeled.</p>
  <div class=legend><span><i style="background:var(--vk)"></i>llama.cpp Vulkan</span><span><i style="background:var(--rc)"></i>llama.cpp ROCm</span><span><i style="background:var(--ol)"></i>Ollama (ROCm runner)</span></div>
  {speed_chart("gen_tps", "Generation speed in tokens per second", 80, 10, order_tg, "%.1f")}
</section>

<section>
  <h2>Prompt processing speed</h2>
  <p class=muted>Same runs, prompt tokens per second.</p>
  <div class=legend><span><i style="background:var(--vk)"></i>llama.cpp Vulkan</span><span><i style="background:var(--rc)"></i>llama.cpp ROCm</span><span><i style="background:var(--ol)"></i>Ollama (ROCm runner)</span></div>
  {speed_chart("prompt_tps", "Prompt speed in tokens per second", 1750, 250, order_pp, "%.1f")}
</section>

<section>
  <h2>All models</h2>
  <p class=muted>tok/s, mean of 3 runs. Vulkan and ROCm columns are without drafting; MTP is llama.cpp Vulkan with an MTP draft. Change is the best Vulkan result against Ollama. <sup>MTP</sup> marks Ollama runs that drafted with MTP.</p>
  <div class=scroll><table><thead><tr><th>Model</th><th>Type</th><th class=n>Params B<br>total / active</th><th class=n>Ollama tg</th><th class=n>Vulkan tg</th><th class=n>ROCm tg</th><th class=n>Vulkan<br>MTP tg</th><th class=n>Change</th><th class=n>Ollama pp</th><th class=n>Vulkan pp</th><th class=n>ROCm pp</th></tr></thead><tbody>
{all_models_table()}</tbody></table></div>
</section>

<section>
  <h2>Compared with the Ryzen AI Max+ PRO 395</h2>
  <p class=muted>Same models, files, settings and script on the mev_ryzen395 machine (Radeon 8060S, 40 CUs, same 32 GiB carve-out). tok/s without drafting.</p>
  <div class=scroll><table><thead><tr><th>Model</th><th class=n>395 Vulkan tg</th><th class=n>390 Vulkan tg</th><th class=n>Change</th><th class=n>395 Vulkan pp</th><th class=n>390 Vulkan pp</th><th class=n>Change</th><th class=n>395 ROCm pp</th><th class=n>390 ROCm pp</th><th class=n>Change</th></tr></thead><tbody>
{vs395_table()}</tbody></table></div>
</section>

<section>
  <h2>Peak memory by engine</h2>
  <p class=muted>GiB above idle (0.6 GiB VRAM, 0.1 GiB GTT).</p>
  <div class=scroll><table><thead><tr><th>Model</th><th class=n>Vulkan<br>VRAM</th><th class=n>Vulkan<br>GTT</th><th class=n>ROCm<br>VRAM</th><th class=n>ROCm<br>GTT</th><th class=n>Ollama<br>VRAM</th><th class=n>Ollama<br>GTT</th></tr></thead><tbody>
{mem_table()}</tbody></table></div>
</section>

<section>
  <h2>MTP speculative decoding</h2>
  <p class=muted>Qwen3.8-27B uses the MTP head in Ollama's file. Gemma-4-26B-A4B and Qwen3.6-35B-A3B use the separate Q8_0 draft files from ggml-org's GGUF repos (0.43 and 1.9 GB) with <code>--spec-type draft-mtp -md</code>; 74-80% and 70-74% of drafted tokens were accepted.</p>
  <div class=scroll><table><thead><tr><th>Model</th><th>Engine</th><th>Draft</th><th class=n>tg without</th><th class=n>tg with MTP</th><th class=n>Gain</th><th class=n>pp without</th><th class=n>pp with</th></tr></thead><tbody>
{mtp_table()}</tbody></table></div>
</section>

<section>
  <h2>Micro-batch size</h2>
  <p class=muted><code>llama-bench -ngl 99 -fa 1 -b 2048 -ub 512,1024,2048 -p 4096 -n 128</code>, prompt tok/s at 4096 tokens, mean of 3. Gain is <code>-ub 2048</code> against the default 512.</p>
  <div class=scroll><table><thead><tr><th>Model</th><th>Type</th><th>Backend</th><th class=n>-ub 512</th><th class=n>-ub 1024</th><th class=n>-ub 2048</th><th class=n>Gain</th><th class=n>tg128</th></tr></thead><tbody>
{ub_table()}</tbody></table></div>
</section>

<section>
  <h2>Model files</h2>
  <div class=scroll><table><thead><tr><th>Model</th><th>Ollama tag</th><th>Ollama file loads in llama.cpp</th><th>llama.cpp file</th><th class=n>Size GiB</th></tr></thead><tbody>
{files_table()}</tbody></table></div>
</section>

<footer>
  <p>Method: each run gets a unique prompt prefix so no prompt cache is reused; one warm-up, then 3 measured runs, context 16384, power profile set to performance. Ollama runs with its service settings (flash attention, q8_0 KV cache, ROCm runner). Engines run one at a time. Measured with <code>scripts/bench-vs-ollama.py</code> and <code>llama-bench</code> from branch mev_ryzen390 (master a946eb541 plus the Ryzen AI scripts).</p>
  <p>Raw data: data/models.csv, data/server_runs.csv, data/llama_bench.csv. To reproduce: bench/run_server.py and bench/run_bench.py write the CSVs, bench/gen_report.py builds this page.</p>
</footer>
</div>
{SCRIPT}
</body>
</html>
"""
open(DOC + "/index.html", "w").write(html)
