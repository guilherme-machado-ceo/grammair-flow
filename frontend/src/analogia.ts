// Analogia funcional entre dois textos, com o motor do HexaSign.
// Compara papéis em relações: quem faz, em um texto, o que outro faz no outro.
import { mapearV2, validarConfiguracaoV2, validarDominio, type Dominio } from './hexasign'
import { sha256Hex } from './hexasign/adaptadores/sha256-browser'
import configuracao from './hexasign/modalidades.v2.json'

export interface ParAnalogo { a: string; b: string; papeis: { verbo: string; caso: string }[] }
export interface Analogia { pares: ParAnalogo[]; equivalencia: number | null; motivo?: string }

const config = (() => {
  const r = validarConfiguracaoV2(configuracao)
  if (!r.ok) throw new Error('configuração do HexaSign inválida')
  return r.valor
})()

function papeis(d: Dominio, id: string): Set<string> {
  return new Set(d.relacoes.filter(r => r.args.length === 1 && r.args[0].id === id).map(r => r.predicado))
}

export async function compararRelacoes(a: unknown, b: unknown): Promise<Analogia> {
  const fonte = validarDominio(a, config.limites), alvo = validarDominio(b, config.limites)
  if (!fonte.ok || !alvo.ok) return { pares: [], equivalencia: null, motivo: 'vazio' }
  const r = await mapearV2({ fonte: fonte.valor, alvo: alvo.valor, modalidade: 'funcional', config }, sha256Hex)
  const melhor = r.mapeamentos[0] ?? r.melhorCandidatoRejeitado
  if (!melhor) return { pares: [], equivalencia: null, motivo: 'sem_papel_comum' }
  const pares = melhor.mapeamento.pares.map(([x, y]) => {
    const doAlvo = papeis(alvo.valor, y)
    return {
      a: x.replaceAll('_', ' '), b: y.replaceAll('_', ' '),
      papeis: [...papeis(fonte.valor, x)].filter(p => doAlvo.has(p)).map(p => {
        const corte = p.lastIndexOf('-')
        return { verbo: p.slice(0, corte), caso: p.slice(corte + 1).toUpperCase() }
      }),
    }
  }).filter(p => p.papeis.length > 0).sort((x, y) => y.papeis.length - x.papeis.length)
  return { pares, equivalencia: melhor.perfil[2], motivo: pares.length ? undefined : 'sem_papel_comum' }
}
