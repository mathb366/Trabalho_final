# Documentação de Dados e Dicionário

Este documento descreve a origem, a estrutura e o dicionário de dados das fontes utilizadas no projeto, bem como o processo de integração realizado para responder às perguntas de pesquisa.

## 1. Fontes de Dados

Para a realização deste trabalho, foram utilizadas três fontes de dados públicas oficiais:

1. **IBGE (Instituto Brasileiro de Geografia e Estatística):** Dados de alfabetização provenientes do Censo Demográfico de 2022.
2. **TSE (Tribunal Superior Eleitoral):** Resultados da votação por município e zona referentes ao 2º turno das Eleições Gerais de 2026.
3. **Tabela de Correspondência TSE-IBGE:** Arquivo auxiliar que mapeia os códigos de municípios utilizados pelo TSE para os códigos oficiais do IBGE.

---

## 2. Dicionário de Dados

### 2.1. Fonte 1: IBGE (Tabela 9542 - Censo 2022)
**Arquivo original:** `tabela_alfabetizacao.csv`
**Descrição:** Contém o total de pessoas de 15 anos ou mais de idade e quantas dessas são alfabetizadas, segmentadas por município, sexo, cor/raça e faixa etária.

| Coluna Original | Tipo | Descrição |
| :--- | :--- | :--- |
| `Brasil e Município` | Texto | Nome do município e sigla da UF (ex: "Alta Floresta D'Oeste (RO)"). |
| `Cor ou raça` | Texto | Categoria de cor/raça (Filtrado apenas "Total"). |
| `Idade` | Texto | Faixa etária (Filtrado apenas "Total" para pegar 15+ anos). |
| `Total` | Numérico | Total de pessoas naquela categoria. |
| `Alfabetizadas` | Numérico | Total de pessoas alfabetizadas. |
| `Não alfabetizadas`| Numérico | Total de pessoas não alfabetizadas (valores "-" indicam sigilo estatístico). |

**Variável Derivada (Criada no Pipeline):**
- `taxa_alfabetizacao`: Calculada como `(Alfabetizadas / Total) * 100`.

### 2.2. Fonte 2: TSE (Eleições 2026 - 2º Turno)
**Arquivo original:** `votacao_candidato_munzona_2026_BR.csv`
**Descrição:** Dados brutos de votação nominal. Para este projeto, foram filtrados apenas os registros do cargo de Presidente (`CD_CARGO == 1`) no 2º Turno (`NR_TURNO == 2`).

| Coluna Original | Tipo | Descrição |
| :--- | :--- | :--- |
| `CD_MUNICIPIO` | Numérico | Código interno do município no TSE. |
| `NM_URNA_CANDIDATO` | Texto | Nome de urna do candidato (ex: "LULA", "FLAVIO BOLSONARO"). |
| `SG_PARTIDO` | Texto | Sigla do partido (ex: "PT", "PL"). |
| `QT_VOTOS_NOMINAIS` | Numérico | Quantidade de votos recebidos pelo candidato naquele município. |

### 2.3. Fonte 3: Tabela de Correspondência TSE ↔ IBGE
**Arquivo original:** `municipio_tse_ibge.csv`
**Descrição:** Dicionário que permite cruzar as bases do TSE e do IBGE, garantindo a integridade geográfica.

| Coluna Original | Tipo | Descrição |
| :--- | :--- | :--- |
| `CD_MUNICIPIO_TSE` | Numérico | Código do município no TSE. |
| `CD_MUNICIPIO_IBGE`| Numérico | Código oficial do município no IBGE. |
| `NM_MUNICIPIO_IBGE`| Texto | Nome oficial do município no IBGE. |
| `SG_UF` | Texto | Sigla do Estado. |

---

## 3. Estrutura da Base Final Integrada (`df_final`)

Após o pipeline de limpeza e integração, a base final possui uma granularidade municipal (uma linha por município) com as seguintes colunas:

| Coluna Final | Tipo | Descrição |
| :--- | :--- | :--- |
| `NM_MUNICIPIO_IBGE` | Texto | Nome do município (IBGE). |
| `SG_UF` | Texto | Sigla do Estado. |
| `taxa_alfabetizacao` | Float | Taxa de alfabetização (%) calculada pelo IBGE. |
| `CD_MUNICIPIO_TSE` | Numérico | Código TSE do município (para rastreabilidade). |
| `CD_MUNICIPIO_IBGE`| Numérico | Código IBGE do município (chave primária da base final). |
| `NM_URNA_CANDIDATO` | Texto | Nome do candidato vencedor no município. |
| `SG_PARTIDO` | Texto | Partido do vencedor (PT ou PL). |
| `proporcao_votos` | Float | Percentual de votos (0 a 1) obtido pelo candidato vencedor no município. |

---

## 4. Processo de Integração (Pipeline de Merge)

A integração foi realizada em três etapas principais utilizando a biblioteca `pandas`:

1. **Normalização das Chaves:**
   Como o IBGE não disponibilizava o código do município no formato original, foi necessário extrair o nome e a UF do campo de texto (ex: `"Alta Floresta D'Oeste (RO)"`) e aplicar uma função de normalização (remoção de acentos, conversão para maiúsculas) para garantir que os nomes correspondessem perfeitamente aos da tabela de correspondência.

2. **Merge 1 (Educação + Correspondência):**
   Cruzamento entre a tabela do IBGE e a tabela de correspondência usando `Nome Normalizado + UF`. Resultado: Base educacional agora possui o `CD_MUNICIPIO_IBGE`.

3. **Processamento Eleitoral:**
   Agrupamento dos dados brutos do TSE por município e candidato para somar os votos. Em seguida, utilizou-se a função `idxmax()` para identificar o candidato vencedor em cada município e calcular sua proporção de votos.

4. **Merge 2 (Vencedores + Correspondência):**
   Cruzamento do resultado eleitoral (que usava o código TSE) com a tabela de correspondência para trazer o `CD_MUNICIPIO_IBGE`.

5. **Merge 3 (Base Final):**
   Cruzamento final (Inner Join) entre a base de educação e a base de vencedores eleitorais utilizando o `CD_MUNICIPIO_IBGE` como chave primária.

**Tratamento de Ausentes:**
- Valores nulos (`NaN`) na coluna de alfabetização foram removidos. 
- Municípios que não possuíam correspondência entre as bases (ex: criados recentemente ou com erros de digitação na origem) foram automaticamente descartados pelo `Inner Join`, garantindo a qualidade analítica.
