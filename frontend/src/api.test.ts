import { afterEach, describe, expect, it, vi } from 'vitest'
import { analisar, comparar, estatistica } from './api'

const responder = (status: number, corpo: unknown) =>
  vi.stubGlobal('fetch', vi.fn(async () => new Response(JSON.stringify(corpo), { status })))

afterEach(() => vi.unstubAllGlobals())

describe('mensagens de erro da API', () => {
  it('mostra a frase do servidor quando o 422 traz uma explicação', async () => {
    responder(422, { detail: 'Cada texto precisa ter substantivos, verbos ou adjetivos.' })
    await expect(comparar('de para com', 'A empresa coleta dados.')).rejects.toThrow('Cada texto precisa ter substantivos, verbos ou adjetivos.')
  })

  it('não mostra a lista técnica de validação', async () => {
    responder(422, { detail: [{ loc: ['body', 'texto'], msg: 'Value error, o texto precisa ter palavras', type: 'value_error' }] })
    await expect(analisar('123', 'geral')).rejects.toThrow('O texto precisa ter palavras e no máximo 20 mil caracteres.')
  })

  it('mostra o aviso do servidor quando o R falha', async () => {
    responder(503, { detail: 'A estatística em R não respondeu. Tente de novo em instantes.' })
    await expect(estatistica('A empresa coleta dados.')).rejects.toThrow('A estatística em R não respondeu.')
  })

  it('usa a mensagem geral quando a resposta de erro não é JSON', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => new Response('<html>502</html>', { status: 502 })))
    await expect(analisar('A empresa coleta dados.', 'geral')).rejects.toThrow('O servidor não respondeu. Tente de novo em instantes.')
  })

  it('avisa da falta de conexão quando a rede cai', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => { throw new TypeError('Failed to fetch') }))
    await expect(analisar('A empresa coleta dados.', 'geral')).rejects.toThrow('Sem conexão com o servidor.')
  })

  it('devolve o resultado quando a resposta é 200', async () => {
    responder(200, { verbos: [], frases: [], achados: [], paralelismos: [], leitura: null })
    await expect(analisar('A empresa coleta dados.', 'geral')).resolves.toMatchObject({ verbos: [] })
  })
})
