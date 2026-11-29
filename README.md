# Trabalho Prático Final: Análise Integrada de Segurança Pública e Alfabetização no Brasil
**Disciplina:** Ferramentas para Data Science (DCOMP / UFSJ)  
**Professora:** Prof.ª Carolina Xavier  

---

## 1. Origem, Estrutura e Dicionário das Bases de Dados

1. **Segurança Pública Municipal (`crime_brasil_municipal_2015_2025.csv`)**
   * **Origem:** Registros administrativos de ocorrências criminais municipais (SINESP / Base dos Dados).
   * **Granularidade:** Mensal (`ano_mes`) por município (`codigo_ibge`) e tipificação criminal (`natureza`).
   * **Estrutura:** Base de larga escala processada em blocos (*chunks* de 250 mil linhas) e agregada anualmente para viabilizar o cruzamento.

2. **Tabela de Correspondência TSE ↔ IBGE (`municipio_tse_ibge.csv`)**
   * **Origem:** Tribunal Superior Eleitoral (TSE) — Cadastro oficial de municípios brasileiros.
   * **Estrutura:** Arquivo delimitado por `;` com codificação `latin1`, contendo os códigos oficiais do TSE (`CD_MUNICIPIO_TSE`) e do IBGE (`CD_MUNICIPIO_IBGE`, 7 dígitos), além das siglas e nomes oficiais das UFs e municípios. Atua como tabela ponte para padronizar chaves geográficas.

3. **Alfabetização por Município — Censo Demográfico 2022 (`tabela_alfabetizacao.csv`)**
   * **Origem:** Instituto Brasileiro de Geografia e Estatística (IBGE) — Sistema SIDRA (Tabela 9542: *Pessoas de 15 anos ou mais de idade, total e as alfabetizadas, por sexo, cor ou raça e grupos de idade*).
   * **Estrutura:** Arquivo delimitado por `;` com metadados nas 5 primeiras linhas e identificação municipal no formato `"Município (UF)"`.

---

## 2. Perguntas de Pesquisa Formuladas
1. **Pergunta 1 (Educação vs. Criminalidade Violenta e Patrimonial):** *Existe correlação estatisticamente significativa entre a taxa de analfabetismo municipal (Censo 2022) e as taxas de ocorrências por 100 mil habitantes de crimes violentos (Homicídio, Roubo) e patrimoniais (Furto, Estelionato)?*
2. **Pergunta 2 (Perfil Criminal entre Grupos Educacionais):** *Há diferença estatisticamente significativa nas taxas de estelionato e crimes violentos entre municípios acima e abaixo da mediana nacional de analfabetismo?*
3. **Pergunta 3 (Dinâmica Temporal e Porte Populacional):** *Como a evolução temporal das ocorrências criminais se comporta em municípios de diferentes portes populacionais e níveis de alfabetização ao longo da série histórica?*
