#!/usr/bin/env bash
# Rebuild the whole Python environment for the video pipeline inside this folder.
# Safe to re-run. Nothing is installed outside the project:
#   .venv/        conda-forge prefix env (python, manim, ffmpeg, spaCy)
#   .conda_pkgs/  conda's package cache
#   .cache/       pip / HuggingFace / fontconfig caches, install logs
#
# Why conda and not a plain venv: this machine is RHEL 7 (glibc 2.17) with no
# sudo, no system ffmpeg and no cairo/pango headers, so pip cannot build
# pycairo/manimpango. conda-forge ships them prebuilt. See LESSONS.md #10, #17.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"

export CONDA_PKGS_DIRS=$PWD/.conda_pkgs
export XDG_CACHE_HOME=$PWD/.cache
export HF_HOME=$PWD/.cache/huggingface
export CONDA_REGISTER_ENVS=false
export CONDA_NOTIFY_OUTDATED_CONDA=false
export PIP_NO_CACHE_DIR=1
mkdir -p .cache

CONDA=${CONDA_EXE:-$(command -v conda || echo "$HOME/miniforge3/bin/conda")}
echo "== conda: $CONDA"

if [ ! -x .venv/bin/python ]; then
  echo "== [1/4] creating conda-forge env (manim, ffmpeg, spaCy)"
  # spaCy comes from conda-forge on purpose: pip would compile it from source here.
  "$CONDA" create -y -q -p ./.venv --override-channels -c conda-forge \
      python=3.11 manim ffmpeg python-dotenv pip spacy
else
  echo "== [1/4] .venv already exists, skipping create"
fi

# The package cache is only needed during install; it is ~1 GB of duplicates.
rm -rf .conda_pkgs

echo "== [2/4] CPU-only PyTorch"
./.venv/bin/pip install --progress-bar off --prefer-binary \
    torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu

echo "== [3/4] Kokoro TTS + cloud TTS client"
./.venv/bin/pip install --progress-bar off --prefer-binary \
    kokoro espeakng-loader soundfile google-genai
# Kokoro's text front end needs this small spaCy model (it would otherwise
# download it on the first TTS run).
./.venv/bin/python -c "import en_core_web_sm" 2>/dev/null || ./.venv/bin/python -m spacy download en_core_web_sm
# Breaks against conda-forge's srsly and Kokoro does not need it (LESSONS #20).
./.venv/bin/pip uninstall -y -q spacy-curated-transformers 2>/dev/null || true

echo "== [4/4] versions"
./.venv/bin/python - <<'EOF'
import numpy, importlib.metadata as md      # numpy before torch (LESSONS #19)
import torch, manim
print("manim", manim.__version__, "| torch", torch.__version__, "| numpy", numpy.__version__)
for p in ("kokoro", "misaki", "spacy", "google-genai"):
    print(p, md.version(p))
EOF
./.venv/bin/ffmpeg -version | head -1
echo "== done. Next: ./.venv/bin/python -m common.preflight"
