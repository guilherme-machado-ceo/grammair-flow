import { useEffect, useRef, useState } from 'react'
import { Analise } from './Analise'
import { Comparar } from './Comparar'
import { ComoFunciona, Hubstry } from './Paginas'

const PAGINAS = {
  '': ['Analisar', Analise], comparar: ['Comparar', Comparar],
  'como-funciona': ['Como funciona', ComoFunciona], hubstry: ['Hubstry', Hubstry],
} as const
type Rota = keyof typeof PAGINAS

const ler = (): Rota => {
  const r = location.hash.replace(/^#\/?/, '')
  return r in PAGINAS ? r as Rota : ''
}

export default function App() {
  const [rota, setRota] = useState<Rota>(ler)
  const conteudo = useRef<HTMLElement>(null)
  useEffect(() => {
    // Ao trocar de página, o foco vai para o conteúdo, como em uma página recém-aberta
    const mudar = () => { setRota(ler()); scrollTo(0, 0); conteudo.current?.focus({ preventScroll: true }) }
    addEventListener('hashchange', mudar)
    return () => removeEventListener('hashchange', mudar)
  }, [])
  const [titulo, Pagina] = PAGINAS[rota]
  useEffect(() => { document.title = rota ? `${titulo} | GrammAIr Flow` : 'GrammAIr Flow | Hubstry' }, [rota, titulo])

  return (
    <>
      <a className="pular" href="#conteudo" onClick={e => { e.preventDefault(); conteudo.current?.focus() }}>Ir para o conteúdo</a>
      <header className="topo"><div className="w">
        <a className="produto" href="#/">GrammAIr Flow</a>
        <a className="marca" href="#/hubstry"><img src="/hubstry-wordmark.svg" alt="Hubstry" width="958" height="132" /></a>
        <nav aria-label="Páginas">{(Object.keys(PAGINAS) as Rota[]).map(r => (
          <a key={r} href={`#/${r}`} aria-current={r === rota ? 'page' : undefined}>{PAGINAS[r][0]}</a>))}</nav>
      </div></header>
      <main id="conteudo" ref={conteudo} tabIndex={-1}><Pagina /></main>
      <footer><div className="w">
        <a href="https://hubstry.dev/"><img className="marca-rodape" src="/hubstry-wordmark.svg" alt="Hubstry" width="958" height="132" /></a>
        <img className="selo" src="/nvidia-inception.svg" alt="NVIDIA Inception Program" width="500" height="216" />
        <p>GrammAIr Flow é um projeto da Hubstry. <a href="#/hubstry">Conheça a Hubstry</a></p>
      </div></footer>
    </>
  )
}
