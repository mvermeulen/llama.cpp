| model                          |       size |     params | backend    | ngl | n_ubatch |  fa |            test |                  t/s |
| ------------------------------ | ---------: | ---------: | ---------- | --: | -------: | --: | --------------: | -------------------: |
| qwen35 9B Q4_K - Medium        |   5.28 GiB |     8.95 B | ROCm       |  99 |      512 |   1 |           pp512 |      1398.58 ± 12.98 |
| qwen35 9B Q4_K - Medium        |   5.28 GiB |     8.95 B | ROCm       |  99 |      512 |   1 |          pp4096 |       1387.90 ± 2.90 |
| qwen35 9B Q4_K - Medium        |   5.28 GiB |     8.95 B | ROCm       |  99 |      512 |   1 |           tg128 |         39.24 ± 0.23 |
| qwen35 9B Q4_K - Medium        |   5.28 GiB |     8.95 B | ROCm       |  99 |     2048 |   1 |           pp512 |       1403.30 ± 3.56 |
| qwen35 9B Q4_K - Medium        |   5.28 GiB |     8.95 B | ROCm       |  99 |     2048 |   1 |          pp4096 |       1356.12 ± 1.84 |
| qwen35 9B Q4_K - Medium        |   5.28 GiB |     8.95 B | ROCm       |  99 |     2048 |   1 |           tg128 |         39.25 ± 0.01 |
| qwen35 27B Q4_K - Medium       |  15.42 GiB |    27.32 B | ROCm       |  99 |      512 |   1 |           pp512 |        461.83 ± 0.34 |
| qwen35 27B Q4_K - Medium       |  15.42 GiB |    27.32 B | ROCm       |  99 |      512 |   1 |          pp4096 |       343.30 ± 21.66 |
| qwen35 27B Q4_K - Medium       |  15.42 GiB |    27.32 B | ROCm       |  99 |      512 |   1 |           tg128 |         10.94 ± 0.52 |
| qwen35 27B Q4_K - Medium       |  15.42 GiB |    27.32 B | ROCm       |  99 |     2048 |   1 |           pp512 |        457.57 ± 4.02 |
| qwen35 27B Q4_K - Medium       |  15.42 GiB |    27.32 B | ROCm       |  99 |     2048 |   1 |          pp4096 |        435.96 ± 0.55 |
| qwen35 27B Q4_K - Medium       |  15.42 GiB |    27.32 B | ROCm       |  99 |     2048 |   1 |           tg128 |         13.41 ± 0.00 |
| gpt-oss 20B MXFP4 MoE          |  11.27 GiB |    20.91 B | ROCm       |  99 |      512 |   1 |           pp512 |       2194.91 ± 8.62 |
| gpt-oss 20B MXFP4 MoE          |  11.27 GiB |    20.91 B | ROCm       |  99 |      512 |   1 |          pp4096 |       2142.62 ± 1.39 |
| gpt-oss 20B MXFP4 MoE          |  11.27 GiB |    20.91 B | ROCm       |  99 |      512 |   1 |           tg128 |         75.14 ± 0.02 |
| gpt-oss 20B MXFP4 MoE          |  11.27 GiB |    20.91 B | ROCm       |  99 |     2048 |   1 |           pp512 |      2213.28 ± 12.20 |
| gpt-oss 20B MXFP4 MoE          |  11.27 GiB |    20.91 B | ROCm       |  99 |     2048 |   1 |          pp4096 |      2407.36 ± 23.85 |
| gpt-oss 20B MXFP4 MoE          |  11.27 GiB |    20.91 B | ROCm       |  99 |     2048 |   1 |           tg128 |         75.13 ± 0.05 |
| qwen35moe 35B.A3B Q4_K - Medium |  21.10 GiB |    35.51 B | ROCm       |  99 |      512 |   1 |           pp512 |      1823.58 ± 90.56 |
| qwen35moe 35B.A3B Q4_K - Medium |  21.10 GiB |    35.51 B | ROCm       |  99 |      512 |   1 |          pp4096 |       1813.81 ± 1.45 |
| qwen35moe 35B.A3B Q4_K - Medium |  21.10 GiB |    35.51 B | ROCm       |  99 |      512 |   1 |           tg128 |         59.75 ± 0.02 |
| qwen35moe 35B.A3B Q4_K - Medium |  21.10 GiB |    35.51 B | ROCm       |  99 |     2048 |   1 |           pp512 |      1877.30 ± 10.34 |
| qwen35moe 35B.A3B Q4_K - Medium |  21.10 GiB |    35.51 B | ROCm       |  99 |     2048 |   1 |          pp4096 |       1858.32 ± 1.53 |
| qwen35moe 35B.A3B Q4_K - Medium |  21.10 GiB |    35.51 B | ROCm       |  99 |     2048 |   1 |           tg128 |         59.76 ± 0.04 |
| qwen3next 80B.A3B Q4_K - Medium |  45.08 GiB |    79.67 B | ROCm       |  99 |      512 |   1 |           pp512 |     1109.76 ± 108.14 |
| qwen3next 80B.A3B Q4_K - Medium |  45.08 GiB |    79.67 B | ROCm       |  99 |      512 |   1 |          pp4096 |       1139.25 ± 1.45 |
| qwen3next 80B.A3B Q4_K - Medium |  45.08 GiB |    79.67 B | ROCm       |  99 |      512 |   1 |           tg128 |         58.74 ± 0.07 |
| qwen3next 80B.A3B Q4_K - Medium |  45.08 GiB |    79.67 B | ROCm       |  99 |     2048 |   1 |           pp512 |       1168.21 ± 6.50 |
| qwen3next 80B.A3B Q4_K - Medium |  45.08 GiB |    79.67 B | ROCm       |  99 |     2048 |   1 |          pp4096 |      881.52 ± 120.04 |
| qwen3next 80B.A3B Q4_K - Medium |  45.08 GiB |    79.67 B | ROCm       |  99 |     2048 |   1 |           tg128 |         58.76 ± 0.05 |
| gpt-oss 120B MXFP4 MoE         |  59.02 GiB |   116.83 B | ROCm       |  99 |      512 |   1 |           pp512 |     1040.29 ± 224.12 |
| gpt-oss 120B MXFP4 MoE         |  59.02 GiB |   116.83 B | ROCm       |  99 |      512 |   1 |          pp4096 |      1114.06 ± 12.33 |
| gpt-oss 120B MXFP4 MoE         |  59.02 GiB |   116.83 B | ROCm       |  99 |      512 |   1 |           tg128 |         53.04 ± 0.06 |
| gpt-oss 120B MXFP4 MoE         |  59.02 GiB |   116.83 B | ROCm       |  99 |     2048 |   1 |           pp512 |       1161.76 ± 2.78 |
| gpt-oss 120B MXFP4 MoE         |  59.02 GiB |   116.83 B | ROCm       |  99 |     2048 |   1 |          pp4096 |       1371.64 ± 6.81 |
| gpt-oss 120B MXFP4 MoE         |  59.02 GiB |   116.83 B | ROCm       |  99 |     2048 |   1 |           tg128 |         52.96 ± 0.05 |

build: bf63ecadd (12997)
