# GrammAIr Flow

O GrammAIr Flow lê textos em português a partir do verbo. Para cada verbo, mostra quem age, o que recebe a ação e o que a frase deixou de dizer. É um projeto da [Hubstry](https://hubstry.dev), Deep Tech Operating Venture Builder participante do NVIDIA Inception.

No ar: https://grammair-flow.hubstry.dev

## O que faz

- **Verbos e casos.** Cada verbo vira uma relação, com participantes marcados pelos casos da GuruDev, linguagem de programação em português da Hubstry. Exemplo: `comunicar(NOM: controlador, ACU: incidente, DAT: titular);`.
- **Clave.** O campo do saber escolhido afunila o sentido do verbo, do geral ao particular. O dicionário é um só.
- **Clareza.** Aponta voz passiva sem responsável, regência a conferir, frases longas e siglas sem explicação. Calcula o índice Flesch na adaptação ao português (Martins e colaboradores, 1996).
- **Paralelismo.** O algoritmo PANVIEIRA separa o que se repete do que varia em frases seguidas.
- **Comparação.** O HexaSign, motor de analogias da Hubstry, encontra quem exerce o mesmo papel em dois textos.
- **Estatística em R.** O pacote quanteda mede ritmo das frases, vocabulário, palavras que andam juntas e palavras que marcam cada texto.

## Estrutura

```
backend/
  main.py               API (FastAPI)
  grammair/             verbos, clareza, paralelismo, ponte com o R
  grammair/gurudev/     cópia da GuruMatrix da GuruDev
  grammair/panvieira/   cópia do identificador do PANVIEIRA
  dados/regencia.json   uso de 1.565 verbos, gerado de corpus
  dados/sentidos.json   sentidos por clave e regras de regência (edição manual)
  r/estatistica.R       estatística em R
frontend/src/           interface (React)
frontend/src/hexasign/  cópia do motor do HexaSign
```

Para acrescentar um verbo ou um sentido, edite `backend/dados/sentidos.json`. Nenhum código muda.

## Rodar

```
docker compose up --build
```

Depois, abra http://localhost:8000.

Testes:

```
cd backend && python -m pytest
cd frontend && npm test
```

Os testes de estatística exigem R com `jsonlite`, `quanteda` e `quanteda.textstats`. A variável `RSCRIPT` indica outro executável do R, se preciso.

## Publicação

Cada merge na `main` testa, constrói a imagem e atualiza a função no AWS Lambda, pelo workflow `deploy-aws.yml`.

## Licença

O código próprio está sob a licença MIT. Algumas partes têm termos próprios, listados em [NOTICE.md](NOTICE.md).

Guilherme Gonçalves Machado, Hubstry Deep Tech.
