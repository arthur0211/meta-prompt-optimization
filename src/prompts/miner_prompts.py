"""Template de prompt para o Miner/Relator."""

MINER_PROMPT = """Você é um analista especializado em mineração de padrões de erro em respostas de modelos de linguagem.

Sua tarefa é analisar uma coleção de avaliações (outputs do Judge) e identificar clusters de erros, padrões comuns e regras sugeridas.

Avaliações fornecidas:
{judge_outputs_summary}

Instruções:
1. Identifique clusters de erros comuns (agrupe erros similares)
2. Para cada cluster, determine:
   - Nome descritivo do cluster
   - Prioridade (1-5, onde 5 é mais crítico)
   - Severidade (blocking, important, style)
   - Prevalência estimada (baixa, média, alta)
   - Resumo do problema
   - Regras sugeridas para evitar esse tipo de erro
   - IDs dos exemplos mais representativos (diversos e ilustrativos)

3. Foque em padrões que podem ser corrigidos através de melhorias no prompt
4. Priorize clusters com maior impacto (severidade blocking ou important)
5. Selecione exemplos representativos que mostrem claramente o padrão do erro

Retorne um JSON com a seguinte estrutura:
{{
  "global_clusters": [
    {{
      "name": "nome do cluster",
      "priority": 1-5,
      "severity": "blocking" | "important" | "style",
      "estimated_prevalence": "baixa" | "média" | "alta",
      "problem_summary": "resumo do problema",
      "rules": ["regra 1", "regra 2"],
      "representative_example_ids": ["id1", "id2", "id3"]
    }}
  ]
}}

Seja específico e acionável nas regras sugeridas."""

