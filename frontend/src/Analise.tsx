import { useEffect, useRef, useState } from 'react'
import { analisar, CASOS, estatistica, lerBase, mensagem, numero, type Acepcao, type Analise as Resultado, type Base, type Bloco, type Caso, type Estatistica, type Verbo } from './api'
import { Glosa } from './Glosa'

const EXEMPLOS: Record<string, { clave: string; texto: string }> = {
  'Política de privacidade': {
    clave: 'ciencia.direito',
    texto: 'A empresa coleta e armazena seu nome, seu e-mail e sua localização. Seus dados poderão ser compartilhados com parceiros comerciais. Você pode pedir a exclusão dos dados a qualquer momento, e o pedido será analisado em até quinze dias. Em caso de incidente, o controlador deve comunicar à ANPD a ocorrência. A aceitação destes termos implica na autorização do tratamento.',
  },
  'Sermão de Vieira': {
    clave: 'tradicao_espiritual',
    texto: 'Os espinhos são os corações embaraçados com cuidados, com riquezas, com delícias. As pedras são os corações duros e obstinados. Os caminhos são os corações inquietos e perturbados com a passagem e tropel das coisas do mundo.',
  },
}
const ABERTURA: Bloco[] = [
  { tipo: 'participante', caso: 'NOM', verbo: 0, verbos: [0], texto: 'O controlador ' },
  { tipo: 'modal', caso: null, verbo: 0, verbos: [0], texto: 'deve ' },
  { tipo: 'verbo', caso: null, verbo: 0, verbos: [0], texto: 'comunicar ' },
  { tipo: 'participante', caso: 'DAT', verbo: 0, verbos: [0], texto: 'ao titular ' },
  { tipo: 'participante', caso: 'ACU', verbo: 0, verbos: [0], texto: 'o incidente' },
  { tipo: null, caso: null, verbo: null, verbos: [], texto: '.' },
]

function rotuloDoSentido({ base, escolhido }: Verbo['sentidos']) {
  const sinais = escolhido?.sinais.join(' e ')
  switch (base) {
    case 'participantes': return `Sentido indicado por ${sinais}`
    case 'desempate': return 'A frase permite mais de um sentido; a clave prefere este'
    case 'clave': return 'Sentido sugerido pela clave'
    case 'geral': return 'Sentido geral'
    default: return 'Mais de um sentido possível'
  }
}

function Acepcoes({ lista, claves }: { lista: Acepcao[]; claves: Record<string, string> }) {
  return <ul>{lista.map(a => <li key={a.id}>{claves[a.clave]}: {a.sentido}</li>)}</ul>
}

function Sentido({ v, claves }: { v: Verbo; claves: Record<string, string> }) {
  const s = v.sentidos
  if (!s.base) return null
  const rotulo = rotuloDoSentido(s)
  return (
    <div>
      <p className="nota"><b>{rotulo[0].toUpperCase() + rotulo.slice(1)}</b></p>
      {s.escolhido && <p>{claves[s.escolhido.clave]}: {s.escolhido.sentido}.</p>}
      {s.possiveis.length > 0 && <Acepcoes lista={s.possiveis} claves={claves} />}
      {s.sustentadas.length > 0 && <>
        <p className="nota"><b>A frase também sustenta</b></p>
        <Acepcoes lista={s.sustentadas} claves={claves} />
      </>}
    </div>
  )
}

function FichaVerbo({ v, claves }: { v: Verbo; claves: Record<string, string> }) {
  const u = v.uso
  return (
    <article className="ficha" aria-live="polite">
      <h3>{v.modal ? `${v.modal} ${v.lema}` : v.lema}</h3>
      <Sentido v={v} claves={claves} />
      {v.participantes.length > 0
        ? <dl className="papeis">{v.participantes.map((p, k) => (
            <div key={k} className={p.caso}><dt>{CASOS[p.caso]}</dt><dd>{p.texto}</dd></div>))}</dl>
        : <p>A frase não traz participantes ligados a este verbo.</p>}
      <code>{v.notacao}</code>
      <p className="nota">Categoria de Aristóteles: {v.gurumatrix.categoria === 'acao' ? 'ação' : 'paixão, isto é, sofrer a ação'}. Na GuruDev: {v.gurumatrix.posicao}.</p>
      {u && (
        <p className="nota">Em textos de jornal, aparece com objeto em {u.objeto} de {u.n} usos
          {u.preposicoes.length > 0 && <>; com {u.preposicoes.map(p => `"${p.prep}"`).join(', ')}</>}.</p>
      )}
      {v.sentidos.outros.length > 0 && (
        <details><summary>Outros sentidos do dicionário</summary>
          <Acepcoes lista={v.sentidos.outros} claves={claves} />
        </details>
      )}
    </article>
  )
}

function Ritmo({ e }: { e: Estatistica }) {
  const todas = e.frases.serie, serie = todas.slice(0, 80), topo = Math.max(30, ...serie)
  const longas = serie.filter(n => n > 25).length
  return (
    <figure className="ritmo">
      <div className="barras" role="img" aria-label={`Palavras por frase, de ${e.frases.minimo} a ${e.frases.maximo}`}>
        {serie.map((n, k) => <span key={k} className={n > 25 ? 'longa' : ''} style={{ height: `${n / topo * 100}%` }} title={`Frase ${k + 1}: ${n} palavras`} />)}
      </div>
      <figcaption>Cada barra é uma frase; a altura é o número de palavras. Mediana de {numero(e.frases.mediana)}.{' '}
        {longas === 0 ? 'Nenhuma frase passa de 25 palavras.' : longas === 1 ? 'Em laranja, a única que passa de 25 palavras.' : `Em laranja, as ${longas} que passam de 25 palavras.`}
        {todas.length > serie.length && ` O gráfico mostra as ${serie.length} primeiras das ${todas.length} frases.`}</figcaption>
    </figure>
  )
}

function PainelR({ e, erro }: { e: Estatistica | null; erro: string }) {
  return (
    <section className="bloco">
      <h2>Estatística do texto, em R</h2>
      {erro && <p className="erro" role="alert">{erro}</p>}
      {!e && !erro && <p className="espera" role="status">O R está calculando…</p>}
      {e && (
        <div className="duas">
          <Ritmo e={e} />
          <div>
            <h3>Palavras que mais pesam</h3>
            {e.frequentes.length > 0
              ? <ol className="freq">{e.frequentes.slice(0, 8).map(f => (
                  <li key={f.termo}><span>{f.termo}</span><i style={{ width: `${f.n / e.frequentes[0].n * 100}%` }} /><b>{f.n}</b></li>))}</ol>
              : <p>O texto não tem substantivos, verbos ou adjetivos para contar.</p>}
            {e.colocacoes.length > 0 && <p><b>Andam juntas:</b> {e.colocacoes.map(c => `${c.par} (${c.n})`).join(', ')}.</p>}
            <p><b>Variedade de vocabulário:</b> {numero((e.riqueza.MATTR ?? e.riqueza.TTR) * 100, 0)}% de palavras diferentes
              {e.riqueza.MATTR ? ` a cada ${e.janela} palavras, em média` : ''}.</p>
            <p className="nota">Calculado com {e.r}.</p>
          </div>
        </div>
      )}
    </section>
  )
}

export function Analise() {
  const [base, setBase] = useState<Base | null>(null)
  const [texto, setTexto] = useState(EXEMPLOS['Política de privacidade'].texto)
  const [clave, setClave] = useState('ciencia.direito')
  const [r, setR] = useState<Resultado | null>(null)
  const [est, setEst] = useState<Estatistica | null>(null)
  const [erro, setErro] = useState('')
  const [erroR, setErroR] = useState('')
  const [ocupado, setOcupado] = useState(false)
  const [ativo, setAtivo] = useState<number | null>(null)
  const pedido = useRef(0)
  const saida = useRef<HTMLHeadingElement>(null)

  useEffect(() => { lerBase().then(setBase).catch(() => undefined) }, [])
  // Quando o resultado chega, o foco vai para o título dele: quem usa teclado ou leitor de tela continua dali
  useEffect(() => { if (r) { saida.current?.focus({ preventScroll: true }); saida.current?.scrollIntoView({ block: 'start' }) } }, [r])
  const claves = base?.claves ?? { geral: 'Geral', 'ciencia.direito': 'Ciência: direito', tradicao_espiritual: 'Tradição espiritual' }

  async function enviar() {
    if (ocupado) return
    const meu = ++pedido.current
    setOcupado(true); setErro(''); setErroR(''); setR(null); setEst(null); setAtivo(null)
    try {
      const a = await analisar(texto, clave)
      if (meu !== pedido.current) return
      setR(a); setAtivo(a.verbos.length ? 0 : null)
      estatistica(texto).then(e => { if (meu === pedido.current) setEst(e) })
        .catch(e => { if (meu === pedido.current) setErroR(mensagem(e)) })
    } catch (e) {
      if (meu === pedido.current) setErro(mensagem(e))
    } finally {
      if (meu === pedido.current) setOcupado(false)
    }
  }

  const usados = r ? [...new Set(r.verbos.flatMap(v => v.participantes.map(p => p.caso)))] : []
  return (
    <>
      <section className="abertura"><div className="w">
        <h1>Quem faz o quê, verbo por verbo</h1>
        <p className="lede">O GrammAIr Flow lê um texto em português pelo verbo. Mostra quem age, o que recebe a ação e o que a frase deixou de dizer.</p>
        <Glosa frase={ABERTURA} />
      </div></section>

      <section className="w bloco">
        <form className="entrada" onSubmit={e => { e.preventDefault(); void enviar() }}>
          <label htmlFor="texto">Seu texto</label>
          <textarea id="texto" rows={8} maxLength={20000} value={texto} onChange={e => setTexto(e.target.value)} />
          <p className="exemplos">Exemplos:{' '}
            {Object.entries(EXEMPLOS).map(([n, x]) => (
              <button key={n} type="button" className="link" onClick={() => { setTexto(x.texto); setClave(x.clave) }}>{n}</button>))}
          </p>
          <div className="linha">
            <label>Campo do saber (clave)
              <select value={clave} onChange={e => setClave(e.target.value)}>
                {Object.entries(claves).map(([k, n]) => <option key={k} value={k}>{n}</option>)}
              </select>
            </label>
            <button className="principal" disabled={!texto.trim()} aria-disabled={ocupado}>{ocupado ? 'Analisando…' : 'Analisar texto'}</button>
          </div>
          <p className="nota">O sentido do verbo vem primeiro de quem participa da frase. A clave ordena os sentidos que cabem. O texto não é guardado.</p>
          {erro && <p className="erro" role="alert">{erro}</p>}
        </form>
      </section>

      {r && (
        <div className="w resultado">
          <section className="bloco">
            <h2 ref={saida} tabIndex={-1}>O texto pelos verbos</h2>
            <p>Toque em um verbo para ver quem participa dele.</p>
            <ul className="legenda">{(Object.keys(CASOS) as Caso[]).filter(c => usados.includes(c)).map(c => <li key={c} className={c}><b>{c}</b> {CASOS[c]}</li>)}</ul>
            <div className="leitor">
              <div>{r.frases.map((f, k) => <Glosa key={k} frase={f} ativo={ativo} aoEscolher={setAtivo} />)}</div>
              {ativo !== null && <FichaVerbo v={r.verbos[ativo]} claves={claves} />}
            </div>
          </section>

          <section className="bloco">
            <h2>{r.achados.length ? 'O que vale rever' : 'Nada a rever nos critérios de clareza'}</h2>
            {r.leitura && <p>Leitura <b>{r.leitura.faixa}</b>, com índice {numero(r.leitura.indice)}. São {r.leitura.palavras} palavras em {r.leitura.frases} {r.leitura.frases === 1 ? 'frase' : 'frases'}.</p>}
            <ul className="achados">{r.achados.map((a, k) => (
              <li key={k} className={a.tipo}><h3>{a.titulo}</h3><q>{a.trecho}</q><p>{a.explicacao}</p></li>))}</ul>
          </section>

          {r.paralelismos.length > 0 && (
            <section className="bloco">
              <h2>A mesma forma, repetida</h2>
              <p>O algoritmo PANVIEIRA, que a Hubstry abstraiu dos sermões de Antônio Vieira, acha o trecho fixo e o que muda em volta dele.</p>
              {r.paralelismos.map((p, k) => (
                <div key={k} className="paralelo" tabIndex={0} role="region" aria-label={`Paralelismo: ${p.comum}`}><table><tbody>{p.instancias.map((i, j) => (
                  <tr key={j}><td>{i.antes}</td><th scope="row">{p.comum}</th><td>{i.depois}</td></tr>))}</tbody></table></div>))}
            </section>
          )}
          <PainelR e={est} erro={erroR} />
        </div>
      )}
    </>
  )
}
