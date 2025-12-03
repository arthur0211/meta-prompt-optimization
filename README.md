# Meta Prompt Optimization

Sistema de otimização de prompts usando **Gemini 3 Pro** como LLM-as-a-Judge, Miner/Relator e Otimizador.

## Funcionalidades

- 📊 **Upload de Datasets**: Suporte a CSV com diferentes formatos (ground truth, feedback humano, ou ambos)
- ⚖️ **LLM-as-a-Judge**: Avaliação estruturada de respostas com labels, severidades e evidências
- 📋 **Mineração de Padrões**: Identificação automática de clusters de erro com regras sugeridas
- 🚀 **Otimização de Prompts**: Geração automática de prompts otimizados baseados em análise de erros
- 📊 **Comparação**: Visualização de resultados antes/depois da otimização
- 📥 **Export**: Download de resultados em CSV e JSON

## Instalação

```bash
# Instalar dependências com Poetry
poetry install

# Ou com pip (criar requirements.txt primeiro)
pip install streamlit google-genai pydantic pandas pytest pytest-mock
```

## Configuração

1. Obtenha sua chave de API do Gemini em [Google AI Studio](https://ai.google.dev/)
2. Configure a chave na interface do Streamlit (sidebar)
3. Defina o experimento (nome, cenário, prompt base)

## Uso

```bash
# Executar aplicação Streamlit
poetry run streamlit run src/app.py

# Ou
streamlit run src/app.py
```

### Fluxo de Trabalho

1. **Configuração**: Defina a API key e o experimento no sidebar
2. **Dataset**: Faça upload do CSV e mapeie as colunas
3. **Avaliação**: Execute o Judge para avaliar os exemplos
4. **Relatório**: Gere clusters de erro identificados
5. **Otimização**: Otimize o prompt baseado nos clusters
6. **Comparação**: Visualize os resultados

## Estrutura do Projeto

```
meta-prompt-optimization/
├── src/
│   ├── app.py                    # Entry point Streamlit
│   ├── config.py                 # Configurações e constantes
│   ├── models/                   # Modelos Pydantic
│   │   ├── example.py
│   │   ├── judge.py
│   │   ├── cluster.py
│   │   └── prompt.py
│   ├── services/                 # Lógica de negócio
│   │   ├── gemini_client.py
│   │   ├── judge_service.py
│   │   ├── mining_service.py
│   │   ├── optimizer_service.py
│   │   └── evaluation_service.py
│   ├── prompts/                  # Templates de prompts
│   │   ├── judge_prompts.py
│   │   ├── miner_prompts.py
│   │   └── optimizer_prompts.py
│   └── ui/                       # Componentes Streamlit
│       ├── sidebar.py
│       ├── dataset_page.py
│       ├── judge_page.py
│       ├── report_page.py
│       ├── optimizer_page.py
│       └── comparison_page.py
└── tests/                        # Testes unitários
```

## Requisitos

- Python 3.10+
- Chave de API do Gemini 3 Pro
- Dependências listadas em `pyproject.toml`

## Testes

```bash
# Executar testes
poetry run pytest

# Com cobertura
poetry run pytest --cov=src tests/
```

## Cenários de Dados Suportados

1. **Cenário 1**: Ground truth sem feedback humano
   - Requer: `input`, `model_output`, `ground_truth`
   - Labels: CORRETA/INCORRETA

2. **Cenário 2**: Ground truth + feedback humano
   - Requer: `input`, `model_output`, `ground_truth`, `human_feedback`
   - Labels: ACEITÁVEL/INACEITÁVEL

3. **Cenário 3**: Apenas feedback humano
   - Requer: `input`, `model_output`, `human_feedback`
   - Labels: ADEQUADA/INADEQUADA

## Notas de Segurança

- A chave de API é armazenada apenas em memória (session_state)
- Dados não são persistidos em disco
- Ao usar a Gemini API, os dados são enviados para o Google conforme termos de serviço

## Limitações do MVP

- Não executa o modelo com prompts otimizados (apenas avalia outputs existentes)
- Comparação antes/depois é limitada aos outputs já avaliados
- Sem persistência de dados entre sessões
- Suporte apenas para CSV (não Parquet no MVP)

## Próximos Passos

- Execução real do modelo com prompts otimizados
- Suporte a Parquet e outros formatos
- Persistência em banco de dados
- Multi-tenant e autenticação
- Integração com outros provedores de LLM
