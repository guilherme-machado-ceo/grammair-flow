import { useEffect, useRef, useState } from 'react'
import { compararRelacoes, type Analogia } from './analogia'
import { CASOS, comparar, mensagem, numero, type Caso, type Comparacao, type Peso } from './api'

const A = 'A empresa coleta e armazena dados dos usuários. O controlador deve comunicar ao titular a ocorrência do incidente. A empresa compartilha dados com parceiros. O titular pode pedir a exclusão dos dados.'
const B = 'O hospital coleta e armazena exames dos pacientes. O médico deve comunicar ao paciente a ocorrência do erro. O hospital compartilha exames com laboratórios. O paciente pode pedir a cópia dos exames.'

function Marcas({ titulo, itens }: { titulo: string; itens: Peso[] }) {
  return (
    <div><h3>{titulo}</h3>
      {itens.length ? <ul>{itens.map(i => <li key={i.termo}>{i.termo} <span className="nota">({i.a} e {i.b} vezes)</span></li>)}</ul>
        : <p>Nenhuma palavra se destaca além do acaso neste tamanho de texto.</p>}
    </div>
  )
}

export function Comparar() {
  const [a, setA] = useState(A), [b, setB] = useState(B)
  const [c, setC] = useState<Comparacao | null>(null)
  const [an, setAn] = useState<Analogia | null>(null)
  const [erro, setErro] = useState(''), [ocupado, setOcupado] = useState(false)
  const saida = useRef<HTMLHeadingElement>(null)
  useEffect(() => { if (c) { saida.current?.focus({ preventScroll: true }); saida.current?.scrollIntoView({ block: 'start' }) } }, [c])

  async function enviar() {
    if (ocupado) return
    setOcupado(true); setErro(''); setC(null); setAn(null)
    try {
      const r = await comparar(a, b)
      const analogia = await compararRelacoes(r.dominios.a, r.dominios.b)
      setC(r); setAn(analogia)
    } catch (e) { setErro(mensagem(e)) } finally { setOcupado(false) }
  }
  return (
    <div className="w pagina">
      <h1>Dois textos, os mesmos papéis</h1>
      <p className="lede">Textos de áreas diferentes podem ter a mesma estrutura. A comparação encontra quem ocupa, no segundo texto, o lugar que alguém ocupa no primeiro.</p>
      <form className="entrada" onSubmit={e => { e.preventDefault(); void enviar() }}>
        <div className="duas">
          <label>Primeiro texto<textarea rows={8} maxLength={20000} value={a} onChange={e => setA(e.target.value)} /></label>
          <label>Segundo texto<textarea rows={8} maxLength={20000} value={b} onChange={e => setB(e.target.value)} /></label>
        </div>
        <button className="principal" disabled={!a.trim() || !b.trim()} aria-disabled={ocupado}>{ocupado ? 'Comparando…' : 'Comparar textos'}</button>
        {erro && <p className="erro" role="alert">{erro}</p>}
      </form>
      {c && an && (
        <div className="resultado" aria-live="polite">
          <section className="bloco">
            <h2 ref={saida} tabIndex={-1}>Quem corresponde a quem</h2>
            {an.pares.length ? <>
              <ul className="pares">{an.pares.map(p => (
                <li key={p.a}><b>{p.a}</b><span className="elo">corresponde a</span><b>{p.b}</b>
                  <p>{p.papeis.map(x => `${CASOS[x.caso as Caso]} em "${x.verbo}"`).join('; ')}</p></li>))}</ul>
              {an.equivalencia !== null && <p>Equivalência de papéis: {numero(an.equivalencia * 100, 0)}%. É a terceira das seis relações do HexaSign, motor de analogias da Hubstry.</p>}
            </> : <p>Os dois textos não têm verbos em comum com participantes identificados. Tente textos que descrevam ações parecidas.</p>}
          </section>
          <section className="bloco">
            <h2>Vocabulário, em R</h2>
            <p>Semelhança de {numero(c.r.cosseno * 100, 0)}% entre os vocabulários.{c.r.comuns.length > 0 && <> Em comum: {c.r.comuns.join(', ')}.</>}</p>
            <div className="duas"><Marcas titulo="Marcam o primeiro" itens={c.r.so_a} /><Marcas titulo="Marcam o segundo" itens={c.r.so_b} /></div>
            <p className="nota">Calculado com {c.r.r}.</p>
          </section>
        </div>
      )}
    </div>
  )
}
