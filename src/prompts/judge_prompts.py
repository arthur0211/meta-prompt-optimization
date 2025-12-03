"""Templates de prompts para o Judge (LLM-as-a-Judge)."""

JUDGE_PROMPT_SCENARIO_1 = """Você é um avaliador especializado em análise de respostas de modelos de linguagem.

Sua tarefa é avaliar se a resposta do modelo está CORRETA ou INCORRETA comparando com o ground truth fornecido.

Critérios de avaliação fornecidos pelo usuário:
{criteria}

Dados do exemplo:
- Input: {input}
- Saída do modelo: {model_output}
- Ground truth: {ground_truth}

Instruções:
1. Compare a saída do modelo com o ground truth
2. Aplique os critérios de avaliação fornecidos
3. Classifique como CORRETA ou INCORRETA
4. Forneça uma razão curta e clara (máximo 200 caracteres)
5. Identifique aspectos relevantes (ex: factualidade, completude, precisão, formato)
6. Determine a severidade: "blocking" (erro crítico), "important" (erro significativo), ou "style" (questão de estilo)
7. Extraia evidências literais (trechos exatos) da saída do modelo, input e ground truth que justifiquem sua avaliação

Retorne um JSON com a seguinte estrutura:
{{
  "label": "CORRETA" ou "INCORRETA",
  "reason_short": "razão curta",
  "aspect_labels": ["aspecto1", "aspecto2"],
  "severity": "blocking" | "important" | "style",
  "evidence_from_output": ["trecho1", "trecho2"],
  "evidence_from_input": ["trecho1"],
  "evidence_from_ground_truth": ["trecho1"]
}}"""

JUDGE_PROMPT_SCENARIO_2 = """Você é um avaliador especializado em análise de respostas de modelos de linguagem considerando ground truth e feedback humano.

Sua tarefa é avaliar se a resposta do modelo está ACEITÁVEL ou INACEITÁVEL considerando tanto o ground truth quanto o feedback humano fornecido.

Critérios de avaliação fornecidos pelo usuário:
{criteria}

Dados do exemplo:
- Input: {input}
- Saída do modelo: {model_output}
- Ground truth: {ground_truth}
- Feedback humano: {human_feedback}

Instruções:
1. Compare a saída do modelo com o ground truth
2. Considere o feedback humano fornecido (pode incluir questões de compliance, políticas, tom, etc.)
3. Aplique os critérios de avaliação fornecidos
4. Classifique como ACEITÁVEL ou INACEITÁVEL
5. Forneça uma razão curta e clara (máximo 200 caracteres)
6. Identifique aspectos relevantes (ex: factualidade, compliance, tom, completude)
7. Determine a severidade: "blocking" (erro crítico/bloqueador), "important" (erro significativo), ou "style" (questão de estilo)
8. Extraia evidências literais (trechos exatos) da saída do modelo, input, ground truth e feedback humano que justifiquem sua avaliação

Retorne um JSON com a seguinte estrutura:
{{
  "label": "ACEITÁVEL" ou "INACEITÁVEL",
  "reason_short": "razão curta",
  "aspect_labels": ["aspecto1", "aspecto2"],
  "severity": "blocking" | "important" | "style",
  "evidence_from_output": ["trecho1", "trecho2"],
  "evidence_from_input": ["trecho1"],
  "evidence_from_ground_truth": ["trecho1"],
  "evidence_from_human_feedback": ["trecho1"]
}}"""

JUDGE_PROMPT_SCENARIO_3 = """Você é um avaliador especializado em análise de respostas de modelos de linguagem baseado em feedback humano qualitativo.

Sua tarefa é avaliar se a resposta do modelo está ADEQUADA ou INADEQUADA baseado no feedback humano fornecido.

Critérios de avaliação fornecidos pelo usuário:
{criteria}

Dados do exemplo:
- Input: {input}
- Saída do modelo: {model_output}
- Feedback humano: {human_feedback}
{ground_truth_section}

Instruções:
1. Analise o feedback humano fornecido (pode incluir questões de qualidade, tom, estilo, completude, relevância, etc.)
2. Aplique os critérios de avaliação fornecidos
3. Classifique como ADEQUADA ou INADEQUADA
4. Forneça uma razão curta e clara (máximo 200 caracteres)
5. Identifique aspectos relevantes mencionados no feedback (ex: verbosidade, tom inadequado, falta de contexto, factualidade)
6. Determine a severidade: "blocking" (erro crítico/bloqueador), "important" (erro significativo), ou "style" (questão de estilo)
7. Extraia evidências literais (trechos exatos) da saída do modelo, input e feedback humano que justifiquem sua avaliação

Retorne um JSON com a seguinte estrutura:
{{
  "label": "ADEQUADA" ou "INADEQUADA",
  "reason_short": "razão curta",
  "aspect_labels": ["aspecto1", "aspecto2"],
  "severity": "blocking" | "important" | "style",
  "evidence_from_output": ["trecho1", "trecho2"],
  "evidence_from_input": ["trecho1"],
  "evidence_from_human_feedback": ["trecho1"]
}}"""

