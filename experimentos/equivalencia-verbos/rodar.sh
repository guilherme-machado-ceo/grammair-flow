#!/usr/bin/env bash
# Roda na instância com GPU. Sem segredos, sem token.
set -uo pipefail
cd "$(dirname "$0")"
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv || true
python3 -m venv ~/v 2>/dev/null || { sudo apt-get update -qq; sudo apt-get install -y -qq python3-venv; python3 -m venv ~/v; }
~/v/bin/pip install -q -U pip "sentence-transformers>=5,<6" accelerate sentencepiece tiktoken protobuf numpy huggingface_hub
# Amborê-1: runtime compilado do código-fonte, em commit fixo
if [ ! -d ~/atlantico ]; then
  command -v cargo >/dev/null || { curl --proto '=https' -sSf https://sh.rustup.rs | sh -s -- -y --profile minimal >/dev/null 2>&1; . "$HOME/.cargo/env"; }
  command -v cc >/dev/null || sudo apt-get install -y -qq build-essential
  git clone -q https://github.com/altomar-br/atlantico ~/atlantico && git -C ~/atlantico checkout -q 3922fa296384b6ee7f4f36790ceb960cb4f09f57
  (cd ~/atlantico && cargo build -q --release --lib && cp target/release/libatlantico.so .) || echo "ERRO ao compilar o Atlântico"
fi
~/v/bin/python -c "from huggingface_hub import snapshot_download as s; import os; s('altomar-br/ambore-1', local_dir=os.path.expanduser('~/ambore-1'))"
~/v/bin/python rodar.py 2>&1 | tee completo.log | grep -E "^(OK|ERRO|NORMALIZADOR|Traceback)"
echo "=== CPU ==="
CUDA_VISIBLE_DEVICES="" ~/v/bin/python rodar.py --saida cpu.json pititinga-1 me5-small minilm-l12-multi 2>&1 | grep -E "^(OK|ERRO)"
~/v/bin/pip freeze | grep -iE "^(torch|transformers|sentence|numpy)="
~/v/bin/python gerar_tabela.py 8B 2>&1 | tee tabela.log | grep -E "^(ETAPA1|TABELA|AMOSTRA|FIM|Traceback|[A-Za-z]*Error)"
echo "FIM DO EXPERIMENTO"
