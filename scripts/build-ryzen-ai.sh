#!/usr/bin/env bash
# Build llama.cpp tuned for an AMD Ryzen AI APU (Zen 5 CPU + RDNA 3.5 iGPU) with ROCm/HIP.
#
# Usage:
#   ./scripts/build-ryzen-ai.sh [options]
#
# Options:
#   -c, --clean        remove the build dir first
#   -j, --jobs N       parallel build jobs (default: nproc)
#   -B, --build-dir D  build dir (default: build-rocm)
#   -a, --arch GFX     GPU target, e.g. gfx1150 (default: auto-detect)
#       --lto          enable link time optimization for the CPU code
#       --tests        also build tests
#   -h, --help         show this help
#
# Extra args after "--" go to cmake configure, e.g.:
#   ./scripts/build-ryzen-ai.sh -- -DGGML_CUDA_FA_ALL_QUANTS=ON

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"

CLEAN=0
LTO=OFF
TESTS=OFF
JOBS="$(nproc)"
BUILD_DIR="${ROOT_DIR}/build-rocm"
GPU_ARCH=""
EXTRA_ARGS=()

while [ $# -gt 0 ]; do
    case "$1" in
        -c|--clean)     CLEAN=1 ;;
        -j|--jobs)      JOBS="$2"; shift ;;
        -B|--build-dir) BUILD_DIR="$(realpath -m "$2")"; shift ;;
        -a|--arch)      GPU_ARCH="$2"; shift ;;
        --lto)          LTO=ON ;;
        --tests)        TESTS=ON ;;
        -h|--help)      sed -n '2,18p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
        --)             shift; EXTRA_ARGS=("$@"); break ;;
        *) echo "error: unknown argument: $1" >&2; exit 1 ;;
    esac
    shift
done

for tool in cmake hipconfig; do
    if ! command -v "${tool}" &>/dev/null; then
        echo "error: ${tool} not found" >&2
        exit 1
    fi
done

# hipconfig -R gives the real ROCm root (may differ from /opt/rocm on newer layouts)
ROCM_PATH="$(hipconfig -R)"
HIP_CLANG_DIR="$(hipconfig -l)"
export ROCM_PATH
export HIP_PATH="${ROCM_PATH}"
export HIPCXX="${HIP_CLANG_DIR}/clang"

if [ -z "${GPU_ARCH}" ]; then
    if command -v rocm_agent_enumerator &>/dev/null; then
        GPU_ARCH="$(rocm_agent_enumerator | grep -v '^gfx000$' | sort -u | paste -sd ';' -)"
    elif command -v rocminfo &>/dev/null; then
        GPU_ARCH="$(rocminfo | grep -oE '^\s+Name:\s+gfx[0-9a-f]+' | awk '{print $2}' | sort -u | paste -sd ';' -)"
    fi
fi
if [ -z "${GPU_ARCH}" ]; then
    echo "error: no AMD GPU found, pass --arch (e.g. --arch gfx1150)" >&2
    exit 1
fi

# the UI assets are downloaded for release b<commit count>, which does not exist on a branch with local commits,
# so use the release nearest to the last upstream tag instead
if [ -z "${HF_UI_VERSION:-}" ] && TAG="$(git -C "${ROOT_DIR}" describe --tags --abbrev=0 --match 'b[0-9]*' 2>/dev/null)"; then
    HF_UI_VERSION="$("${SCRIPT_DIR}/find-ui-release.sh" "${TAG}" || echo "${TAG}")"
    export HF_UI_VERSION
    echo "UI release: ${HF_UI_VERSION}"
fi

GENERATOR=()
if command -v ninja &>/dev/null; then
    GENERATOR=(-G Ninja)
fi

LAUNCHER=()
if command -v ccache &>/dev/null; then
    LAUNCHER=(-DCMAKE_C_COMPILER_LAUNCHER=ccache -DCMAKE_CXX_COMPILER_LAUNCHER=ccache -DCMAKE_HIP_COMPILER_LAUNCHER=ccache)
fi

echo "ROCm:       ${ROCM_PATH} ($(hipconfig --version))"
echo "GPU target: ${GPU_ARCH}"
echo "CPU:        $(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2 | xargs)"
echo "Build dir:  ${BUILD_DIR}"

if [ "${CLEAN}" -eq 1 ]; then
    rm -rf "${BUILD_DIR}"
fi

# GGML_NATIVE: -march=native, picks up Zen 5 AVX-512 (VNNI, BF16, VBMI) for the CPU backend
# GGML_HIP_NO_VMM=ON is the default and is what the APU needs
# CMAKE_HIP_FLAGS: clang adds the ROCm include dir with -idirafter, so an older distro HIP in /usr/include (libamdhip64-dev) would win
# CMAKE_BUILD_RPATH: libggml-hip.so does not get the ROCm lib dir in its RUNPATH, so it fails to load when ROCm is not in the ld.so paths
cmake -S "${ROOT_DIR}" -B "${BUILD_DIR}" "${GENERATOR[@]}" "${LAUNCHER[@]}" \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_BUILD_RPATH="${ROCM_PATH}/lib" \
    -DCMAKE_HIP_FLAGS="-isystem ${ROCM_PATH}/include" \
    -DGGML_NATIVE=ON \
    -DGGML_LTO="${LTO}" \
    -DGGML_OPENMP=ON \
    -DGGML_HIP=ON \
    -DGGML_HIP_GRAPHS=ON \
    -DGPU_TARGETS="${GPU_ARCH}" \
    -DLLAMA_BUILD_TESTS="${TESTS}" \
    "${EXTRA_ARGS[@]}"

cmake --build "${BUILD_DIR}" --config Release -j "${JOBS}"

cat <<EOF

Build done: ${BUILD_DIR}/bin

Runtime tips for this APU:
  - The iGPU uses shared RAM (GTT), by default only half of it. Raise the limit with the ttm.pages_limit value
    printed by scripts/check-ryzen-ai.sh, then GGML_CUDA_ENABLE_UNIFIED_MEMORY=1 is not needed
  - Offload all layers to the iGPU and use flash attention: -ngl 99 -fa on
  - On gfx1150 (Radeon 890M) neither backend is always faster: generation is within 5%, and which one prompts faster changes with the model and the machine, so also build with scripts/build-ryzen-ai-vulkan.sh and compare
  - ROCm is ahead on prompts for gpt-oss-120b with -ub 2048 -b 2048 (363 vs 339 tok/s at 2.5k tokens) and Llama 3.3 70B (+8%), at about the same generation speed
  - ROCm prompt speed is not monotonic in -ub on MoE models (gpt-oss-120b at 4096 tokens: 290/239/425 tok/s for -ub 512/1024/2048), so measure before changing it
  - Inkling-2-Mini with a DFlash2 draft (e.g. maternion/Inkling-2-Mini-DFlash2-GGUF, Q8_0):
    -md dflash2-model.gguf --spec-type draft-dflash2 --spec-draft-n-max 3
    (generation on the 390: +53% code, +77% math, +8% prose; with the draft ROCm is faster than Vulkan; a draft length of 7 is slower overall)
  - For CPU work use the physical core count: -t $(lscpu -p=CORE | grep -v '^#' | sort -u | wc -l)
  - Compare settings with: ${BUILD_DIR}/bin/llama-bench -m model.gguf -ngl 99 -fa 1 -ub 512,1024,2048 -p 512,4096
EOF
