import type { Bloco } from './api'

/** Glosa interlinear: o texto em cima, o papel de cada parte embaixo. */
export function Glosa({ frase, ativo, aoEscolher }: { frase: Bloco[]; ativo?: number | null; aoEscolher?: (v: number) => void }) {
  return (
    <p className="glosa">
      {frase.map((b, k) => {
        if (!b.tipo) return <span key={k} className="solto">{b.texto}</span>
        const classe = `${b.tipo} ${b.caso ?? ''} ${ativo != null && !b.verbos.includes(ativo) ? 'apagado' : ''}`
        const rotulo = b.tipo === 'participante' ? b.caso : b.tipo
        const conteudo = <><span className="forma">{b.texto.trimEnd()}</span><span className="rotulo">{rotulo}</span></>
        const clicavel = aoEscolher && b.tipo === 'verbo' && b.verbo !== null
        return (
          <span key={k}>
            {clicavel
              ? <button type="button" className={classe} aria-pressed={ativo === b.verbo} onClick={() => aoEscolher(b.verbo!)}>{conteudo}</button>
              : <span className={classe}>{conteudo}</span>}
            {/\s$/.test(b.texto) ? ' ' : ''}
          </span>
        )
      })}
    </p>
  )
}
