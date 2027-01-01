# Estatística textual do GrammAIr Flow em R, com o pacote quanteda.
# Entrada (stdin) e saída (stdout): JSON em UTF-8. Ver grammair/estatistica.py.

suppressPackageStartupMessages({
  library(jsonlite)
  library(quanteda)
  library(quanteda.textstats)
})

perfil <- function(e) {
  palavras <- as.character(unlist(e$palavras))
  lemas <- as.character(unlist(e$lemas))
  frases <- as.numeric(unlist(e$frases))
  toks <- as.tokens(list(t = tolower(palavras)))

  janela <- min(50, length(palavras))
  medidas <- c("TTR", "CTTR")
  if (length(palavras) >= 20) medidas <- c(medidas, "MATTR")
  riqueza <- as.list(textstat_lexdiv(toks, measure = medidas, MATTR_window = janela,
                                     remove_punct = FALSE)[1, medidas, drop = FALSE])

  # Texto só com pronomes e palavras gramaticais não tem lema de conteúdo
  freq <- if (length(lemas) > 0) head(textstat_frequency(dfm(as.tokens(list(t = lemas)))), 12)
          else data.frame(feature = character(), frequency = numeric())

  # Colocações: pares de lemas que andam juntos mais do que o acaso explicaria
  col <- tryCatch(
    textstat_collocations(as.tokens(list(t = lemas)), size = 2, min_count = 2),
    error = function(err) data.frame()
  )
  if (nrow(col) > 0) col <- head(col[order(-col$count, -col$z), ], 8)

  h <- hist(frases, breaks = seq(0, max(5, ceiling(max(frases) / 5) * 5), by = 5),
            plot = FALSE)
  q <- quantile(frases, c(.25, .5, .75), names = FALSE)

  list(
    riqueza = lapply(riqueza, function(x) round(x, 3)),
    janela = janela,
    frequentes = if (nrow(freq) > 0) data.frame(termo = freq$feature, n = freq$frequency) else list(),
    colocacoes = if (nrow(col) > 0)
      data.frame(par = col$collocation, n = col$count, z = round(col$z, 2)) else list(),
    frases = list(
      serie = I(frases), minimo = min(frases), q1 = q[1], mediana = q[2], q3 = q[3],
      maximo = max(frases), desvio = if (length(frases) > 1) round(sd(frases), 2) else 0,
      limites = I(h$breaks), contagens = I(h$counts)
    )
  )
}

comparar <- function(e) {
  m <- dfm(as.tokens(list(a = as.character(unlist(e$a)), b = as.character(unlist(e$b)))))
  k <- textstat_keyness(m, target = "a", measure = "lr")
  # 3,84 é o valor crítico do qui-quadrado com 1 grau de liberdade a 5%
  corte <- 3.84
  lado <- function(d) {
    d <- head(d[abs(d$G2) >= corte, ], 10)
    if (nrow(d) == 0) return(list())
    data.frame(termo = d$feature, g2 = round(abs(d$G2), 2), a = d$n_target, b = d$n_reference)
  }
  list(
    cosseno = round(as.matrix(textstat_simil(m, method = "cosine"))["a", "b"], 3),
    corte = corte,
    so_a = lado(k[k$G2 > 0, ]),
    so_b = lado(k[order(k$G2), ][sort(k$G2) < 0, ]),
    comuns = I(head(featnames(m)[colSums(m > 0) == 2], 30))
  )
}

e <- fromJSON(file("stdin", encoding = "UTF-8"), simplifyVector = TRUE)
saida <- switch(e$operacao, perfil = perfil(e), comparar = comparar(e),
                stop("operação desconhecida"))
saida$r <- paste0("R ", getRversion(), ", quanteda ", packageVersion("quanteda"))
con <- stdout()
writeLines(enc2utf8(as.character(toJSON(saida, auto_unbox = TRUE, digits = 6, na = "null"))),
           con, useBytes = TRUE)
