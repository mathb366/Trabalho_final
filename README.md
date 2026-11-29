# Trabalho Prático Final: Análise Integrada de Segurança Pública e Alfabetização no Brasil
**Disciplina:** Ferramentas para Data Science (DCOMP / UFSJ)  
**Professora:** Prof.ª Carolina Xavier  

---

## 1. Origem, Estrutura, Limpeza, Integração e Dicionário das Bases

### 1.1 Origem e Estrutura das Fontes Brutas
1. **Segurança Pública Municipal (`crime_brasil_municipal_2015_2025.csv`)**
   - **Origem:** Registros administrativos de ocorrências criminais municipais (SINESP / Base dos Dados).
   - **Granularidade:** Mensal (`ano_mes`) por município (`codigo_ibge`) e tipificação criminal (`natureza`).
   - **Estrutura:** Base de larga escala lida em blocos (*chunks* de 250 mil linhas), com `[preencher: X]` linhas e `[preencher: Y]` colunas brutas, consolidada anualmente por `(codigo_ibge, ano, natureza)`.

2. **Tabela de Correspondência TSE ↔ IBGE (`municipio_tse_ibge.csv`)**
   - **Origem:** Tribunal Superior Eleitoral (TSE) — Cadastro oficial de municípios brasileiros.
   - **Estrutura:** Arquivo delimitado por `;` com codificação `latin1` (`5571 x 10` na leitura bruta), contendo os códigos oficiais do TSE (`CD_MUNICIPIO_TSE`) e do IBGE (`CD_MUNICIPIO_IBGE`, 7 dígitos), além das siglas e nomes oficiais das UFs e municípios. Atua como tabela ponte para padronizar chaves geográficas.

3. **Alfabetização por Município — Censo Demográfico 2022 (`tabela_alfabetizacao.csv`)**
   - **Origem:** Instituto Brasileiro de Geografia e Estatística (IBGE) — Sistema SIDRA (Tabela 9542: *Pessoas de 15 anos ou mais de idade, total e as alfabetizadas, por sexo, cor ou raça e grupos de idade*).
   - **Estrutura:** Arquivo delimitado por `;` com metadados nas 5 primeiras linhas (`44585 x 6` na leitura bruta) e identificação municipal no formato `"Município (UF)"`.

### 1.2 Limpeza, Padronização e Integração
- **Tratamento de nulos e tipos:** Conversão numérica segura com `pd.to_numeric(..., errors="coerce")`, filtragem de populações válidas (`populacao > 0`), padronização de códigos IBGE com 7 dígitos (`str.zfill(7)`), conversão de códigos/anos inteiros e limpeza textual (`str.upper().str.strip()`, remoção de acentos e caracteres extras).
- **Normalização de chaves:** Padronização de chaves geográficas (`codigo_ibge` e chave normalizada `Município + UF`) e extração do `ano` a partir de `ano_mes`.
- **Junção e agregação:** Integração das fontes via `merge` e consolidação das ocorrências criminais por `(codigo_ibge, ano, natureza)`, com cálculo de taxas por 100 mil habitantes e auditoria de valores ausentes ao final.
- **Nota metodológica temporal:** Como a alfabetização provém do **Censo 2022** e a série criminal abrange **2015–2025**, a taxa de analfabetismo é tratada como indicador estrutural/transversal no cruzamento, sem assumir causalidade direta ano a ano fora do período censitário.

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

- **Estatísticas descritivas e *outliers*:** As taxas criminais municipais apresentam forte assimetria positiva (`skew > 0`), cauda longa/curtose elevada e presença relevante de *outliers* superiores identificados pelo critério de IQR (`Q1 - 1,5*IQR` e `Q3 + 1,5*IQR`), tornando a **mediana** e o **IQR** mais representativos do comportamento típico municipal do que a média e o desvio padrão isolados.
- **Escolha dos testes não paramétricos (`scipy.stats`):** O teste de normalidade (`stats.normaltest`) rejeitou a hipótese de normalidade (`p < 0,05`), justificando o uso de **Spearman (`stats.spearmanr`)** para correlações monotônicas e **Mann-Whitney U (`stats.mannwhitneyu`)** para comparar dois grupos independentes sem exigir normalidade ou variâncias iguais.

---

## 3. Perguntas de Pesquisa e Respostas

### Pergunta 1 (Educação vs. Criminalidade Violenta e Patrimonial)
*Existe correlação estatisticamente significativa entre a taxa de analfabetismo municipal (Censo 2022) e as taxas de ocorrências por 100 mil habitantes de crimes violentos (Homicídio, Roubo) e patrimoniais (Furto, Estelionato)?*

- **Evidências quantitativas:**
  - **Homicídio:** $\rho = [preencher]$, $p = [preencher]$ ($n = [preencher]$).
  - **Roubo:** $\rho = [preencher]$, $p = [preencher]$ ($n = [preencher]$).
  - **Furto:** $\rho = [preencher]$, $p = [preencher]$ ($n = [preencher]$).
  - **Estelionato:** $\rho = [preencher]$, $p = [preencher]$ ($n = [preencher]$).
- **Interpretação:** `[preencher: explicar direção e magnitude das correlações de Spearman para crimes violentos vs. patrimoniais, destacando quais são estatisticamente significativas (p < 0,05) e reforçando que correlação não implica causalidade, podendo refletir urbanização, subnotificação ou dinâmicas socioeconômicas associadas.]`
- **Visualização:** Gráfico de dispersão com tendência / *heatmap* de correlação de Spearman gerado no notebook (`fig_p1_correlacoes.png`).

---

### Pergunta 2 (Perfil Criminal entre Grupos Educacionais)
*Há diferença estatisticamente significativa nas taxas de estelionato e crimes violentos entre municípios acima e abaixo da mediana nacional de analfabetismo?*

- **Evidências quantitativas:**
  - **Estelionato:** Mediana acima da mediana = `[preencher]` vs. abaixo = `[preencher]`; $U = [preencher]$, $p = [preencher]$.
  - **Crimes violentos (Homicídio / Roubo):** `[preencher: medianas de cada grupo e estatísticas U e p-valor do teste de Mann-Whitney]`.
- **Interpretação:** `[preencher: indicar se há diferença estatisticamente significativa (p < 0,05) entre os grupos, qual grupo apresenta maior mediana e o que isso sugere em termos de padrão territorial e registro/incidência dos crimes.]`
- **Visualização:** *Boxplots* / *violin plots* comparando os dois grupos de analfabetismo (`fig_p2_grupos_analfabetismo.png`).

---

### Pergunta 3 (Dinâmica Temporal e Porte Populacional)
*Como a evolução temporal das ocorrências criminais se comporta em municípios de diferentes portes populacionais e níveis de alfabetização ao longo da série histórica?*

- **Evidências quantitativas:**
  - **Período analisado:** `[preencher: ex. 2015 a 2025]`.
  - **Comportamento por porte populacional:** `[preencher: destacar trajetórias e níveis de taxa/ocorrências entre portes populacionais ao longo dos anos]`.
  - **Comportamento por nível de alfabetização:** `[preencher: comparar a evolução anual entre grupos de alfabetização e apontar pontos de inflexão relevantes na série]`.
- **Interpretação:** `[preencher: sintetizar como porte populacional e condição educacional estrutural moldam diferentes trajetórias temporais ao longo da série histórica, sem atribuir causalidade direta sem controles adicionais.]`
- **Visualização:** Séries temporais facetadas/agrupadas por porte populacional e nível de alfabetização (`fig_p3_serie_temporal.png`).
