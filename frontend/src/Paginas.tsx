export function ComoFunciona() {
  return (
    <div className="w pagina texto">
      <h1>Como o GrammAIr Flow lê</h1>
      <p className="lede">Quatro tecnologias trabalham sobre o mesmo texto. Três nasceram na Hubstry, e a quarta é a linguagem R.</p>

      <h2>Verbos e casos, da GuruDev</h2>
      <p>A GuruDev é a linguagem de programação em português criada pela Hubstry. Ela usa casos gramaticais para dizer o papel de cada termo, como fazia o latim. O GrammAIr Flow aplica a mesma ideia a textos: cada verbo vira uma relação, e cada participante recebe um caso.</p>
      <p>O sentido do verbo vem primeiro dos participantes. Em "o médico trata o paciente", o verbo é cuidar, mesmo dentro de uma sentença judicial. Quando a frase não decide, entra a clave, o campo do saber em que o texto se situa. Ela afunila do geral ao particular e aparece como sugestão. Se mais de um sentido ainda couber, o GrammAIr Flow mostra todos.</p>
      <p>O método é heurístico: reconhece participantes por listas de palavras, abertas e ampliáveis.</p>
      <p>A clave e a categoria de Aristóteles formam a posição do verbo na GuruMatrix, a tabela de classificação da GuruDev. Um verbo na voz ativa é ação. Na voz passiva, é paixão, no sentido de sofrer a ação.</p>
      <p>O uso de cada verbo foi extraído de 17.104 ocorrências em textos de jornal, que somam 1.565 verbos.</p>

      <h2>Paralelismo, do PANVIEIRA</h2>
      <p>O PANVIEIRA é um algoritmo abstraído dos sermões de Antônio Vieira. Ele separa o que se repete do que varia em uma sequência de frases. Serve para reconhecer listas de obrigações, cláusulas em série e figuras de estilo.</p>

      <h2>Analogia, do HexaSign</h2>
      <p>O HexaSign é o motor de analogias da Hubstry. Ele compara relações, e não palavras. Na página Comparar, ele roda no seu navegador e procura quem exerce o mesmo papel em dois textos.</p>

      <h2>Estatística, em R</h2>
      <p>O R é uma linguagem de programação criada para a estatística. Aqui ele mede o ritmo das frases, a variedade do vocabulário e as palavras que andam juntas. Na comparação, separa as palavras que marcam cada texto das que aparecem por acaso. O pacote usado é o quanteda, feito para análise de textos.</p>

      <h2>Índice de leitura</h2>
      <p>O índice Flesch estima a facilidade de leitura pelo tamanho das frases e das palavras. A versão usada é a adaptação ao português, publicada por Martins e colaboradores em 1996. Quanto maior o número, mais fácil o texto.</p>

      <h2>Fontes</h2>
      <ul>
        <li><a href="https://github.com/UniversalDependencies/UD_Portuguese-Porttinari">Porttinari-base</a>, de Duran, Lopes, Nunes e Pardo (Universidade de São Paulo), sob licença CC BY 4.0. Dele vêm as contagens de uso dos verbos.</li>
        <li><a href="https://spacy.io/models/pt">spaCy</a>, biblioteca que faz a análise sintática em português.</li>
        <li><a href="https://quanteda.io/">quanteda</a>, pacote de análise de textos em R.</li>
        <li><a href="https://github.com/guilherme-machado-ceo/grammair-flow">Código do GrammAIr Flow</a>, no GitHub.</li>
      </ul>
    </div>
  )
}

const PROJETOS: [string, string, string][] = [
  ['GuruDev', 'https://github.com/Hubstry-DeepTech/gurudev-core', 'Linguagem de programação de propósito geral, em português.'],
  ['PANVIEIRA', 'https://panvieira.hubstry.dev/', 'Inteligência documental a partir do paralelismo de Vieira.'],
  ['HexaSign', 'https://github.com/guilherme-machado-ceo/hubstry-hexasign-lab', 'Motor de analogias baseado em seis relações de significância.'],
  ['Lexiograph', 'https://lexiograph.hubstry.dev/', 'Mapa das normas do direito digital brasileiro.'],
  ['Alexandria', 'https://alexandria.hubstry.dev/', 'Linguagens, ferramentas e bancos de dados comparados, com fontes.'],
  ['Nautam', 'https://nautam-iot.hubstry.dev/', 'Protocolo de Internet das Coisas.'],
  ['HMAL', 'https://hmal.hubstry.dev/', 'Pesquisa em monitoramento acústico marinho.'],
  ['TQC', 'https://tqc.hubstry.dev/', 'Teoria da composição de quantizadores, com calculadora.'],
  ['Full Stack Advocate', 'https://fullstack-advocate.hubstry.dev/', 'Consultoria para quem decide sobre tecnologia.'],
]

export function Hubstry() {
  return (
    <>
      <section className="abertura"><div className="w">
        <img className="marca-grande" src="/hubstry-wordmark.svg" alt="Hubstry" width="958" height="132" />
        <h1>Deep Tech Operating Venture Builder</h1>
        <p className="lede">A Hubstry faz pesquisa científica de fronteira e desenvolve tecnologia proprietária. Com essa base, constrói e opera um ecossistema de startups e parcerias.</p>
      </div></section>
      <div className="w pagina texto">
        <h2>Onde o GrammAIr Flow se encaixa</h2>
        <p>A linguagem atravessa o trabalho da Hubstry. A GuruDev leva a gramática para o código. O PANVIEIRA leva a retórica para o algoritmo. O HexaSign formaliza a analogia. O GrammAIr Flow reúne as três em uma ferramenta que qualquer pessoa pode usar no navegador.</p>

        <h2>O ecossistema</h2>
        <dl className="projetos">{PROJETOS.map(([n, url, d]) => <div key={n}><dt><a href={url}>{n}</a></dt><dd>{d}</dd></div>)}</dl>

        <h2>Programas e associações</h2>
        <div className="inception">
          <img src="/nvidia-inception.svg" alt="NVIDIA Inception Program" width="500" height="216" />
          <p>A Hubstry participa do NVIDIA Inception, o programa da NVIDIA para startups.</p>
        </div>
        <p>Também participa do Google for Startups Cloud Program, do AWS Activate, do Claude for Startups, da Anthropic, e do Sebrae Startups. Em 2027, está no The Next Gen Builder, da ALAS (Latin American Startups Alliance, aliança latino-americana de startups).</p>
        <p>É associada à ABES (Associação Brasileira das Empresas de Software) e à Assespro-RJ, entidade das empresas de tecnologia da informação.</p>

        <h2>Fundador</h2>
        <p>Guilherme Gonçalves Machado, fundador e CEO (Chief Executive Officer, diretor executivo). <a href="https://www.linkedin.com/in/guilhermegoncalvesmachado/">Perfil no LinkedIn</a></p>

        <h2>Contato</h2>
        <p><a href="mailto:guilhermemachado.ceo@hubstry.dev">guilhermemachado.ceo@hubstry.dev</a><br /><a href="https://hubstry.dev/">hubstry.dev</a></p>
      </div>
    </>
  )
}
