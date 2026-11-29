# Trabalho Prático Final: Análise de Dados Públicos em Larga Escala

## 1. Documentação e Dicionário de Dados

**Fontes utilizadas:**
1. **IBGE (Censo 2022):** - Pessoas de 15 anos ou mais de idade, total e alfabetizadas. Utilizada para calcular a Taxa de Alfabetização municipal (variável proxy para nível educacional).
2. **TSE (Eleições 2026):** Votação nominal por município e zona (2º Turno). Utilizada para identificar o candidato vencedor e a proporção de votos em cada município.
3. **Tabela de Correspondência TSE-IBGE:** Utilizada para cruzar as bases, convertendo o código de município do TSE para o código IBGE.

**Estrutura dos Dados Finais (`df_final`):**
- `NM_MUNICIPIO_IBGE`: Nome do município (IBGE).
- `SG_UF`: Sigla do Estado.
- `taxa_alfabetizacao`: Percentual de pessoas de 15+ anos alfabetizadas (Censo 2022).
- `NM_URNA_CANDIDATO`: Nome do candidato vencedor no município (2º turno).
- `SG_PARTIDO`: Partido do vencedor (PT ou PL).
- `proporcao_votos`: Proporção de votos que o vencedor recebeu no município.

## 2. Formulação das Perguntas de Pesquisa

Com base no cruzamento das duas fontes, formulamos as seguintes perguntas:

1. **Pergunta 1:** Existe correlação entre a taxa de alfabetização de um município e o partido político do candidato vencedor (PT ou PL) no 2º turno?
2. **Pergunta 2:** A proporção de votos do candidato vencedor é maior em municípios com alta ou baixa taxa de alfabetização?
3. **Pergunta 3:** É possível utilizar um modelo de Machine Learning (Random Forest) para prever qual partido ganhará em um município com base apenas em sua taxa de alfabetização e estado?
