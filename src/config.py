"""Configurações e constantes da aplicação."""

# Modelo Gemini
GEMINI_MODEL = "gemini-3-pro-preview"

# Limites de contexto
MAX_CONTEXT_TOKENS = 1_000_000
SAFE_CONTEXT_LIMIT = 200_000  # Limite de segurança para controlar custo

# Configurações padrão
DEFAULT_SAMPLE_SIZE = 200
MIN_SAMPLE_SIZE = 50
MAX_SAMPLE_SIZE = 500

# Thinking level para Gemini 3
THINKING_LEVEL_HIGH = "high"
THINKING_LEVEL_LOW = "low"

# Labels por cenário
SCENARIO_1_LABELS = ["CORRETA", "INCORRETA"]
SCENARIO_2_LABELS = ["ACEITÁVEL", "INACEITÁVEL"]
SCENARIO_3_LABELS = ["ADEQUADA", "INADEQUADA"]

# Severidades
SEVERITY_BLOCKING = "blocking"
SEVERITY_IMPORTANT = "important"
SEVERITY_STYLE = "style"

# Prevalências
PREVALENCE_BAIXA = "baixa"
PREVALENCE_MEDIA = "média"
PREVALENCE_ALTA = "alta"

