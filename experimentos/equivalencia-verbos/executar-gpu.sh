#!/usr/bin/env bash
# Roda na instância. Sem segredos. Para sozinho aos 110 minutos.
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p ~/resultados-verbos
nvidia-smi | tee ~/resultados-verbos/gpu.txt
python3 -m venv ~/v; ~/v/bin/pip install -q -U pip; ~/v/bin/pip install -q -r requisitos-gpu.txt
~/v/bin/pip freeze > ~/resultados-verbos/versoes.txt; git rev-parse HEAD > ~/resultados-verbos/commit.txt
~/v/bin/python rodar_gpu.py --ensaio > ~/ensaio.txt && rm -f ~/resultados-verbos/*.gz ~/resultados-verbos/*.json
timeout 110m ~/v/bin/python rodar_gpu.py 2>&1 | tee ~/resultados-verbos/execucao.log
(cd ~/resultados-verbos && sha256sum * > SHA256SUMS.txt); tar czf ~/resultados-verbos.tar.gz -C ~ resultados-verbos
