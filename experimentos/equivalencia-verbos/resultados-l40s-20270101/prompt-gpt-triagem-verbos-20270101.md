# Triagem de verbos equivalentes do GrammAIr Flow

Você é revisor linguístico de português brasileiro. Classifique os 460 pares de verbos do fim deste arquivo e entregue o resultado em um único arquivo para download.

## Contexto

O GrammAIr Flow é um analisador de clareza de textos. Ele precisa saber quando dois verbos podem contar como o mesmo papel na frase, como em "coletar dados" e "recolher dados". Um modelo de linguagem sugeriu os pares abaixo, e ele erra. Não presuma que um par está certo por estar na lista.

## Como classificar

Julgue cada par com os objetos listados na linha, e não com os verbos isolados. Use o teste da troca: numa frase informativa, trocar um verbo pelo outro mantém quem faz, o que é feito e o resultado?

- `igual`: a troca mantém o sentido em todos os objetos listados, nos dois sentidos. Diferença de registro ou de ênfase é aceitável.
- `parcial`: a troca vale só em alguns objetos, ou um verbo é mais amplo que o outro.
- `distinto`: a troca muda a ação, o resultado, a direção (dar e receber), a fase (procurar e encontrar) ou o efeito jurídico.

Na dúvida entre duas classes, escolha a mais restritiva. Aceitar um par errado é pior que recusar um certo. Se um objeto não combinar com um dos verbos, ignore esse objeto e diga isso no motivo.

Marque `juridico` como `sim` quando pelo menos um dos verbos tiver sentido técnico no direito ou em contratos que o outro não tenha, mesmo que na linguagem comum sejam iguais. Exemplo: citar e chamar.

## O que entregar

Um arquivo `triagem-gpt-20270101.tsv`, em UTF-8, separado por tabulação, com este cabeçalho:

`id	a	b	decisao	objetos_validos	juridico	motivo`

- `id`, `a` e `b`: copie exatamente como estão aqui.
- `decisao`: `igual`, `parcial` ou `distinto`.
- `objetos_validos`: em `parcial`, os objetos em que a troca vale, separados por ponto e vírgula. Nos demais casos, `-`.
- `juridico`: `sim` ou `nao`.
- `motivo`: até 12 palavras, específico do par.

## Regras

1. Leia e julgue cada linha você mesmo. Não use script, lista de sinônimos ou regra automática para decidir. Código serve só para montar e conferir o arquivo.
2. Entregue as 460 linhas, na mesma ordem, sem pular, juntar ou acrescentar pares.
3. Se não couber de uma vez, trabalhe em blocos de 100 e junte tudo no arquivo final.
4. Antes de entregar, confira: 460 linhas, ids de 001 a 460, sem repetição, e só os valores permitidos.
5. Na resposta, escreva apenas o total de cada classe, o total de jurídicos e até 10 pares que deixaram dúvida.

## Pares

`id	a	b	objetos`

```
001	manter	preservar	a atuação; a estabilidade; a vida; a base; a imagem; a estrutura
002	limitar	restringir	a imigração; a construção; o crescimento; o autofinanciamento; o desenvolvimento; a vida
003	abraçar	assumir	a liderança; o cargo; a mudança; a responsabilidade; a herança; a dor
004	apresentar	trazer	a candidatura; a denúncia; a avaliação; a análise; a delação; os resultados
005	conceder	conferir	a liberdade; o prêmio; a prerrogativa; os benefícios; as curiosidades; a gravação
006	gerar	responder	os questionamentos
007	prestar	servir	os canapés; as receitas; a contribuição; a comida; a atenção; os esclarecimentos
008	comandar	liderar	as intenções; a festa; as entidades; a empresa; a ação; a lista
009	congregar	reunir	os negócios; as características; o punhado; as ações; as centenas; as economias
010	eliminar	tirar	a agressividade; as tarifas; a potência; a seleção; a família; o elemento
011	apontar	destacar	os erros; as acusações; a acusação; a diversidade; a fratura; a decisão
012	demonstrar	expressar	a surpresa; a contrariedade; a preocupação; a posição; as limitações; a capacidade
013	combater	enfrentar	a ameaça; o fogo; a corrupção; a era; as dificuldades; os problemas
014	tornar	transformar	a compulsão; a colheita; a cidade; a composição; a escola; a obra
015	carregar	trazer	a delação; a análise; a avaliação; a experiência; a imagem; a bomba
016	causar	desencadear	a aversão; as migrações; a comoção; o aumento; o sofrimento; a mudança
017	analisar	considerar	a indústria; a distância; a era; o pedido; as cobranças; a questão
018	bloquear	impedir	a extradição; a renovação; a entrada; a sessão; a estrada; os milhões
019	dar	entregar	a cadeira; as canções; o início; a produção; a conta; a vontade
020	achar	alcançar	a posição; a iniciativa; a função; a meta; a dimensão; a avaliação
021	estimular	incentivar	a exportação; a participação; as universidades; a guerra; o esquema; o debate
022	adquirir	comprar	o frigorífico; o selo; a casa; a invenção; a musculatura; a estratégia
023	divulgar	mostrar	a carta; o trabalho; a ciência; a nota; o desconforto; a relação
024	achar	descobrir	o monte; a avaliação; a iniciativa; a função; a coisa; o destino
025	levantar	trazer	a avaliação; a análise; as inconsistências; a delação; o debate; a espada
026	conhecer	saber	a identidade; os planos; a exposição; a cidade; o destino; o fim
027	autorizar	conceder	o espanhol; a mineração; a liberdade; o prêmio; a realização; os benefícios
028	chamar	citar	a equipe; a cambada; a vizinha; os nomes; a necessidade; a atenção
029	despertar	gerar	as críticas; a concorrência; a precaução; a cautela; a ansiedade; a renda
030	mostrar	revelar	a motivação; o desconforto; o trabalho; a natureza; a estrutura; a relação
031	acompanhar	seguir	os padrões; o dinheiro; a caravana; a cartilha; a divulgação; a diversão
032	quebrar	romper	as janelas; o isolamento; o centro; o pacto; o bico; a sina
033	mostrar	representar	a ameaça; o desconforto; a encarnação; o trabalho; o voto; a relação
034	arrecadar	obter	a vitória; a classificação; a propina; os bilhões; os milhões; a resposta
035	derrubar	quebrar	as janelas; o bico; o centro; o presidente; a conquista; o governo
036	criar	produzir	a cerveja; a bomba; os espaços; a comédia; as coisas; as chances
037	exibir	expor	os nomes; a marca; a profundidade; a comida; a fragilidade; os detalhes
038	associar	envolver	o nível; o pão; a dupla; a carne; a ilegalidade; a história
039	enxergar	ver	a nota; a mulher; a ligação; a catedral; o rosto; a coisa
040	perceber	reconhecer	a declaração; a agressão; a independência; a aproximação; a movimentação; a história
041	alegar	citar	os dores; o risco; a cambada; o envolvimento; a necessidade; os nomes
042	destacar	exibir	a profundidade; as acusações; a diversidade; os nomes; a acusação; os detalhes
043	destacar	revelar	as acusações; a estrutura; a motivação; a natureza; a diversidade; a acusação
044	construir	formar	a imagem; a associação; a máquina; os profissionais; o quilômetro; o governo
045	comandar	dominar	as paradas; a ação; a festa; a agenda; a tecnologia; a empresa
046	conceder	oferecer	a liberdade; a igualdade; os benefícios; a ilustração; o prêmio; a infinidade
047	encontrar	procurar	a ajuda; o espaço; a alegria; o montante; o diretor; a assessoria
048	observar	verificar	a igualdade; a melhora; a mãe; as tendências; a veracidade; a evolução
049	demonstrar	dizer	a contrariedade; a preocupação; a metade; a qualidade; a capacidade; a verdade
050	demonstrar	representar	a ameaça; a preocupação; a contrariedade; a encarnação; o voto; a capacidade
051	manter	segurar	a base; a atuação; a estabilidade; o resultado; a arma; a camisa
052	atribuir	conceder	a liberdade; o prêmio; os benefícios; a aparição; a culpa; a parte
053	buscar	tentar	a estabilidade; a classificação; a inspiração; a afirmação; a vaga; as possibilidades
054	substituir	trocar	o carro; a corte; as caixinhas; o astro; os passes; o contato
055	buscar	descobrir	o monte; a estabilidade; a inspiração; a afirmação; o destino; a coisa
056	mudar	trocar	o esquema; a corte; os hábitos; o carro; os passes; a humanidade
057	exigir	solicitar	a perícia; as mudanças; as abordagens; a inserção; a comprovação; as entregas
058	instalar	pôr	as atrações; a ciência; a mina; as placas; o aparelho; o aparato
059	encontrar	verificar	a melhora; a alegria; o montante; o espaço; a evolução; a veracidade
060	começar	iniciar	a internacionalização; a coluna; a importação; a campanha; a troca; a agenda
061	lançar	publicar	a marcha; a lista; a música; as traduções; a autobiografia; a reportagem
062	consultar	visitar	o museu; o centro; a programação; o mercado; as agências; o comando
063	isentar	anistiar	o contribuinte
064	aguardar	aguentar	a eleição; a aprovação; a vez; a gritaria; as pressões; o km
065	buscar	procurar	o diretor; a ajuda; a estabilidade; a inspiração; a afirmação; a assessoria
066	atender	cumprir	as promessas; as regras; os direitos; o dever; a demanda; o público
067	obter	pegar	o ônibus; a vitória; a bola; a classificação; o fogo; a resposta
068	indicar	representar	a ameaça; as dificuldades; a emissão; a encarnação; a capacidade; o voto
069	dar	dizer	a qualidade; a metade; o início; a conta; a verdade; a vontade
070	comprovar	demonstrar	o ganho; a capacidade; o aumento; a preocupação; a contrariedade; as afirmações
071	ajudar	favorecer	as candidaturas; a formação; a disseminação; o avanço; o cliente; o depoente
072	alterar	substituir	as caixinhas; o contato; o astro; a concentração; a lei; a relação
073	estabelecer	montar	a redução; a comissão; o time; a expectativa; a obrigatoriedade; a formação
074	preservar	proteger	as casas; a vida; a casa; a imagem; a estrutura; a população
075	declarar	dizer	a independência; a ilegalidade; a metade; a qualidade; a guerra; a verdade
076	rever	reverter	as restrições; a invasão; a participação; a imunidade; a família; a mutação
077	usar	utilizar	as conexões; a gravação; a taxa; a frase; as palavras; a parte
078	acelerar	impulsionar	a revisão; a manufatura; as relações; o plebiscito; a rentabilização; a judicialização
079	conduzir	impulsionar	a editora; o plebiscito; a investigação; a judicialização; a história; as relações
080	descobrir	revelar	o monte; a motivação; a estrutura; a natureza; a coisa; o destino
081	eliminar	apagar	dados
082	representar	significar	a louca; a ameaça; a vitalidade; o voto; a elevação; a encarnação
083	exibir	mostrar	o desconforto; os nomes; a profundidade; os detalhes; o trabalho; a relação
084	estudar	investigar	a panificação; o esquema; o elo; a engenharia; as medidas; o caso
085	apresentar	oferecer	a candidatura; a denúncia; a ilustração; a igualdade; os resultados; a infinidade
086	liberar	soltar	o álbum; os fogos; a frase; a denúncia; o aborto; a consulta
087	chamar	dizer	a vizinha; a metade; a qualidade; a equipe; a verdade; a atenção
088	aumentar	expandir	a agricultura; a agilidade; a produção; a discussão; a base; a animosidade
089	cumprir	realizar	a edição; a pesquisa; as promessas; as regras; a operação; o dever
090	apresentar	dar	a denúncia; o início; a candidatura; os resultados; a vontade; a conta
091	construir	criar	os espaços; a imagem; as coisas; as chances; a máquina; o quilômetro
092	abandonar	deixar	a casa; a seleção; o país; a editora; a prova; os mortos
093	alterar	transformar	a concentração; a composição; a lei; a cidade; a compulsão; a relação
094	repassar	transmitir	as instruções; a tomada; a ideia; a parte; o valor; as informações
095	encerrar	fechar	a espera; os acordos; o acordo; a entrevista; a carreira; as contas
096	mudar	transformar	o esquema; os hábitos; a composição; a compulsão; a cidade; a humanidade
097	completar	cumprir	as promessas; a escalação; os anos; o ensino; o dever; as regras
098	criar	desenvolver	a vacina; a microcefalia; a embalagem; as coisas; os espaços; as chances
099	derrubar	romper	o isolamento; a sina; o presidente; o governo; a conquista; o pacto
100	chefiar	conduzir	a história; a organização; a editora; o governo; a quadrilha; a investigação
101	testar	verificar	a veracidade; a melhora; a proposta; o discurso; a evolução; as formações
102	buscar	obter	a estabilidade; a inspiração; a classificação; a resposta; a vitória; a afirmação
103	achar	identificar	a iniciativa; a epidemia; a parte; a função; as formas; a avaliação
104	comprovar	confirmar	o ganho; o cenário; o aumento; as suspeitas; a tendência; as afirmações
105	conduzir	dirigir	a editora; a equipe; a história; o teatro; a investigação; a ira
106	estabelecer	indicar	as dificuldades; a redução; a emissão; a obrigatoriedade; a expectativa; a capacidade
107	dar	oferecer	o início; a igualdade; a ilustração; a vontade; a conta; a infinidade
108	conseguir	obter	as coisas; a aprovação; a vitória; a independência; a resposta; a classificação
109	alimentar	nutrir	as flechadas; a amizade; a discórdia; os venezuelanos; os filhos; a simpatia
110	determinar	nomear	a reclusão; o presidente; o local; os ministros; a característica; a rentabilidade
111	demonstrar	expor	a contrariedade; a preocupação; a comida; a marca; a capacidade; a fragilidade
112	adotar	assumir	o tom; a liderança; a responsabilidade; o discurso; o cargo; a estratégia
113	acumular	somar	a presidência; os bilhões; a alta; a mutação; os milhões; as ocorrências
114	procurar	tentar	a classificação; o diretor; a ajuda; a vaga; as possibilidades; a assessoria
115	caracterizar	descrever	a operadora; as repúblicas; a era; a suspeita; a atuação; as conversas
116	impulsionar	provocar	as relações; o plebiscito; a falência; a explosão; a judicialização; a comoção
117	conhecer	encontrar	a alegria; a exposição; a identidade; a cidade; o montante; o espaço
118	concentrar	reunir	a discussão; as características; as centenas; as atenções; as ações; os esforços
119	descrever	explicar	a atuação; a contratação; a diferença; a suspeita; os motivos; as conversas
120	haver	ter	a expectativa; o acesso; os meses; o poder; os anos; o direito
121	mover	observar	o mundo
122	exigir	pedir	as abordagens; as mudanças; a intervenção; a comprovação; as desculpas; a ajuda
123	entregar	render	as canções; a cadeira; os quilos; a produção; os milhões; o milhão
124	afetar	influenciar	o andamento; a imagem; a maneira; a disposição; a demanda; os milhões
125	declarar	determinar	a reclusão; a rentabilidade; a característica; a guerra; a ilegalidade; a independência
126	chamar	convidar	os amigos; os artistas; os membros; a atenção; a vizinha; a equipe
127	chefiar	dirigir	a equipe; a ira; a quadrilha; a organização; o teatro; o governo
128	conseguir	encontrar	o montante; as coisas; a aprovação; a independência; a alegria; o espaço
129	querer	tentar	a classificação; a radicalização; a demanda; a vaga; as possibilidades; a corrida
130	aumentar	estimular	a agilidade; a animosidade; o esquema; as universidades; o debate; a produção
131	determinar	indicar	as dificuldades; a reclusão; a capacidade; a rentabilidade; a característica; a emissão
132	declarar	estabelecer	a redução; a guerra; a obrigatoriedade; a ilegalidade; a expectativa; a independência
133	aproveitar	utilizar	a taxa; as conexões; a coleção; a gravação; a aglomeração; a comida
134	observar	olhar	a poupança; a igualdade; as tendências; a mãe; a vitrine; a história
135	reduzir	restringir	as emissões; a construção; a imigração; a dívida; a discrepância; a vida
136	emitir	lançar	as moedas; a autobiografia; a música; a marcha; os chiados; as notas
137	expressar	indicar	a surpresa; as dificuldades; a emissão; as limitações; a posição; a capacidade
138	apontar	indicar	a fratura; as dificuldades; a emissão; os erros; a capacidade; a decisão
139	desencadear	gerar	a concorrência; as críticas; o aumento; as migrações; a mudança; a renda
140	olhar	ver	a poupança; a história; a vitrine; a mulher; o rosto; a coisa
141	demonstrar	revelar	a contrariedade; a capacidade; a natureza; a motivação; a preocupação; a estrutura
142	recolher	recuperar	as crianças; os corpos; o terreno; o praça; as assinaturas; o dinheiro
143	comentar	discutir	as ações; a chance; a declaração; a lei; a guerra; a proposta
144	obter	ter	a vitória; o acesso; a classificação; o poder; a resposta; o direito
145	investigar	comprovar	o fato
146	passar	transmitir	a tomada; a semana; os anos; o dia; a ideia; as informações
147	segurar	sustentar	a versão; a camisa; o corpo; o resultado; a arma; a parte
148	comprovar	verificar	o ganho; o aumento; a melhora; a veracidade; a evolução; as afirmações
149	apoiar	favorecer	as candidaturas; a consulta; o avanço; a derrubada; a disseminação; a desnuclearização
150	apresentar	demonstrar	a denúncia; a candidatura; a contrariedade; a preocupação; a capacidade; os resultados
151	tornar	virar	as costas; a colheita; a obra; a escola; a realidade; a tempestade
152	despertar	estimular	a precaução; a cautela; o esquema; as universidades; a ansiedade; o debate
153	devolver	reverter	a invasão; a mutação; a participação; os valores; a vitalidade; os bilhões
154	descrever	expressar	a surpresa; a suspeita; as limitações; a posição; a atuação; as conversas
155	desencadear	iniciar	o aumento; a importação; as migrações; a internacionalização; a agenda; a mudança
156	estabelecer	pôr	as atrações; a redução; a obrigatoriedade; a ciência; o aparato; a expectativa
157	dobrar	estabilizar	a produção
158	caracterizar	identificar	a operadora; as repúblicas; a era; a parte; as formas; a epidemia
159	apresentar	expor	a denúncia; a marca; a comida; a candidatura; os resultados; a fragilidade
160	dizer	indicar	as dificuldades; a emissão; a qualidade; a capacidade; a metade; a verdade
161	afirmar	declarar	a existência
162	atrair	chamar	os filas; a equipe; a atenção; os clientes; a vizinha; o empresário
163	criar	abrir	uma conta
164	tentar	testar	a proposta; o discurso; as formações; a vaga; as possibilidades; a classificação
165	aceitar	adotar	o tom; as condições; a censura; o discurso; a possibilidade; a estratégia
166	divulgar	exibir	os nomes; a carta; a ciência; a profundidade; os detalhes; a nota
167	oferecer	propor	a biografia; a igualdade; a ilustração; as ações; a alteração; a infinidade
168	alcançar	atingir	a posição; a dimensão; a cifra; a meta; a costa; as pessoas
169	entender	perceber	a mudança; a burocracia; a agressão; a aproximação; a atitude; a movimentação
170	estabelecer	formar	a redução; a associação; a expectativa; a obrigatoriedade; o governo; os profissionais
171	anunciar	apresentar	os representantes; a demissão; a criação; os resultados; a candidatura; a denúncia
172	definir	determinar	a reclusão; a rentabilidade; a classificação; a característica; a resposta; o destino
173	expressar	revelar	a surpresa; a motivação; a posição; as limitações; a natureza; a estrutura
174	recusar	rejeitar	os medicamentos; a corrida; a chancela; os passageiros; a troca; as artes
175	ceder	conceder	a liberdade; os benefícios; o talento; o prêmio; o espaço; a autonomia
176	provar	demonstrar	a prática
177	apresentar	pôr	as atrações; a denúncia; a candidatura; a ciência; o aparato; os resultados
178	juntar	somar	o hóquei; as pessoas; os bilhões; os cadáveres; os milhões; as ocorrências
179	concluir	encerrar	a espera; a entrevista; a faculdade; a carreira; o ensino; o inquérito
180	conduzir	trazer	a análise; a investigação; a avaliação; a editora; a delação; a história
181	conter	guardar	os manifestantes; a carne; a mega-sena; a placa; a explosão; a relação
182	desencadear	provocar	a explosão; a falência; as migrações; o aumento; a comoção; a mudança
183	aguardar	esperar	a eleição; o aumento; a aprovação; a recuperação; a vez; a diminuição
184	buscar	encontrar	o montante; a estabilidade; a inspiração; a alegria; o espaço; a afirmação
185	defender	proteger	a manutenção; os direitos; a continuidade; as casas; a população; a casa
186	concluir	finalizar	o tratamento
187	recuperar	resgatar	as canções; o dinheiro; os centro-americanos; os corpos; o terreno; o praça
188	divulgar	revelar	a estrutura; a motivação; a natureza; a ciência; a nota; a carta
189	garantir	manter	a estabilidade; a base; a paz; a atuação; a vaga; a clientela
190	apresentar	dizer	a denúncia; os resultados; a qualidade; a verdade; a candidatura; a metade
191	estimular	impulsionar	o esquema; as relações; as universidades; o plebiscito; a judicialização; o debate
192	encerrar	terminar	a espera; as carreiras; a rodada; a campanha; a carreira; a entrevista
193	anotar	registrar	a euforia; a volta; a evolução; a entrega; os gols; o único
194	administrar	conduzir	as finanças; a cidade; a editora; a investigação; a história; o êxodo
195	aumentar	impulsionar	a judicialização; a agilidade; as relações; o plebiscito; a produção; a animosidade
196	passar	percorrer	o circuito; o dia; a semana; as ruas; os anos; o caminho
197	reunir	somar	as características; os milhões; os bilhões; as centenas; as ações; as ocorrências
198	indicar	mostrar	o desconforto; as dificuldades; a emissão; a capacidade; o trabalho; a relação
199	favorecer	promover	a limpa; as candidaturas; o avanço; a disseminação; a irmã; a reforma
200	montar	reunir	as características; as ações; as centenas; a comissão; o time; a formação
201	dizer	significar	a louca; a vitalidade; a elevação; a qualidade; a metade; a verdade
202	considerar	olhar	a poupança; a era; a distância; a indústria; a vitrine; a história
203	cortar	reduzir	as verbas; as emissões; o bilhão; a discrepância; a dívida; o cabelo
204	explorar	investigar	a marca; a área; o esquema; o elo; o aeroporto; o caso
205	favorecer	incentivar	as candidaturas; o avanço; a participação; a exportação; a disseminação; a guerra
206	observar	ver	a igualdade; as tendências; a mãe; a mulher; a coisa; o rosto
207	caracterizar	classificar	a operadora; as repúblicas; a gravação; a era; a acusação; a atitude
208	alterar	rever	as restrições; a imunidade; a lei; a concentração; a família; a relação
209	favorecer	preferir	o avanço; a disseminação; as candidaturas; o lado; os bundas; a vaga
210	demonstrar	descrever	a preocupação; a contrariedade; a suspeita; a atuação; as conversas; a capacidade
211	incluir	juntar	o hóquei; a assistência; a cidade; os cadáveres; a administração; as pessoas
212	examinar	tratar	o paciente
213	prestar	trazer	a contribuição; a avaliação; a análise; a delação; a atenção; os esclarecimentos
214	anotar	apontar	a fratura; os erros; a decisão; a volta; os gols; o único
215	incluir	trazer	a avaliação; a assistência; a cidade; a administração; a análise; a delação
216	aguentar	manter	a estabilidade; a base; a atuação; a gritaria; o km; as pressões
217	colocar	instalar	o médico; a mina; as placas; o aparelho; a mão; o nome
218	limitar	reduzir	as emissões; o autofinanciamento; a dívida; o crescimento; a discrepância; o desenvolvimento
219	exibir	revelar	a profundidade; a motivação; os nomes; a natureza; os detalhes; a estrutura
220	abater	cortar	o bilhão; as verbas; o boi; o gado; as cabeças; o cabelo
221	impulsionar	promover	a limpa; a irmã; as relações; o plebiscito; a reforma; a judicialização
222	adquirir	assumir	o selo; a liderança; a invenção; a responsabilidade; a musculatura; o cargo
223	gerar	produzir	a cerveja; as críticas; a concorrência; a bomba; a comédia; a renda
224	identificar	indicar	as dificuldades; a emissão; a capacidade; as formas; a parte; a epidemia
225	administrar	comandar	as finanças; o êxodo; a cidade; a festa; a empresa; a ação
226	juntar	unir	o partido; os nomes; os cadáveres; o hóquei; as pessoas; os corações
227	incentivar	promover	a limpa; a irmã; a participação; a exportação; a guerra; a reforma
228	determinar	identificar	a rentabilidade; a característica; a reclusão; as formas; a epidemia; a parte
229	integrar	juntar	as camadas; as pessoas; a quadrilha; o hóquei; os cadáveres; a força-tarefa
230	ultrapassar	contar	as horas
231	comandar	controlar	o incêndio; o fogo; a ação; a área; a festa; a empresa
232	recuperar	retomar	a liderança; o terreno; o praça; os planos; a atividade; o dinheiro
233	mudar	virar	o esquema; as costas; os hábitos; a tempestade; a realidade; a humanidade
234	apresentar	expressar	a surpresa; a denúncia; a posição; as limitações; a candidatura; os resultados
235	indicar	nomear	as dificuldades; o presidente; os ministros; a emissão; a capacidade; o local
236	considerar	encarar	a distância; a indústria; a era; o papel; as experiências; a hora
237	ligar	unir	a direita; o partido; os nomes; os faróis; os corações; as ruas
238	conseguir	ganhar	as coisas; a aprovação; a independência; o dinheiro; o destaque; a disputa
239	aguentar	sustentar	a versão; o corpo; a parte; o km; as pressões; a gritaria
240	obter	receber	a alta; a classificação; a vitória; a ligação; a gente; a resposta
241	atrair	trazer	a avaliação; os filas; a análise; os clientes; o empresário; a delação
242	alterar	mudar	o esquema; a lei; a concentração; os hábitos; a relação; a humanidade
243	mover	mudar	o esquema; os hábitos; a ação; o senhor; o mundo; a humanidade
244	alcançar	conseguir	a aprovação; a posição; a dimensão; a independência; as coisas; a meta
245	expulsar	tirar	as forças; a agressividade; os aliados; os diplomatas; a potência; a família
246	estimular	promover	a limpa; a irmã; as universidades; a reforma; o esquema; o debate
247	achar	obter	a vitória; a iniciativa; a resposta; a classificação; a função; a avaliação
248	manter	sustentar	a versão; a estabilidade; a base; a atuação; o corpo; a parte
249	achar	encontrar	o montante; a avaliação; a iniciativa; a alegria; a função; o espaço
250	estimular	favorecer	as candidaturas; o avanço; a disseminação; as universidades; o esquema; o debate
251	descrever	indicar	as dificuldades; a capacidade; a suspeita; a atuação; a emissão; as conversas
252	registrar	comunicar	o incidente
253	conceder	dar	o prêmio; os benefícios; a liberdade; o início; a vontade; a conta
254	determinar	estabelecer	a rentabilidade; a redução; a reclusão; a característica; a obrigatoriedade; a expectativa
255	expor	revelar	a marca; a comida; a estrutura; a motivação; a fragilidade; a natureza
256	assumir	pegar	a liderança; o fogo; o ônibus; a responsabilidade; a bola; o cargo
257	adquirir	obter	a invenção; a classificação; a musculatura; a vitória; o selo; a resposta
258	resgatar	retomar	as canções; a liderança; os centro-americanos; os corpos; os planos; a atividade
259	associar	ligar	o pão; a direita; o nível; a história; as ruas; os faróis
260	aceitar	receber	a gente; as condições; a ligação; a alta; a possibilidade; a censura
261	percorrer	seguir	o dinheiro; os padrões; a cartilha; o circuito; o caminho; as ruas
262	administrar	dirigir	as finanças; o êxodo; a ira; a equipe; a cidade; o teatro
263	apontar	mostrar	os erros; a fratura; o trabalho; o desconforto; a decisão; a relação
264	definir	estabelecer	a redução; a expectativa; a resposta; a obrigatoriedade; o destino; a classificação
265	penhorar	arrestar	o bem
266	abandonar	rejeitar	a corrida; as artes; a editora; a troca; a seleção; a prova
267	abordar	apresentar	a denúncia; a questão; a candidatura; os resultados; a vida; a violência
268	assumir	tomar	a liderança; o cargo; a iniciativa; a responsabilidade; a conta; a decisão
269	protestar	resgatar	o título
270	relatar	revelar	as dificuldades; a amizade; a motivação; a estrutura; a natureza; a corrupção
271	colocar	estabelecer	a redução; o nome; a obrigatoriedade; o médico; a expectativa; a mão
272	gravar	registrar	o presidente; a euforia; a evolução; o disco; a entrega; a novela
273	adquirir	conquistar	a invenção; o selo; o eleitor; a musculatura; a plateia; a gente
274	entender	enxergar	a mudança; a catedral; a burocracia; a nota; a ligação; a atitude
275	impulsionar	motivar	a abertura; as relações; o plebiscito; os eventos; a tentativa; a judicialização
276	ceder	entregar	as canções; o talento; o espaço; a cadeira; a autonomia; a produção
277	monitorar	verificar	a melhora; o encontro; a evolução; o desfecho; a veracidade; o furacão
278	alcançar	encontrar	a alegria; o montante; a posição; a meta; a dimensão; o espaço
279	administrar	controlar	o incêndio; o êxodo; o fogo; a cidade; as finanças; a área
280	lembrar	recordar	o estranho; a batalha; a morte; a coisa; as histórias; as cifras
281	enxergar	olhar	a poupança; a catedral; a história; a vitrine; a nota; a ligação
282	confundir	misturar	os usuários; as respostas; a arte; o código; o gozo; o ritmo
283	dividir	separar	as áreas; os perfis; os países; a mesa; a letra; a ilha
284	conquistar	obter	a vitória; a classificação; a resposta; a plateia; o eleitor; a gente
285	obter	trazer	a classificação; a delação; a vitória; a análise; a avaliação; a resposta
286	pedir	solicitar	a ajuda; a perícia; a inserção; as desculpas; as entregas; a intervenção
287	enxergar	observar	a mãe; a catedral; as tendências; a igualdade; a ligação; a nota
288	impulsionar	lançar	a música; as relações; a autobiografia; a judicialização; a marcha; o plebiscito
289	demonstrar	mostrar	o desconforto; a contrariedade; o trabalho; a preocupação; a capacidade; a relação
290	ver	visitar	as agências; o museu; o centro; a coisa; a mulher; o rosto
291	alcançar	conquistar	a dimensão; a posição; o eleitor; a meta; a plateia; a gente
292	indiciar	denunciar	o suspeito
293	estabelecer	tornar	a redução; a colheita; a escola; a obrigatoriedade; a expectativa; a obra
294	propor	sugerir	o nome; a mudança; a biografia; as ações; a produção; a alteração
295	associar	unir	o partido; o nível; o pão; os nomes; os corações; a história
296	alcançar	obter	a vitória; a posição; a dimensão; a classificação; a resposta; a meta
297	atacar	combater	a ameaça; a denúncia; a corrupção; o fogo; as delegacias; a unidade
298	indicar	sugerir	as dificuldades; a produção; a mudança; a emissão; a capacidade; o nome
299	apresentar	mostrar	a candidatura; a denúncia; o trabalho; o desconforto; os resultados; a relação
300	desencadear	impulsionar	as migrações; as relações; o aumento; o plebiscito; a mudança; a judicialização
301	contemplar	enxergar	as habilidades; a fonte; a ligação; a nota; o benefício; a catedral
302	atualizar	revisar	os termos
303	descrever	relatar	a amizade; as dificuldades; a suspeita; a corrupção; a atuação; as conversas
304	descumprir	violar	a lei
305	haver	possuir	a conexão; a cidadania; a expectativa; os anos; os meses; o diploma
306	oferecer	prestar	a ilustração; a contribuição; a igualdade; a atenção; a infinidade; os esclarecimentos
307	negar	rejeitar	as acusações; a corrida; as artes; a atuação; a troca; o pedido
308	incentivar	motivar	a tentativa; a exportação; os eventos; a participação; a abertura; a guerra
309	arrecadar	recolher	as crianças; as assinaturas; os corpos; os milhões; a propina; os bilhões
310	compartilhar	vender	dados
311	buscar	querer	a corrida; a estabilidade; a radicalização; a inspiração; a afirmação; a demanda
312	chamar	nomear	a equipe; a vizinha; o local; os ministros; o presidente; a atenção
313	construir	estabelecer	a redução; a imagem; a obrigatoriedade; a expectativa; a máquina; o quilômetro
314	mobilizar	mover	os amigos; os milhões; a ação; o mundo; o senhor; os cozinheiros
315	fechar	terminar	os acordos; as carreiras; a rodada; as contas; o acordo; a campanha
316	anunciar	dizer	a metade; a demissão; a qualidade; a criação; os representantes; a verdade
317	conceder	permitir	a análise; a entrada; o prêmio; a liberdade; a aproximação; os benefícios
318	associar	juntar	o nível; o hóquei; os cadáveres; o pão; a história; as pessoas
319	atravessar	ultrapassar	a noite; a fronteira; a marca; as horas; a cena; os milhões
320	exibir	expressar	a surpresa; as limitações; a posição; a profundidade; os nomes; os detalhes
321	exibir	representar	a ameaça; a profundidade; a encarnação; o voto; os nomes; os detalhes
322	revisar	anular	a decisão
323	integrar	unir	as camadas; os nomes; o partido; a força-tarefa; a quadrilha; os corações
324	encontrar	obter	a alegria; a vitória; o montante; a resposta; a classificação; o espaço
325	eliminar	expulsar	as forças; as tarifas; os aliados; os diplomatas; o elemento; a seleção
326	atender	servir	as receitas; os canapés; os direitos; a comida; o público; a demanda
327	anunciar	revelar	os representantes; a motivação; a estrutura; a natureza; a criação; a demissão
328	anunciar	divulgar	os representantes; a demissão; a criação; a carta; a ciência; a nota
329	expressar	falar	a surpresa; as limitações; a posição; a série; as coisas; as palavras
330	adotar	tomar	o tom; o discurso; a estratégia; a conta; a iniciativa; a decisão
331	fazer	realizar	a edição; a operação; a pesquisa; a questão; a diferença; a parte
332	rever	verificar	a família; a melhora; a evolução; a veracidade; as restrições; a imunidade
333	decidir	determinar	a reclusão; a rentabilidade; a característica; o destino; as partidas; as vidas
334	monitorar	observar	a igualdade; a mãe; as tendências; o encontro; o furacão; o desfecho
335	dizer	relatar	as dificuldades; a qualidade; a amizade; a corrupção; a metade; a verdade
336	envolver	incluir	a dupla; a administração; a assistência; a ilegalidade; a cidade; a carne
337	indicar	revelar	as dificuldades; a capacidade; a motivação; a natureza; a emissão; a estrutura
338	criar	formar	os espaços; a associação; as coisas; o governo; as chances; os profissionais
339	conquistar	ganhar	o dinheiro; o destaque; o eleitor; a disputa; a plateia; a gente
340	divulgar	expor	a ciência; a comida; a marca; a carta; a nota; a fragilidade
341	oferecer	servir	os canapés; as receitas; a comida; a ilustração; a igualdade; a infinidade
342	juntar	reunir	as características; os cadáveres; as ações; as centenas; o hóquei; as pessoas
343	destacar	mostrar	o trabalho; as acusações; a diversidade; a acusação; o desconforto; a relação
344	reunir	unir	o partido; as características; os nomes; as ações; as centenas; os corações
345	cobrar	exigir	a iniciativa; as abordagens; as mudanças; a propina; a comprovação; a parte
346	encontrar	identificar	o montante; as formas; a alegria; a parte; a epidemia; o espaço
347	congregar	unir	o partido; os negócios; o punhado; os nomes; as economias; os corações
348	alterar	trocar	a corte; a concentração; o carro; a lei; a relação; os passes
349	apontar	citar	a cambada; os erros; a fratura; a necessidade; os nomes; a decisão
350	diminuir	reduzir	as emissões; o número; a espera; a produção; a dívida; a discrepância
351	apoiar	sustentar	a versão; a consulta; o corpo; a parte; a derrubada; a desnuclearização
352	expor	mostrar	a comida; a marca; o trabalho; a fragilidade; o desconforto; a relação
353	dirigir	liderar	a ira; as intenções; o teatro; a equipe; as entidades; a lista
354	enviar	transmitir	a ideia; a notificação; a tomada; as mensagens; as informações; a mensagem
355	estimular	motivar	a tentativa; os eventos; as universidades; o esquema; a abertura; o debate
356	considerar	observar	a mãe; a igualdade; a indústria; as tendências; a era; a distância
357	guardar	manter	a atuação; a estabilidade; a base; a mega-sena; a placa; a relação
358	adotar	utilizar	a taxa; a gravação; o tom; as conexões; a estratégia; o discurso
359	investigar	verificar	a melhora; a veracidade; o elo; o esquema; a evolução; o caso
360	comprometer	envolver	a honra; a carne; a entrada; a dupla; a saúde; a ilegalidade
361	descobrir	encontrar	o monte; o espaço; a alegria; o montante; a coisa; o destino
362	demonstrar	destacar	a contrariedade; a preocupação; a diversidade; a capacidade; as acusações; a acusação
363	dar	prestar	a contribuição; a atenção; o início; a vontade; a conta; os esclarecimentos
364	arrecadar	reunir	as características; as ações; as centenas; a propina; os bilhões; os milhões
365	achar	buscar	a estabilidade; a inspiração; a iniciativa; a avaliação; a função; a afirmação
366	citar	dizer	a cambada; a qualidade; a necessidade; a metade; os nomes; a verdade
367	criar	gerar	a concorrência; os espaços; as coisas; as críticas; as chances; a renda
368	alcançar	pegar	a dimensão; a posição; o ônibus; o fogo; a bola; a meta
369	apresentar	representar	a ameaça; a denúncia; a encarnação; a candidatura; o voto; os resultados
370	aceitar	reconhecer	a declaração; a independência; a censura; a história; a possibilidade; as condições
371	dizer	falar	a série; as coisas; a qualidade; as palavras; a metade; a verdade
372	adquirir	alcançar	a dimensão; a posição; a invenção; o selo; a musculatura; a meta
373	abraçar	aceitar	as condições; a censura; a herança; a mudança; a possibilidade; a dor
374	ampliar	expandir	a liderança; a agricultura; a lista; a atividade; a base; a discussão
375	conduzir	mover	a investigação; a editora; a história; a ação; o senhor; o mundo
376	concluir	terminar	as carreiras; a faculdade; o ensino; a campanha; a rodada; o inquérito
377	consultar	questionar	a ausência; o mercado; a autodeclaração; o comando; a programação; a metodologia
378	ganhar	obter	a classificação; a vitória; o destaque; o dinheiro; a resposta; a disputa
379	atribuir	dar	o início; a aparição; a vontade; a culpa; a parte; a conta
380	prender	segurar	as lideranças; as pessoas; a respiração; o resultado; a arma; a camisa
381	apresentar	exibir	a candidatura; a denúncia; os resultados; os nomes; os detalhes; a profundidade
382	descobrir	identificar	o monte; a parte; as formas; a epidemia; a coisa; o destino
383	descrever	representar	a ameaça; a suspeita; o voto; a atuação; a encarnação; as conversas
384	coletar	eliminar	dados
385	emprestar	entregar	o livro
386	investigar	procurar	o diretor; o esquema; a ajuda; o elo; a assessoria; o caso
387	anunciar	indicar	as dificuldades; a demissão; a criação; os representantes; a capacidade; a emissão
388	encarar	enfrentar	as dificuldades; as experiências; os problemas; a era; o papel; a hora
389	chefiar	liderar	as intenções; a quadrilha; a organização; o governo; as entidades; a lista
390	encarar	enxergar	a catedral; as experiências; a nota; o papel; a ligação; a hora
391	chefiar	comandar	a quadrilha; a empresa; a organização; o governo; a festa; a ação
392	comandar	conduzir	a história; a editora; a investigação; a festa; a ação; a empresa
393	conhecer	descobrir	a cidade; o monte; a exposição; a identidade; a coisa; o destino
394	abordar	enfrentar	a violência; as dificuldades; os problemas; a questão; a era; a vida
395	pegar	tomar	o ônibus; a iniciativa; o fogo; a bola; a decisão; a conta
396	desejar	querer	a corrida; a paz; a radicalização; a sorte; a transformação; a demanda
397	afastar	separar	as autoridades; o senador; as áreas; os perfis; os países; o deputado
398	descobrir	procurar	o diretor; o monte; a ajuda; a assessoria; a coisa; o destino
399	colocar	incluir	a assistência; o nome; o médico; a cidade; a mão; a administração
400	estabelecer	instalar	a redução; as placas; a mina; a expectativa; o aparelho; a obrigatoriedade
401	começar	inaugurar	a troca; a coluna; o hotel; a pista; a campanha; o centro
402	controlar	dominar	o incêndio; o fogo; as paradas; a área; a tecnologia; a agenda
403	demonstrar	exibir	os nomes; a contrariedade; a capacidade; a preocupação; os detalhes; a profundidade
404	consultar	verificar	a melhora; o mercado; a veracidade; o comando; a evolução; a programação
405	marcar	registrar	a euforia; a carreira; a entrega; a evolução; a aproximação; os gols
406	negar	recusar	os medicamentos; as acusações; a chancela; o pedido; a atuação; os passageiros
407	apresentar	revelar	a denúncia; a motivação; a estrutura; a natureza; a candidatura; os resultados
408	afastar	tirar	as autoridades; a agressividade; o senador; a família; a potência; o deputado
409	indicar	significar	a louca; as dificuldades; a vitalidade; a elevação; a emissão; a capacidade
410	expressar	representar	a surpresa; a ameaça; a posição; o voto; as limitações; a encarnação
411	fazer	adiar	os investimentos
412	abandonar	dispensar	os comentários; a faixa; a seleção; os convites; a editora; a prova
413	somar	unir	os nomes; o partido; os milhões; os corações; os bilhões; as ocorrências
414	dizer	revelar	a qualidade; a motivação; a metade; a estrutura; a natureza; a verdade
415	promover	propor	a limpa; a irmã; a biografia; a alteração; a reforma; as ações
416	achar	considerar	a indústria; a era; a distância; a função; a iniciativa; a avaliação
417	expressar	significar	a louca; a surpresa; a vitalidade; a posição; as limitações; a elevação
418	dizer	expressar	a surpresa; a posição; as limitações; a qualidade; a metade; a verdade
419	acessar	alcançar	a dimensão; a posição; o segmento; a meta; o aparelho; o celular
420	estabelecer	nomear	o local; o presidente; a obrigatoriedade; a redução; os ministros; a expectativa
421	aceitar	assumir	a liderança; as condições; a responsabilidade; a censura; o cargo; a possibilidade
422	citar	relatar	a cambada; as dificuldades; a amizade; a corrupção; a necessidade; os nomes
423	colocar	pôr	as atrações; o nome; o médico; a ciência; o aparato; a mão
424	guardar	preservar	a vida; a mega-sena; a imagem; a estrutura; a relação; a placa
425	aumentar	promover	a limpa; a agilidade; a irmã; a animosidade; a produção; a reforma
426	acompanhar	monitorar	o desfecho; o furacão; o encontro; a caravana; a divulgação; a diversão
427	identificar	reconhecer	a declaração; a independência; a parte; a epidemia; as formas; a história
428	incluir	integrar	as camadas; a administração; a assistência; a cidade; a força-tarefa; a quadrilha
429	integrar	reunir	as camadas; as características; as ações; a quadrilha; a força-tarefa; as centenas
430	citar	indicar	a cambada; as dificuldades; a emissão; a capacidade; a necessidade; os nomes
431	adquirir	conseguir	as coisas; a invenção; o selo; a aprovação; a independência; a musculatura
432	apontar	demonstrar	os erros; a contrariedade; a preocupação; a fratura; a capacidade; a decisão
433	conduzir	liderar	as intenções; a editora; a história; as entidades; a investigação; a lista
434	impulsionar	mobilizar	os amigos; os milhões; o plebiscito; as relações; a judicialização; os cozinheiros
435	comer	consumir	o sushi; o arroz; o churrasco; os bois; os investimentos; o gás
436	comandar	dirigir	a equipe; a festa; a empresa; a ira; a ação; o teatro
437	reunir	trazer	a avaliação; a análise; a delação; as características; as centenas; as ações
438	administrar	chefiar	a cidade; o êxodo; a quadrilha; as finanças; o governo; a organização
439	anunciar	declarar	os representantes; a demissão; a guerra; a criação; a independência; a ilegalidade
440	possuir	ter	a conexão; a cidadania; o poder; o diploma; o direito; o acesso
441	entregar	repassar	as instruções; as canções; a cadeira; a parte; a produção; o valor
442	desencadear	despertar	o aumento; a precaução; as migrações; a cautela; a mudança; a ansiedade
443	impulsionar	mover	a judicialização; as relações; o plebiscito; o mundo; o senhor; a ação
444	mandar	transmitir	o dinheiro; a ideia; a tomada; as informações; as mensagens; o abraço
445	aprender	estudar	a importância; a panificação; a técnica; as medidas; a engenharia; a palavra
446	impulsionar	incentivar	a participação; o plebiscito; a exportação; as relações; a guerra; a judicialização
447	apontar	exibir	a profundidade; os erros; a fratura; os nomes; a decisão; os detalhes
448	apontar	identificar	os erros; a fratura; a epidemia; a parte; as formas; a decisão
449	impor	pôr	as atrações; as sanções; a solução; a regra; o aparato; a ciência
450	suspender	interromper	o prazo
451	dar	pôr	as atrações; o início; o aparato; a vontade; a ciência; a conta
452	pedir	querer	a radicalização; a corrida; a ajuda; a intervenção; as desculpas; a demanda
453	expressar	mostrar	a surpresa; o desconforto; as limitações; a posição; o trabalho; a relação
454	considerar	consultar	a distância; a indústria; o mercado; a era; o comando; a programação
455	dirigir	orientar	a repressão; a ação; a equipe; a ira; o exercício; o teatro
456	exibir	oferecer	os nomes; a igualdade; a profundidade; os detalhes; a ilustração; a infinidade
457	desafiar	questionar	a proibição; a ausência; a comunidade; a autodeclaração; os atletas; a metodologia
458	assumir	ocupar	a liderança; a presidência; a posição; a responsabilidade; a função; o cargo
459	congregar	juntar	os negócios; as pessoas; os cadáveres; as economias; o hóquei; o punhado
460	enxergar	perceber	a nota; a catedral; a agressão; a ligação; a movimentação; a aproximação
```
