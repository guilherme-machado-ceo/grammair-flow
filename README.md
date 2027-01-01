# GrammAIr Flow

O GrammAIr Flow lê textos em português a partir do verbo. Para cada verbo, mostra quem age, o que recebe a ação e o que a frase deixou de dizer. É um projeto da [Hubstry](https://hubstry.dev), Deep Tech Operating Venture Builder participante do NVIDIA Inception.

No ar: https://grammair-flow.hubstry.dev

## O que faz

- **Verbos e casos.** Cada verbo vira uma relação, com participantes marcados pelos casos da GuruDev, linguagem de programação em português da Hubstry. Exemplo: `comunicar(NOM: controlador, ACU: incidente, DAT: titular);`.
- **Sentido do verbo.** Os participantes da frase indicam o sentido. Quando não bastam, a clave, isto é, o campo do saber, sugere um, do geral ao particular. Se mais de um couber, a ambiguidade é declarada.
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

Para acrescentar um verbo ou um sentido, edite `backend/dados/sentidos.json`. Nenhum código muda. Cada acepção tem identificador, clave, descrição e, se houver, `sinais`: os participantes, pelo lema, que apontam para ela.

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

Prova cega: `backend/tests/prova_cega.json` traz 120 frases com a resposta esperada, escritas antes de o motor ser executado. O gabarito não muda para combinar com o motor; o que estiver errado nele vai para relatório.

```
cd backend && python scripts/prova_cega.py --erros
```

## Publicação

Cada merge na `main` testa, constrói a imagem e atualiza a função no AWS Lambda, pelo workflow `deploy-aws.yml`.

## Limites conhecidos

- **Sentido do verbo.** O método é heurístico: reconhece participantes por listas de lemas, sem compreensão semântica plena.
- **Complemento ligado ao nome vizinho.** Em "o controlador fornece os dados ao operador", o analisador sintático prende "ao operador" ao substantivo anterior, e não ao verbo, e o participante se perde. No corpus Porttinari, essa ligação ao nome está certa na maioria dos casos, e por isso não há regra geral que a desfaça sem piorar outras frases.
- **Pronomes presos ao verbo.** Em "exige-se", o "se" é reconhecido. Em "enviá-lo" e "disse-lhe", o pronome ainda não entra como participante.
- **Regência.** Só há aviso para os verbos que têm regra em `sentidos.json`. "Fomos no cinema" e "agradou o cliente" passam sem aviso.
- **Caixa alta.** Um trecho com três ou mais palavras seguidas em maiúsculas é lido em minúsculas, e os nomes próprios dele perdem a marca de nome próprio.
- **Outro idioma.** Texto em outra língua é aceito e analisado como se fosse português, sem aviso.
- **Publicação.** O workflow testa uma imagem e reconstrói outra ao publicar. A evolução prevista é promover a mesma imagem, identificada por *digest*, a impressão digital do arquivo.
- **Licença do PANVIEIRA.** O texto copiado será atualizado quando o repositório de origem harmonizar as cláusulas de uso comercial.

## Licença

A partir da versão 2.0.0, vale a [Licença GrammAIr Flow 1.0](LICENSE). O código é aberto à consulta (*source-available*), sem ser de código aberto (*open source*). Estudo, ensino, pesquisa acadêmica e projeto pessoal sem fim comercial são livres. O uso comercial depende de contrato: guilhermemachado.ceo@hubstry.dev.

O material publicado antes dessa licença segue sob a [MIT](LICENSE-MIT). Algumas partes têm termos próprios, listados em [NOTICE.md](NOTICE.md).

Guilherme Gonçalves Machado, Hubstry Deep Tech.
