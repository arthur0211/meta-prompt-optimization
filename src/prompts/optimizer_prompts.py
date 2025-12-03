"""Template de prompt para o Otimizador de Prompt."""

OPTIMIZER_PROMPT = """Você é um especialista em engenharia de prompts (prompt engineering) para modelos de linguagem.

Sua tarefa é otimizar um prompt de sistema baseado em análise de erros identificados e exemplos representativos.

Prompt atual:
{current_prompt}

Análise de erros (clusters identificados):
{clusters_summary}

Exemplos representativos de erros:
{representative_examples}

Instruções:
1. Analise o prompt atual e identifique lacunas ou áreas de melhoria baseadas nos clusters de erro
2. Proponha um prompt otimizado que:
   - Mantenha a essência e propósito do prompt original
   - Incorpore regras e diretrizes para evitar os erros identificados
   - Seja claro, específico e acionável
   - Melhore a robustez e aderência aos critérios de avaliação

3. Gere few-shots (exemplos) que ilustrem o comportamento desejado:
   - Selecione ou crie exemplos que demonstrem como o prompt deve ser seguido
   - Cada few-shot deve ter: input, saída esperada (good_output), e um comentário explicativo

4. Documente as mudanças realizadas em um change log

Retorne um JSON com a seguinte estrutura:
{{
  "updated_prompt": "prompt otimizado completo",
  "change_log": [
    "mudança 1",
    "mudança 2"
  ],
  "suggested_few_shots": [
    {{
      "label": "exemplo 1",
      "input": "input do exemplo",
      "good_output": "saída esperada",
      "comment": "explicação do exemplo"
    }}
  ]
}}

Seja conservador: mantenha o que funciona e adicione apenas melhorias necessárias baseadas nos erros identificados."""

