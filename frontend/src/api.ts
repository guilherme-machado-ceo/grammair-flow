const BASE: string = import.meta.env.VITE_API_BASE ?? 'http://localhost:8000'

export type Caso = 'NOM' | 'ACU' | 'DAT' | 'GEN' | 'INS' | 'LOC' | 'ABL'
export const CASOS: Record<Caso, string> = {
  NOM: 'quem faz', ACU: 'o que recebe a ação', DAT: 'a quem, para quem', GEN: 'de quê',
  INS: 'com quê, por qual meio', LOC: 'onde, em quê', ABL: 'de onde',
}

export interface Acepcao { id: string; clave: string; sentido: string; sinais: string[] }
export interface Participante { caso: Caso; prep: string | null; texto: string }
export interface Verbo {
  i: number; forma: string; lema: string; passiva: boolean; modal: string | null; notacao: string
  participantes: Participante[]
  sentidos: {
    base: 'participantes' | 'desempate' | 'clave' | 'geral' | 'ambiguo' | null; escolhido: Acepcao | null
    possiveis: Acepcao[]; sustentadas: Acepcao[]; outros: Acepcao[]
  }
  gurumatrix: { categoria: 'acao' | 'paixao'; campo: string | null; posicao: string }
  uso: { n: number; objeto: number; preposicoes: { prep: string; n: number }[] } | null
}
export interface Bloco { tipo: 'verbo' | 'modal' | 'participante' | null; caso: Caso | null; verbo: number | null; verbos: number[]; texto: string }
export interface Achado { tipo: string; titulo: string; trecho: string; explicacao: string }
export interface Analise {
  leitura: { indice: number; faixa: string; palavras: number; frases: number; palavras_por_frase: number; silabas_por_palavra: number } | null
  frases: Bloco[][]; verbos: Verbo[]; achados: Achado[]
  paralelismos: { comum: string; instancias: { antes: string; depois: string }[] }[]
}
export interface Estatistica {
  riqueza: { TTR: number; CTTR: number; MATTR?: number }; janela: number
  frequentes: { termo: string; n: number }[]
  colocacoes: { par: string; n: number; z: number }[]
  frases: { serie: number[]; minimo: number; mediana: number; maximo: number; desvio: number }
  r: string
}
export interface Peso { termo: string; g2: number; a: number; b: number }
export interface Comparacao {
  r: { cosseno: number; so_a: Peso[]; so_b: Peso[]; comuns: string[]; r: string }
  dominios: { a: unknown; b: unknown }
}
export interface Base { claves: Record<string, string>; verbos: number; ocorrencias: number }

async function ler<T>(r: Response): Promise<T> {
  if (r.ok) return r.json() as Promise<T>
  const corpo = await r.json().catch(() => null) as { detail?: unknown } | null
  // O servidor explica em português só quando "detail" é uma frase; a lista de validação fica fora da tela
  if (typeof corpo?.detail === 'string') throw new Error(corpo.detail)
  if (r.status === 422) throw new Error('O texto precisa ter palavras e no máximo 20 mil caracteres.')
  throw new Error('O servidor não respondeu. Tente de novo em instantes.')
}
async function pedir<T>(rota: string, corpo?: unknown): Promise<T> {
  let r: Response
  try {
    r = await fetch(BASE + rota, corpo === undefined ? undefined : {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(corpo),
    })
  } catch {
    throw new Error('Sem conexão com o servidor. Confira a internet e tente de novo.')
  }
  return ler<T>(r)
}

export const lerBase = () => pedir<Base>('/api/claves')
export const analisar = (texto: string, clave: string) => pedir<Analise>('/api/analisar', { texto, clave })
export const estatistica = (texto: string) => pedir<Estatistica>('/api/estatistica', { texto })
export const comparar = (a: string, b: string) => pedir<Comparacao>('/api/comparar', { a, b })
export const numero = (n: number, casas = 1) => n.toLocaleString('pt-BR', { maximumFractionDigits: casas })
export const mensagem = (e: unknown) => e instanceof Error ? e.message : 'Algo falhou. Tente de novo.'
