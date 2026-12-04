# Ryzen AI Max+ PRO 495 (Strix Halo, gfx1151): Vulkan vs ROCm

Date: 2026-12-04, build `bf63ecadd` (branch `mev_ryzen495`)

## System

- CPU: 16C/32T Zen 5 (AVX-512)
- GPU: Radeon 8065S iGPU (gfx1151), 160 GiB BIOS VRAM carve-out
- OS: Ubuntu 26.04, kernel 7.0.0-44-generic
- Vulkan: Mesa 26.2.4 RADV, API 1.4.354 (`KHR_coopmat`, int dot)
- ROCm: 7.16 (`/opt/rocm/core-10.1`)

Builds:

```bash
./scripts/build-ryzen-ai-vulkan.sh   # -> build-vulkan
./scripts/build-ryzen-ai.sh          # -> build-rocm (gfx1151)
```

## Command

Same for both backends (`build-vulkan/bin/llama-bench`, `build-rocm/bin/llama-bench`):

```bash
llama-bench -m <models> -ngl 99 -fa 1 -ub 512,2048 -b 2048 -p 512,4096 -n 128 -r 3 -o md
```

Raw output: [llama-bench-vulkan-bf63ecadd.md](llama-bench-vulkan-bf63ecadd.md), [llama-bench-rocm-bf63ecadd.md](llama-bench-rocm-bf63ecadd.md)

## Summary

t/s as Vulkan / ROCm, best of `-ub 512` and `-ub 2048` per backend. Δ = Vulkan vs ROCm.

| Model | Size | pp512 | Δ | pp4096 | Δ | tg128 | Δ |
|---|---:|---:|---:|---:|---:|---:|---:|
| Qwen3.5-9B Q4_K_M | 5.3 GiB | 1451 / 1403 | +3% | 1481 / 1388 | +7% | 40.4 / 39.3 | +3% |
| Qwen3.8-27B UD-Q4_K_M (dense) | 15.4 GiB | 490 / 462 | +6% | 466 / 436 | +7% | 13.7 / 13.4 | +2% |
| gpt-oss-20B MXFP4 | 11.3 GiB | 2737 / 2213 | +24% | 2736 / 2407 | +14% | 80.2 / 75.1 | +7% |
| Qwen3.6-35B-A3B UD-Q4_K_M | 21.1 GiB | 1772 / 1877 | -6% | 2188 / 1858 | +18% | 64.3 / 59.8 | +8% |
| Qwen3-Coder-Next 80B-A3B Q4_K_M | 45.1 GiB | 1127 / 1168 | -4% | 1481 / 1139 | +30% | 63.0 / 58.8 | +7% |
| gpt-oss-120B MXFP4 | 59.0 GiB | 1308 / 1162 | +13% | 1616 / 1372 | +18% | 58.4 / 53.0 | +10% |

## Observations

- Vulkan generates faster on every model (+2-10%, growing with model size).
- `-ub 2048` gives Vulkan +27-35% at pp4096 on the large MoE models. On ROCm it only helps gpt-oss.
- ROCm is slower on MXFP4 (gpt-oss) prompt processing, by 13-24%.
- ROCm only wins at pp512 on the Qwen MoE models (4-6%).
- Some ROCm runs were noisy: Qwen3-Coder-Next `-ub 2048` pp4096 882 ± 120, gpt-oss-120B `-ub 512` pp512 1040 ± 224, Qwen3.8-27B `-ub 512` tg128 10.9 ± 0.5. The table above uses each backend's better result.
- Recommended default on this machine: Vulkan with `-ngl 99 -fa on -ub 2048 -b 2048`.
