#!/usr/bin/env bash
# Roda na instância. Sem segredos. Para sozinho aos 110 minutos.
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p ~/resultados-verbos
nvidia-smi | tee ~/resultados-verbos/gpu.txt
# A imagem traz Python 3.10; o uv, gerenciador de pacotes, instala o 3.12 à parte.
python3 -m venv ~/uv; ~/uv/bin/pip install -q uv==0.11.0 || ~/uv/bin/pip install -q uv
~/uv/bin/uv venv -q --python 3.12 ~/v; ~/uv/bin/uv pip install -q --python ~/v/bin/python -r requisitos-gpu.txt
~/v/bin/python -V; ~/uv/bin/uv pip freeze --python ~/v/bin/python > ~/resultados-verbos/versoes.txt; git rev-parse HEAD > ~/resultados-verbos/commit.txt
~/v/bin/python rodar_gpu.py --ensaio > ~/ensaio.txt && rm -f ~/resultados-verbos/*.gz ~/resultados-verbos/*.json
timeout 110m ~/v/bin/python rodar_gpu.py 2>&1 | tee ~/resultados-verbos/execucao.log
(cd ~/resultados-verbos && sha256sum * > SHA256SUMS.txt); tar czf ~/resultados-verbos.tar.gz -C ~ resultados-verbos
