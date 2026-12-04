| model                          |       size |     params | backend    | ngl | n_ubatch |  fa |            test |                  t/s |
| ------------------------------ | ---------: | ---------: | ---------- | --: | -------: | --: | --------------: | -------------------: |
| qwen35 9B Q4_K - Medium        |   5.28 GiB |     8.95 B | Vulkan     |  99 |      512 |   1 |           pp512 |       1402.19 ± 5.17 |
| qwen35 9B Q4_K - Medium        |   5.28 GiB |     8.95 B | Vulkan     |  99 |      512 |   1 |          pp4096 |      1404.72 ± 19.52 |
| qwen35 9B Q4_K - Medium        |   5.28 GiB |     8.95 B | Vulkan     |  99 |      512 |   1 |           tg128 |         40.42 ± 0.20 |
| qwen35 9B Q4_K - Medium        |   5.28 GiB |     8.95 B | Vulkan     |  99 |     2048 |   1 |           pp512 |       1450.82 ± 0.78 |
| qwen35 9B Q4_K - Medium        |   5.28 GiB |     8.95 B | Vulkan     |  99 |     2048 |   1 |          pp4096 |       1481.40 ± 0.84 |
| qwen35 9B Q4_K - Medium        |   5.28 GiB |     8.95 B | Vulkan     |  99 |     2048 |   1 |           tg128 |         40.40 ± 0.16 |
| qwen35 27B Q4_K - Medium       |  15.42 GiB |    27.32 B | Vulkan     |  99 |      512 |   1 |           pp512 |        490.15 ± 6.31 |
| qwen35 27B Q4_K - Medium       |  15.42 GiB |    27.32 B | Vulkan     |  99 |      512 |   1 |          pp4096 |        466.34 ± 0.28 |
| qwen35 27B Q4_K - Medium       |  15.42 GiB |    27.32 B | Vulkan     |  99 |      512 |   1 |           tg128 |         13.72 ± 0.02 |
| qwen35 27B Q4_K - Medium       |  15.42 GiB |    27.32 B | Vulkan     |  99 |     2048 |   1 |           pp512 |        483.14 ± 8.72 |
| qwen35 27B Q4_K - Medium       |  15.42 GiB |    27.32 B | Vulkan     |  99 |     2048 |   1 |          pp4096 |        453.40 ± 7.10 |
| qwen35 27B Q4_K - Medium       |  15.42 GiB |    27.32 B | Vulkan     |  99 |     2048 |   1 |           tg128 |         13.59 ± 0.05 |
| gpt-oss 20B MXFP4 MoE          |  11.27 GiB |    20.91 B | Vulkan     |  99 |      512 |   1 |           pp512 |      2736.85 ± 13.05 |
| gpt-oss 20B MXFP4 MoE          |  11.27 GiB |    20.91 B | Vulkan     |  99 |      512 |   1 |          pp4096 |      2608.53 ± 30.85 |
| gpt-oss 20B MXFP4 MoE          |  11.27 GiB |    20.91 B | Vulkan     |  99 |      512 |   1 |           tg128 |         80.22 ± 0.05 |
| gpt-oss 20B MXFP4 MoE          |  11.27 GiB |    20.91 B | Vulkan     |  99 |     2048 |   1 |           pp512 |      2736.73 ± 15.02 |
| gpt-oss 20B MXFP4 MoE          |  11.27 GiB |    20.91 B | Vulkan     |  99 |     2048 |   1 |          pp4096 |       2736.20 ± 7.05 |
| gpt-oss 20B MXFP4 MoE          |  11.27 GiB |    20.91 B | Vulkan     |  99 |     2048 |   1 |           tg128 |         80.12 ± 0.05 |
| qwen35moe 35B.A3B Q4_K - Medium |  21.10 GiB |    35.51 B | Vulkan     |  99 |      512 |   1 |           pp512 |      1769.35 ± 12.74 |
| qwen35moe 35B.A3B Q4_K - Medium |  21.10 GiB |    35.51 B | Vulkan     |  99 |      512 |   1 |          pp4096 |      1716.75 ± 11.18 |
| qwen35moe 35B.A3B Q4_K - Medium |  21.10 GiB |    35.51 B | Vulkan     |  99 |      512 |   1 |           tg128 |         64.30 ± 0.12 |
| qwen35moe 35B.A3B Q4_K - Medium |  21.10 GiB |    35.51 B | Vulkan     |  99 |     2048 |   1 |           pp512 |      1772.29 ± 13.17 |
| qwen35moe 35B.A3B Q4_K - Medium |  21.10 GiB |    35.51 B | Vulkan     |  99 |     2048 |   1 |          pp4096 |      2187.51 ± 21.86 |
| qwen35moe 35B.A3B Q4_K - Medium |  21.10 GiB |    35.51 B | Vulkan     |  99 |     2048 |   1 |           tg128 |         64.35 ± 0.18 |
| qwen3next 80B.A3B Q4_K - Medium |  45.08 GiB |    79.67 B | Vulkan     |  99 |      512 |   1 |           pp512 |       1127.32 ± 8.86 |
| qwen3next 80B.A3B Q4_K - Medium |  45.08 GiB |    79.67 B | Vulkan     |  99 |      512 |   1 |          pp4096 |       1093.82 ± 7.06 |
| qwen3next 80B.A3B Q4_K - Medium |  45.08 GiB |    79.67 B | Vulkan     |  99 |      512 |   1 |           tg128 |         63.02 ± 0.08 |
| qwen3next 80B.A3B Q4_K - Medium |  45.08 GiB |    79.67 B | Vulkan     |  99 |     2048 |   1 |           pp512 |       1115.75 ± 7.47 |
| qwen3next 80B.A3B Q4_K - Medium |  45.08 GiB |    79.67 B | Vulkan     |  99 |     2048 |   1 |          pp4096 |       1480.58 ± 5.36 |
| qwen3next 80B.A3B Q4_K - Medium |  45.08 GiB |    79.67 B | Vulkan     |  99 |     2048 |   1 |           tg128 |         63.02 ± 0.10 |
| gpt-oss 120B MXFP4 MoE         |  59.02 GiB |   116.83 B | Vulkan     |  99 |      512 |   1 |           pp512 |       1307.87 ± 6.74 |
| gpt-oss 120B MXFP4 MoE         |  59.02 GiB |   116.83 B | Vulkan     |  99 |      512 |   1 |          pp4096 |      1221.39 ± 27.03 |
| gpt-oss 120B MXFP4 MoE         |  59.02 GiB |   116.83 B | Vulkan     |  99 |      512 |   1 |           tg128 |         58.40 ± 0.07 |
| gpt-oss 120B MXFP4 MoE         |  59.02 GiB |   116.83 B | Vulkan     |  99 |     2048 |   1 |           pp512 |      1288.15 ± 17.97 |
| gpt-oss 120B MXFP4 MoE         |  59.02 GiB |   116.83 B | Vulkan     |  99 |     2048 |   1 |          pp4096 |       1615.85 ± 0.51 |
| gpt-oss 120B MXFP4 MoE         |  59.02 GiB |   116.83 B | Vulkan     |  99 |     2048 |   1 |           tg128 |         57.94 ± 0.35 |

build: bf63ecadd (12997)
