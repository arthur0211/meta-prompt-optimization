Abaixo está um PRD estruturado para o MVP desse sistema de otimização de prompts usando **Gemini 3 Pro** em todas as etapas e uma **UI em Streamlit** com campo para o usuário inserir sua própria chave de API.

---

## 1. Visão geral do produto

### 1.1. Problema

Equipes que usam LLMs em produção têm:

* Bases de testes (golden datasets) com:

  * apenas ground truth (sem comentário humano),
  * ground truth + feedback qualitativo,
  * apenas feedback qualitativo (sem gabarito).
* Muitas respostas erradas, inputs longos e feedback disperso.
* Processo de melhoria de prompt manual, lento e pouco mensurável.

Hoje, falta uma ferramenta simples que:

* Leia essas bases heterogêneas,
* Use LLM-as-a-Judge para estruturar feedback (labels + explicações),
* “Extraia” padrões de erro e exemplos representativos,
* Gere automaticamente novas versões de prompts mais robustas,
* Permita rodar ciclos de avaliação/otimização em loop.

### 1.2. Objetivo do MVP

Entregar uma aplicação web (Streamlit) que permita ao usuário:

1. Configurar o acesso ao **Gemini 3 Pro** (via chave de API).
2. Subir um dataset de teste com colunas mínimas (`input`, `model_output`, `ground_truth?`, `human_feedback?`).
3. Definir rapidamente o tipo de cenário (1/2/3) e o critério de avaliação (texto).
4. Rodar:

   * **LLM-as-a-Judge** (Gemini 3 Pro) para gerar labels binárias + motivos + evidências textuais.
   * Um **“Relatório” agregado** com clusters de erro, regras sugeridas e exemplos mais representativos/diversos.
   * Um **Otimizador de prompt** (também via Gemini 3 Pro) que propõe um novo prompt de sistema (e poucos few-shots).
5. Comparar base prompt vs prompt otimizado em uma amostra de validação e visualizar:

   * distribuição de labels (PASS/FAIL),
   * principais tipos de erro antes/depois.

Todos os componentes inteligentes (Judge, Miner/Relator, Otimizador) devem usar **Gemini 3 Pro** via Gemini API. O modelo oferece contexto de até 1M tokens e raciocínio avançado, o que é ideal para lidar com inputs longos e relatórios agregados. ([Google AI for Developers][1])

### 1.3. Escopo do MVP

**Incluído:**

* UI básica em Streamlit para:

  * configuração de API,
  * upload de dataset,
  * configuração de critérios de avaliação,
  * execução de um ciclo de otimização,
  * visualização de resultados.
* Backend orquestrando chamadas à Gemini API para:

  * Judge,
  * Miner/Relator,
  * Otimizador de Prompt,
  * Reavaliação.
* Suporte aos três cenários de dados (GT sem feedback, GT + feedback, feedback-only).

**Excluído (futuro):**

* Multi-tenant, autenticação de usuários, RBAC.
* Suporte integrado a outros provedores de LLM (OpenAI, Anthropic, etc.).
* Integração direta com Vertex AI / GCP IAM (usar só chave de API do Gemini para o MVP).
* Persistência em banco de dados (MVP pode usar armazenamento em arquivo/local, desde que isolado por sessão).

---

## 2. Personas e casos de uso

### 2.1. Personas

* **ML / LLM Engineer**
  Quer otimizar prompts de uma aplicação existente (RAG, classificação, scoring, etc.) usando o golden dataset que já possui.

* **Product / Risk Analyst**
  Tem um conjunto de respostas da LLM com feedback de especialistas (risco, compliance, atendimento) e quer entender padrões de erro e obter um prompt mais aderente às políticas.

### 2.2. Casos de uso principais (MVP)

1. **Otimizar prompt de classificação com ground truth (cenário 1)**

   * Upload de CSV com `input`, `model_output`, `ground_truth`.
   * Configura texto de critério (“resposta é correta se ...”).
   * Judge gera labels CORRETA/INCORRETA + explicação.
   * Miner gera clusters de erro + exemplos.
   * Otimizador propõe novo prompt.
   * Usuário compara antes/depois em subset de validação.

2. **Otimizar prompt de resposta analítica com GT + feedback humano (cenário 2)**

   * Dataset com `input`, `model_output`, `ground_truth`, `human_feedback`.
   * Judge usa GT + feedback para rotular ACEITÁVEL/INACEITÁVEL + severidade.
   * Relatório destaca erros “blocking” em políticas/compliance.
   * Otimizador incorpora essas regras no prompt.

3. **Refinar prompt de QA/assistente com apenas feedback qualitativo (cenário 3)**

   * Dataset com `input`, `model_output`, `human_feedback`.
   * Judge estrutura feedback em labels ACEITÁVEL/INACEITÁVEL + aspectos + citações.
   * Miner extrai padrões (“verbosidade”, “tom inadequado”, “não segue contexto”).
   * Otimizador ajusta prompt para estilo/tom/formato desejados.

---

## 3. Fluxo principal do usuário (E2E)

### 3.1. Step 0 – Acesso ao modelo

* Usuário abre o app Streamlit.
* No sidebar, vê seção “Configuração de LLM” com:

  * Campo para chave de API do Gemini (obtinível via Google AI Studio).([Google AI for Developers][2])
  * Campo opcional “Base URL customizada” (para uso futuro ou proxies; no MVP, apenas armazenar).
* App valida chave via chamada simples a `gemini-3-pro-preview` (ping) e mostra status.([Google AI for Developers][1])

### 3.2. Step 1 – Definir experimento

* Usuário define:

  * Nome do experimento.
  * Modelo alvo (fixo: `gemini-3-pro-preview` para todas as etapas do MVP).([Google AI for Developers][1])
  * Prompt base de sistema (texto livre, com placeholders `{input}`, `{context}`, etc.).
  * Seleção do cenário de dados:

    * [ ] 1 – Ground truth sem feedback humano
    * [ ] 2 – Ground truth + feedback humano
    * [ ] 3 – Apenas feedback humano

### 3.3. Step 2 – Upload e mapeamento de dataset

* Usuário faz upload de CSV/Parquet com colunas.
* UI pede mapeamento de colunas para campos padrão:

  * `input` (obrigatório),
  * `model_output` (obrigatório),
  * `ground_truth` (opcional),
  * `human_feedback` (opcional),
  * colunas extras como metadados.
* App valida consistência com o cenário selecionado:

  * Cenário 1: exige `ground_truth` não-nulo.
  * Cenário 2: `ground_truth` e `human_feedback` presentes.
  * Cenário 3: `human_feedback` presente, `ground_truth` opcional.

### 3.4. Step 3 – Configuração de avaliação

* Usuário define texto de critério:

  * ex.: “Uma resposta é considerada ADEQUADA se ...”
* Usuário escolhe:

  * Rótulos binários padrão (por cenário):

    * Cenário 1: CORRETA/INCORRETA,
    * Cenário 2: ACEITÁVEL/INACEITÁVEL,
    * Cenário 3: ADEQUADA/INADEQUADA.
* Usuário define:

  * Tamanho da amostra para avaliação (ex.: 100–500 exemplos).
  * Tamanho máximo do input a ser passado em cada chamada (para casos de texto muito longo; podemos sugerir limites mas confiar no contexto de 1M tokens do Gemini 3 Pro).([Google Cloud Documentation][3])

### 3.5. Step 4 – Execução de LLM-as-a-Judge

* Backend amostra N exemplos e, para cada um:

  * Monta o prompt de judge adequado (cenário 1/2/3) com:

    * input (ou snippet resumido),
    * model_output,
    * ground_truth (se houver),
    * human_feedback (se houver),
    * critérios de avaliação.
  * Chama Gemini 3 Pro via Gemini API e coleta:

    * `label` (binário),
    * `reason_short` (texto),
    * `aspect_labels` (lista),
    * `severity` (blocking/important/style),
    * evidências literais (trechos citados).
* UI mostra:

  * Tabela de amostra com input/output, label, reason, evidências (com destaque).
  * Gráficos simples (ex.: barras) com distribuição de labels e aspectos.

### 3.6. Step 5 – Relatório (Miner/Relator)

* Backend roda uma agregação:

  * Usa os outputs do judge como entrada de um prompt de “miner/relator” para Gemini:

    * clusterização de erros,
    * regras sugeridas,
    * exemplos representativos.
* UI mostra:

  * Lista de clusters: nome, severidade, prevalência (baixa/média/alta), resumo.
  * Para cada cluster:

    * tabela pequena de exemplos (ID + input snippet + output snippet + reason).

### 3.7. Step 6 – Otimização do prompt

* Backend chama Gemini 3 Pro com meta-prompt de otimizador, fornecendo:

  * prompt atual,
  * resumo do relatório (clusters, regras),
  * alguns exemplos representativos.
* Resultado:

  * `updated_prompt`,
  * `change_log` (bullets),
  * `suggested_few_shots` (lista pequena de exemplos com input/good_output).
* UI mostra:

  * Aba com diff entre prompt base e updated_prompt (por ex.: text diff side-by-side).
  * Aba com few-shots sugeridos (em tabela).

### 3.8. Step 7 – Reavaliação e comparação

* Backend:

  * Executa o prompt novo e o prompt antigo sobre uma subamostra de validação.
  * Chama novamente o Judge (Gemini) para ambos os prompts.
* UI apresenta:

  * Comparação de % de PASS/FAIL antes vs depois (gráfico).
  * Contagem por tipo de erro (aspect_labels) antes vs depois.
  * Lista de casos onde houve mudança de label (FAIL→PASS, PASS→FAIL).

---

## 4. Requisitos funcionais detalhados

### F1 – Configuração de LLM (Gemini 3 Pro)

* F1.1: Campo no sidebar para chave de API Gemini (string).
* F1.2: Teste de conexão (chamada simples ao endpoint `text` ou `chat` com `gemini-3-pro-preview`).([Google AI for Developers][1])
* F1.3: Armazenar a chave somente em memória de sessão (não persistir disco).
* F1.4: Campo opcional para “base URL” ou “projeto Vertex” para futura extensão (mas não usado no MVP).

### F2 – Gestão de experimentos

* F2.1: Criar um “experimento” com:

  * nome,
  * cenário (1/2/3),
  * prompt base,
  * timestamp.
* F2.2: Usar `st.session_state` para guardar o experimento atual (não é necessário banco).
* F2.3: Permitir duplicar o experimento alterando só prompt base.

### F3 – Ingestão de dataset

* F3.1: Upload de arquivos CSV (MVP).
* F3.2: UI de mapeamento de colunas.
* F3.3: Validações simples:

  * colunas obrigatórias,
  * tipos básicos (texto).
* F3.4: Amostra de algumas linhas para visualização.

### F4 – LLM-as-a-Judge

* F4.1: Suporte aos prompts Judge 1, 2, 3 (configurados internamente; usuário não precisa editá-los).
* F4.2: O judge deve sempre retornar JSON parsável (tratamento de erros básicos).
* F4.3: Saída armazenada por exemplo:

  * `example_id`,
  * `label`,
  * `reason_short`,
  * `aspect_labels[]`,
  * `severity`,
  * `evidence_from_output[]`,
  * `evidence_from_input[]?`,
  * `evidence_from_ground_truth[]?`,
  * `evidence_from_human_feedback[]?`.
* F4.4: UI com:

  * tabela de outputs do judge filtrável por label/aspect/severity.

### F5 – Miner/Relator

* F5.1: Prompt fixo que recebe um lote de outputs do judge e gera clusters.
* F5.2: Para MVP, podemos passar todos os outputs do judge de um experimento (confiando no 1M context do Gemini 3 Pro, mas com fallback de amostragem se atingir limite).([Google AI for Developers][1])
* F5.3: Estrutura de saída:

  * `global_clusters[]` com:

    * `name`,
    * `priority`,
    * `severity`,
    * `estimated_prevalence`,
    * `problem_summary`,
    * `rules[]`,
    * `representative_examples_ids[]`.
* F5.4: UI:

  * cards por cluster,
  * clique expandindo exemplos.

### F6 – Otimizador de prompt

* F6.1: Prompt fixo de “Editor de Prompt” (meta-prompt) usando Gemini 3 Pro.
* F6.2: Entradas:

  * prompt atual,
  * resumo do relatório (clusters, rules),
  * alguns exemplos representativos (limitar para evitar contexto excessivo).
* F6.3: Saída:

  * `updated_prompt`,
  * `change_log[]`,
  * `suggested_few_shots[]`.
* F6.4: UI:

  * diff visual (ex.: código colorido) entre base e updated_prompt,
  * exibição dos few-shots em tabela.

### F7 – Reavaliação e comparação

* F7.1: Executar judge novamente em amostra com prompt antigo e novo.
* F7.2: Agregar:

  * distribuição de labels,
  * contagem por aspect_labels.
* F7.3: UI:

  * gráficos comparativos (antes/depois),
  * lista de exemplos com mudança de label.

### F8 – Export

* F8.1: Exportar:

  * prompt atualizado (texto),
  * relatório de clusters (JSON),
  * tabela de outputs do judge (CSV).
* F8.2: Possibilidade de copiar prompt para área de transferência na UI.

---

## 5. Requisitos não-funcionais

### NFR1 – Performance

* Utilizar amostras (ex.: 200–500 exemplos) para o MVP, não a base completa.
* Aproveitar **1M de contexto** para passar relatórios relativamente grandes para o Miner e Otimizador, mas com um limite de segurança (ex.: 200k tokens por chamada para controlar custo).([Google AI for Developers][1])

### NFR2 – Custos

* Permitir configuração na UI de:

  * tamanho da amostra de avaliação,
  * número máximo de iterações de otimização (para MVP, 1 iteração).
* Avisos na UI de custo estimado com base no tamanho da amostra e média de tokens (alto nível).

### NFR3 – Segurança / Privacidade

* Não persistir chave de API em disco.
* Dados do usuário (datasets, prompts, relatórios) só em memória/local enquanto a sessão está ativa.
* Documentar que, ao usar a Gemini API, os dados são enviados para o Google conforme termos do serviço.([Google AI for Developers][2])

### NFR4 – UX / Streamlit

* Usar boas práticas de UI para GenAI apps com Streamlit (sidebars para configuração, tabs para resultados, session_state para estado).([Streamlit][4])
* Feedback claro de progresso (spinners / status logs) em etapas longas (Judge, Miner, Otimizador).

---

## 6. Arquitetura de alto nível

### 6.1. Componentes

* **UI (Streamlit)**

  * Sidebar de configuração (API, experimento).
  * Páginas/tabs:

    * Configuração & Dataset,
    * Avaliação (Judge),
    * Relatório (Miner),
    * Otimização,
    * Comparação antes/depois.

* **Módulo LLM Client (Gemini)**

  * Wrapper para chamadas à Gemini API (`gemini-3-pro-preview`), com:

    * função genérica `call_gemini(role, prompt, input_data)`.

* **Serviços de domínio**

  * `JudgeService`:

    * constrói prompts de judge por cenário,
    * itera sobre dataset,
    * parseia JSON de saída.
  * `MiningService`:

    * agrega outputs do judge,
    * faz chamada única a Gemini para clusters.
  * `PromptOptimizerService`:

    * chama meta-prompt editor,
    * retorna updated_prompt e few-shots.
  * `EvaluationService`:

    * reavalia antes/depois
    * computa métricas de comparação.

* **Armazenamento (MVP)**

  * Objetos em memória no `st.session_state`:

    * dataset,
    * outputs do judge,
    * clusters,
    * prompt base e atualizado.

---

## 7. Modelo de dados (lógico)

### 7.1. ExampleRecord

```json
{
  "id": "string",
  "input": "string",
  "model_output": "string",
  "ground_truth": "string|null",
  "human_feedback": "string|null",
  "metadata": {...}
}
```

### 7.2. JudgeOutput

```json
{
  "example_id": "string",
  "label": "CORRETA|INCORRETA|ACEITÁVEL|INACEITÁVEL|ADEQUADA|INADEQUADA",
  "reason_short": "string",
  "aspect_labels": ["factualidade", "completude", "tom", ...],
  "severity": "blocking|important|style",
  "evidence_from_output": ["string"],
  "evidence_from_input": ["string"],
  "evidence_from_ground_truth": ["string"],
  "evidence_from_human_feedback": ["string"]
}
```

### 7.3. ErrorCluster

```json
{
  "name": "string",
  "priority": 1-5,
  "severity": "blocking|important|style",
  "estimated_prevalence": "baixa|média|alta",
  "problem_summary": "string",
  "rules": ["string"],
  "representative_example_ids": ["string"]
}
```

### 7.4. PromptVersion

```json
{
  "version_id": "string",
  "prompt_text": "string",
  "origin": "base|optimized",
  "change_log": ["string"],
  "few_shots": [
    {
      "label": "string",
      "input": "string",
      "good_output": "string",
      "comment": "string"
    }
  ]
}
```

---

## 8. Roadmap pós-MVP (alto nível)

* Suporte a múltiplos provedores de LLM (OpenAI, Anthropic) configuráveis na UI.
* Persistência em banco (Postgres/Firestore) com histórico de experimentos.
* Integração com Vertex AI / Google Cloud IAM (em vez de chave de API simples).([Google Cloud Documentation][3])
* Suporte a múltiplas métricas e múltiplos judges por experimento (factualidade, tom, compliance, etc.).
* Loop automático de múltiplas iterações de otimização (GPO-like), com stopping criteria.

---

[1]: https://ai.google.dev/gemini-api/docs/gemini-3?utm_source=chatgpt.com "Gemini 3 Developer Guide | Gemini API"
[2]: https://ai.google.dev/gemini-api/docs?utm_source=chatgpt.com "Gemini API Docs - Google AI for Developers"
[3]: https://docs.cloud.google.com/vertex-ai/generative-ai/docs/models/gemini/3-pro?utm_source=chatgpt.com "Gemini 3 Pro | Generative AI on Vertex AI"
[4]: https://discuss.streamlit.io/t/best-practices-for-building-genai-apps-with-streamlit/113364?utm_source=chatgpt.com "Best Practices for Building GenAI Apps with Streamlit"
