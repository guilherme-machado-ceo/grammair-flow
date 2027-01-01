import { expect, test } from 'vitest'
import { compararRelacoes } from './analogia'

const dominio = (id: string, relacoes: [string, ...string[]][]) => ({
  id, esquemaAtributos: {},
  entidades: [...new Set(relacoes.flatMap(([, ...n]) => n))].map(n => ({ id: n, atributos: {}, capacidades: [] })),
  predicados: [...new Map(relacoes.map(([p, ...n]) => [p, { nome: p, aridade: n.length, classe: 'comum', simetrico: false }])).values()],
  relacoes: relacoes.map(([predicado, ...n], k) => ({ id: `r${k}`, predicado, args: n.map(x => ({ tipo: 'entidade', id: x })) })),
})

test('quem exerce o mesmo papel corresponde', async () => {
  const a = dominio('a', [['coletar-nom', 'empresa'], ['coletar-acu', 'dado'], ['coletar-nom-acu', 'empresa', 'dado']])
  const b = dominio('b', [['coletar-nom', 'hospital'], ['coletar-acu', 'exame'], ['coletar-nom-acu', 'hospital', 'exame']])
  const r = await compararRelacoes(a, b)
  expect(r.pares.map(p => [p.a, p.b]).sort()).toEqual([['dado', 'exame'], ['empresa', 'hospital']])
  expect(r.equivalencia).toBe(1)
})

test('sem verbo em comum, não inventa correspondência', async () => {
  const r = await compararRelacoes(dominio('a', [['ler-nom', 'aluno']]), dominio('b', [['correr-nom', 'atleta']]))
  expect(r.pares).toEqual([])
})
