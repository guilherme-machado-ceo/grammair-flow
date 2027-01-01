# Rodada na L40S, 01/01/2027

Execução 53141319219 do `gurudev-core-staging` (branch `exp/verbos-l40s-ci`), 33 minutos a US$ 1,18/h.
Uma tentativa anterior, 53140523575, durou 6 minutos e parou na instalação. As duas instâncias foram apagadas.

`estagio1-completo.tsv.gz` não está aqui: fica no artefato da execução, guardado por 90 dias, com a soma em `SHA256SUMS.txt`.
A precisão do relatório não conta os pares parciais. `triagem.tsv.gz` é lista para revisão humana, não entra no produto.

## Triagem do GPT

`prompt-gpt-triagem-verbos-20270101.md` traz 436 pares aceitos pelo leitor de 8B nos seis contextos e 24 controles tirados dos gabaritos, sem aviso ao GPT.
`triagem-gpt-20270101.tsv` é a resposta: 25 iguais, 287 parciais e 148 distintos. Nos controles, nenhum par distinto ou parcial foi aceito como igual.
Nada disso entra no produto sem aprovação do autor.
