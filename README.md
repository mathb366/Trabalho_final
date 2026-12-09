# Trabalho Prático Final: Análise Integrada de Segurança Pública e Alfabetização no Brasil

- **Alunos:** Arthur Vieira Silva e Matheus Barbosa Brandão;
- **Disciplina:** Tecnologias para Data Science (DCOMP / UFSJ);  
- **Professora:** Prof.ª Carolina Xavier.

---

## 1. Origem, Estrutura, Limpeza, Integração e Dicionário das Bases

### 1.1 Origem e Estrutura das Fontes Brutas
1. **Segurança Pública Municipal (`BancoVDE_2022.csv`)**
   - **Origem:** Base de dados de ocorrências de segurança pública do SINESP VDE;
   - **Granularidade:** registros de ocorrências associados a municípios, datas de referência e naturezas dos eventos;
   - **Estrutura:** foram processadas 764.660 linhas brutas. A leitura foi realizada em blocos (chunks) de 250 mil linhas, reduzindo o consumo de memória. Após a consolidação, foram obtidos 61.105 registros agrupados por município, ano e natureza.

2. **Tabela de Correspondência TSE ↔ IBGE (`municipio_tse_ibge.csv`)**
   - **Origem:** Tribunal Superior Eleitoral (TSE) — Cadastro oficial de municípios brasileiros.
   - **Estrutura:** arquivo delimitado por `;` com codificação `latin1` (`5571 x 10` na leitura bruta), contendo os códigos oficiais do TSE (`CD_MUNICIPIO_TSE`) e do IBGE (`CD_MUNICIPIO_IBGE`, 7 dígitos), além das siglas e nomes oficiais das UFs e municípios. Atua como tabela ponte para padronizar chaves geográficas.

3. **Alfabetização por Município — Censo Demográfico 2022 (`tabela_alfabetizacao.csv`)**
   - **Origem:** Instituto Brasileiro de Geografia e Estatística (IBGE) — Sistema SIDRA (Tabela 9542: *Pessoas de 15 anos ou mais de idade, total e as alfabetizadas, por sexo, cor ou raça e grupos de idade*).
   - **Estrutura:** arquivo delimitado por `;` com metadados nas 5 primeiras linhas (`44585 x 6` na leitura bruta) e identificação municipal no formato `"Município (UF)"`.

### 1.2 Limpeza, Padronização e Integração

O processamento foi organizado em etapas:

- **Leitura eficiente:** a base de crimes foi carregada em blocos (chunks) de 250 mil linhas, evitando carregar todo o arquivo simultaneamente na memória;
- **Padronização textual:** foram utilizadas funções para remover acentos, converter textos para maiúsculas, eliminar espaços desnecessários e padronizar nomes de municípios e UFs;
- **Padronização dos códigos:** os códigos do IBGE foram tratados como identificadores de sete dígitos, utilizando preenchimento com zeros à esquerda quando necessário;
- **Tratamento da alfabetização:** foram extraídas informações municipais da base SIDRA e calculada a taxa de analfabetismo a partir da relação entre pessoas não alfabetizadas e o total de pessoas de 15 anos ou mais.;
- **Correspondência geográfica:** a tabela TSE-IBGE foi utilizada para relacionar os municípios e seus códigos oficiais;
- **Processamento criminal:** os registros foram consolidados por município, ano e natureza da ocorrência;
- **Integração:** as informações criminais foram combinadas com os dados municipais e educacionais por meio de operações de junção (merge);
- **Criação de indicadores:** foram calculadas taxas por 100 mil habitantes e criadas classificações de porte populacional e de grupo de analfabetismo.

Resultados do processamento:

| Etapa | Resultado |
| :--- | :--- |
| Linhas brutas da base de crimes | 764.660 |
| Municípios na tabela TSE-IBGE | 5.571 |
| Municípios com taxa de analfabetismo calculada | 5.555 |
| Registros criminais após consolidação anual | 61.105 |
| Registros na base integrada final | 61.072 |
| Colunas da base integrada final | 14 |

### 1.3 Dicionário de Dados da Base Integrada
| Variável | Tipo | Descrição |
| :--- | :--- | :--- |
| `codigo_ibge` | `str` / `int` | Código oficial do município no IBGE (7 dígitos). |
| `municipio` / `uf` | `str` | Nome padronizado do município e sigla da Unidade Federativa. |
| `ano` | `int` | Ano de referência da ocorrência criminal (extraído de `ano_mes`). |
| `natureza` | `str` | Tipificação/categoria da ocorrência criminal (ex.: Homicídio, Roubo, Furto, Estelionato). |
| `ocorrencias` | `int` / `float` | Total anual de ocorrências registradas no município para a natureza. |
| `populacao` / `populacao_valida` | `float` | População de referência/válida (`> 0`) utilizada no cálculo de taxas. |
| `taxa_100k` | `float` | Taxa anual de ocorrências por 100 mil habitantes: `(ocorrencias / populacao_valida) * 100000`. |
| `taxa_analfabetismo` | `float` | Proporção/percentual de pessoas de 15 anos ou mais não alfabetizadas (Censo 2022). |
| `faixa_porte` | `str` | Classificação do porte populacional do município (`[preencher: ex. Pequeno, Médio, Grande]`). |
| `grupo_analfabetismo` | `str` | Classificação em relação à mediana nacional (`Acima da mediana` vs. `Abaixo ou igual à mediana`). |

---

## 2. Análise Exploratória de Dados (EDA) e Rigor Estatístico

A análise exploratória foi realizada para compreender a distribuição das taxas criminais e verificar quais métodos estatísticos seriam mais adequados.

### 2.1 Estatísticas Descritivas

Para a variável taxa_100k, foram obtidos os seguintes resultados:

| Estatística | Resultado |
| :--- | :--- |
| Número de observações | 61.072 |
| Média | 4,9193 |
| Mediana | 0,0000 |
| Desvio padrão | 11,7116 |
| Primeiro quartil (Q1) | 0,0000 |
| Terceiro quartil (Q3) | 4,5847 |
| Intervalo interquartil (IQR) | 4,5847 |
| Assimetria | 5,5389 |
| Curtose | 82,2388 |
| Outliers identificados pelo IQR | 9.043 (14,81%) |

Os resultados indicam uma distribuição fortemente assimétrica à direita. A mediana igual a zero mostra que pelo menos metade das observações possui taxa igual a zero, enquanto a média é maior devido à presença de valores mais elevados.

A assimetria de 5,5389 e a curtose de 82,2388 indicam uma distribuição concentrada em valores baixos, mas com uma cauda longa e observações extremas.

Foram identificados 9.043 possíveis valores atípicos pelo critério do intervalo interquartil:

- **Limite inferior:** Q1 - 1,5 * IQR;
- **Limite superior:** Q3 + 1,5 * IQR.

Esses valores não devem ser automaticamente removidos, pois podem representar características reais da distribuição dos registros criminais.

### 2.2 Teste de Normalidade e Escolha dos Métodos

Foi utilizado o teste stats.normaltest, da biblioteca SciPy, para avaliar a hipótese de normalidade da distribuição.

**Resultado:** estatística = 69.180,2880 e p-valor aproximadamente igual a zero.

Como o p-valor foi inferior a 0,05, rejeitou-se a hipótese de normalidade.

Por esse motivo, foram utilizados testes não paramétricos:

- **Correlação de Spearman (stats.spearmanr):** mede a intensidade e a direção de uma associação monotônica entre duas variáveis, sem exigir distribuição normal;
- **Mann-Whitney U (stats.mannwhitneyu):** compara as distribuições de dois grupos independentes, sem exigir normalidade.

Adotou-se o nível de significância de 5% (p < 0,05).

---

## 3. Perguntas de Pesquisa e Respostas

### Pergunta 1 (Relação entre Analfabetismo e Diferentes Naturezas de Ocorrências)
*Existe associação estatisticamente significativa entre a taxa municipal de analfabetismo e as taxas de ocorrências por 100 mil habitantes das seis naturezas selecionadas com maior volume de registros na base analisada?*

As seis naturezas foram selecionadas automaticamente pelo maior volume de ocorrências, e não definidas previamente como homicídio, roubo, furto e estelionato.

**Naturezas analisadas:**

- Homicídio doloso;
- Tentativa de homicídio;
- Morte no trânsito ou em decorrência dele (exceto homicídio doloso);
- Suicídio;
- Mortes a esclarecer (sem indício de crime);
- Mortes no trânsito.

**Evidências quantitativas — Correlação de Spearman:**

| Natureza | N | Rho de Spearman | P-valor | Significativo a 5%? |
| :--- | :--- | :--- | :--- | :--- |
| Homicídio doloso | 5.552 | -0,269354 | 6,7202 × 10⁻⁹³ | Sim |
| Tentativa de homicídio | 5.552 | -0,079608 | 2,8536 × 10⁻⁹ | Sim |
| Morte no trânsito ou em decorrência dele (exceto homicídio doloso) | 5.552 | -0,069118 | 2,5350 × 10⁻⁷ | Sim |
| Suicídio | 5.552 | 0,148685 | 8,1711 × 10⁻²⁹ | Sim |
| Mortes a esclarecer (sem indício de crime) | 5.552 | -0,005118 | 0,7030 | Não |
| Mortes no trânsito | 5.552 | 0,066419 | 7,2950 × 10⁻⁷ | Sim |

**Resposta e interpretação:**

Os resultados indicam associações estatisticamente significativas entre a taxa de analfabetismo e cinco das seis naturezas analisadas.

O homicídio doloso apresentou a associação negativa de maior magnitude, com rho = -0,269354. Isso representa uma relação monotônica negativa fraca a moderada: nos municípios com maiores taxas de analfabetismo, observaram-se, nesta base, menores taxas de homicídio doloso.

A tentativa de homicídio e as mortes no trânsito (exceto homicídio doloso) também apresentaram associações negativas, mas de baixa magnitude.

Por outro lado, suicídio e mortes no trânsito apresentaram associações positivas fracas. Já a categoria de mortes a esclarecer apresentou correlação praticamente nula e não estatisticamente significativa.

Portanto, não foi observada uma relação única entre analfabetismo e todas as naturezas analisadas. A direção e a intensidade da associação variam conforme a categoria.

É importante destacar que correlação não significa causalidade. Os resultados não permitem afirmar que o analfabetismo provoca aumento ou redução de ocorrências. Fatores como população, urbanização, condições socioeconômicas, diferenças regionais e qualidade dos registros podem influenciar essas relações.

**Visualização:** Gráfico de barras com os coeficientes de Spearman e heatmap das medianas por ano, conforme os gráficos gerados pelo notebook.

---

### Pergunta 2 (Diferenças nas Taxas entre Grupos de Analfabetismo)
*Existem diferenças estatisticamente significativas nas taxas de ocorrências das seis naturezas selecionadas entre municípios com taxa de analfabetismo acima da mediana e municípios com taxa abaixo ou igual à mediana?*

Para responder à pergunta, os municípios foram divididos em dois grupos:

- **Acima da mediana:** municípios cuja taxa de analfabetismo está acima da mediana nacional calculada na base;
- **Abaixo ou igual à mediana:** municípios cuja taxa de analfabetismo está abaixo ou igual à mediana.

Foi aplicado o teste de Mann-Whitney U para comparar as distribuições das taxas entre os dois grupos.

| Natureza | Mediana — acima | Mediana — abaixo/igual | Estatística U | P-valor | Significativo? |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Homicídio doloso | 4,434590 | 13,546464 | 2.651.448,5 | 1,0804 × 10⁻⁹³ | Sim |
| Suicídio | 5,144739 | 2,411731 | 4.452.466,0 | 3,1849 × 10⁻²⁵ | Sim |
| Tentativa de homicídio | 6,715466 | 10,032103 | 3.457.225,5 | 1,2791 × 10⁻¹¹ | Sim |
| Morte no trânsito ou em decorrência dele (exceto homicídio doloso) | 6,202704 | 8,498343 | 3.583.584,0 | 4,2378 × 10⁻⁶ | Sim |
| Mortes no trânsito | 0,000000 | 0,000000 | 4.021.147,0 | 1,9219 × 10⁻⁴ | Sim |
| Mortes a esclarecer (sem indício de crime) | 0,000000 | 0,000000 | 3.803.757,0 | 0,2885 | Não |

**Resposta e interpretação:**

O teste de Mann-Whitney indicou diferenças estatisticamente significativas entre os grupos em cinco das seis naturezas analisadas.

Nos homicídios dolosos, tentativas de homicídio e mortes no trânsito ou em decorrência dele (exceto homicídio doloso), o grupo de municípios abaixo ou igual à mediana de analfabetismo apresentou medianas maiores.

No suicídio, ocorreu o contrário: os municípios acima da mediana de analfabetismo apresentaram mediana maior.

Para mortes no trânsito, os dois grupos apresentaram mediana igual a zero, embora o teste tenha indicado diferença estatisticamente significativa entre as distribuições. Isso pode ocorrer porque o teste considera a distribuição completa dos valores e não somente suas medianas.

Já para mortes a esclarecer, não foi identificada diferença estatisticamente significativa (p = 0,2885).

Assim, os resultados mostram que os grupos apresentam distribuições diferentes para a maioria das naturezas avaliadas, mas essas diferenças não seguem uma direção única.

A interpretação deve ser cautelosa: a diferença estatística não demonstra que o nível de analfabetismo seja responsável pelas diferenças nas taxas. Também é necessário considerar possíveis problemas na população utilizada como denominador e na identificação dos dados educacionais.

**Visualização:** Boxplot comparando as taxas entre os grupos de analfabetismo para a natureza com menor p-valor, conforme implementado no notebook.

---

### Pergunta 3 (Comparação das Taxas por Porte Populacional e Grupo de Analfabetismo)
*Como as taxas de ocorrências por 100 mil habitantes diferem entre municípios de pequeno, médio e grande porte, considerando os grupos acima e abaixo ou iguais à mediana de analfabetismo?*

Os municípios foram classificados em três faixas populacionais:

- **Pequeno:** até 20 mil habitantes.
- **Médio:** de 20 mil a 100 mil habitantes.
- **Grande:** acima de 100 mil habitantes.

Em seguida, foram calculadas as medianas das taxas para cada combinação de porte populacional e grupo de analfabetismo.

**Evidências quantitativas — Mediana da taxa por 100 mil:**

| Porte populacional | Grupo de analfabetismo | Mediana da taxa |
| :--- | :--- | :--- |
| Pequeno | Abaixo ou igual à mediana | 0,000000 |
| Pequeno | Acima da mediana | 0,000000 |
| Médio | Abaixo ou igual à mediana | 0,000000 |
| Médio | Acima da mediana | 0,000000 |
| Grande | Abaixo ou igual à mediana | 1,755587 |
| Grande | Acima da mediana | 0,951366 |

**Resposta e interpretação:**

Os resultados mostram que, nos municípios de pequeno e médio porte, a mediana da taxa foi igual a zero nos dois grupos de analfabetismo.

Nos municípios de grande porte, foram observadas medianas diferentes: 1,755587 para o grupo abaixo ou igual à mediana de analfabetismo e 0,951366 para o grupo acima da mediana.

Portanto, na análise realizada, as diferenças entre os grupos apareceram principalmente nos municípios de grande porte. Nos municípios pequenos e médios, a mediana igual a zero indica que pelo menos metade das observações consideradas apresentou taxa nula.

Esses resultados não permitem concluir que municípios grandes necessariamente apresentam maior criminalidade, nem que o analfabetismo explica as diferenças observadas. A análise utiliza medianas e precisa ser interpretada considerando a concentração de zeros na distribuição.

## 4. Aplicação de Algoritmos de Machine Learning

Foram utilizados dois algoritmos de aprendizado de máquina com objetivos diferentes: um modelo de regressão para estimar taxas criminais e um algoritmo de detecção de anomalias para identificar perfis municipais atípicos.

### 4.1 HistGradientBoostingRegressor

Foi utilizado o algoritmo HistGradientBoostingRegressor, da biblioteca Scikit-learn, para modelar a relação entre as características dos municípios e a taxa de ocorrências por 100 mil habitantes.

**Variável-alvo:**

- `log1p(taxa_100k):` transformação logarítmica da taxa criminal, utilizada para reduzir a influência de valores muito elevados.

**Variáveis explicativas:**

- `taxa_analfabetismo`;
- `log_pop`;
- `uf_norm`;
- `natureza`;
- `faixa_porte`.

As variáveis categóricas foram tratadas com **OrdinalEncoder**, e o processamento foi organizado em um **Pipeline**.

**Estratégia de validação:**

Foi utilizado **GroupShuffleSplit**, separando os dados por código IBGE do município. Essa estratégia busca evitar que registros do mesmo município apareçam simultaneamente nos conjuntos de treinamento e teste.

**Resultados da avaliação:**

| Métrica | Resultado |
| :--- | :--- |
| R² na escala log1p | 0,4659 |
| RMSE na escala log1p | 0,8950 |
| MAE na escala original | 3,94 |
| RMSE na escala original | 10,18 |

O coeficiente de determinação de 0,4659 indica que o modelo conseguiu explicar aproximadamente 46,59% da variação observada na variável-alvo na escala logarítmica, considerando o conjunto de teste.

O MAE de 3,94 representa o erro absoluto médio de previsão na escala original da taxa utilizada. Já o RMSE de 10,18 penaliza mais fortemente erros de maior magnitude.

### 4.2 Importância das Variáveis por Permutação

Foi aplicada a técnica permutation_importance para avaliar quanto o desempenho do modelo diminui quando os valores de uma variável são embaralhados.

**Resultados:**

| Variável | Importância média (queda de R²) | Desvio padrão |
| :--- | :--- | :--- |
| `natureza` | 0,816023 | 0,003779 |
| `log_pop` | 0,145601 | 0,004096 |
| `uf_norm` | 0,107474 | 0,002696 |
| `taxa_analfabetismo` | 0,031323 | 0,002197 |
| `faixa_porte` | 0,000040 | 0,000030 |

A variável natureza apresentou a maior importância, indicando que a categoria da ocorrência tem grande influência na capacidade preditiva do modelo.

Em seguida aparecem log_pop e uf_norm. A taxa de analfabetismo também contribuiu para as previsões, mas com importância menor.

A variável faixa_porte apresentou contribuição praticamente nula nesta avaliação.

Esses valores representam a importância das variáveis para o modelo treinado, e não a influência causal dessas características sobre a criminalidade.

### 4.3 Isolation Forest

Foi utilizado o algoritmo **IsolationForest**, configurado com `contamination=0.03`, para identificar observações municipais consideradas atípicas.

Foram utilizadas características como:

- Taxa total de ocorrências;
- Taxa de analfabetismo;
- População, em escala logarítmica.

O algoritmo identificou perfis municipais que se diferenciam do padrão geral das observações analisadas.

Entre os dez perfis classificados como mais atípicos na saída apresentada estão municípios como Floresta do Piauí (PI), Aroeiras do Itaim (PI), Mato Grosso (PB) e Massapê do Piauí (PI).

Esses municípios apresentaram taxa total igual a zero na saída exibida, acompanhada de taxas de analfabetismo relativamente elevadas.

A identificação como anomalia não significa necessariamente que exista criminalidade elevada ou alguma irregularidade. Significa apenas que a combinação das características utilizadas pelo algoritmo é incomum em relação ao conjunto analisado.

## 5. Preparação dos Dados para o Dashboard Interativo

Na etapa final, foram preparados arquivos consolidados para utilização em uma ferramenta de visualização.

Foram salvos dois arquivos CSV no diretório outputs:

- `df_final.csv:` base integrada final, contendo 61.072 linhas e 14 colunas.
- `df_mun_natureza.csv:` base consolidada por município e natureza, contendo 61.072 linhas e 11 colunas na execução apresentada.

Foram identificadas 11 naturezas na base:

- FEMINICIDIO;
- HOMICIDIO DOLOSO;
- LESAO CORPORAL SEGUIDA DE MORTE;
- MANDADO DE PRISAO CUMPRIDO;
- MORTE NO TRANSITO OU EM DECORRENCIA DELE (EXCETO HOMICIDIO DOLOSO);
- MORTES A ESCLARECER (SEM INDICIO DE CRIME);
- MORTES NO TRANSITO;
- ROUBO SEGUIDO DE MORTE (LATROCINIO);
- SUICIDIO;
- TENTATIVA DE FEMINICIDIO;
- TENTATIVA DE HOMICIDIO.

Os arquivos preparados permitem utilizar os dados em ferramentas de visualização, utilizar filtros e construir gráficos, tabelas e filtros.
