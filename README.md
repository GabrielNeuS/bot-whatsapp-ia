# Bot de Atendimento WhatsApp com IA (Protótipo)

Protótipo de agente de atendimento automatizado para negócios locais (exemplo: clínica odontológica), construído com **LangChain**, **LangGraph** e **LangSmith**.

## Funcionalidades
- Consulta dinâmica à base de conhecimento (`info_empresa.txt`) via Tool.
- Memória de conversa por usuário (`thread_id`) utilizando `MemorySaver` do LangGraph.
- Regras rígidas de atendimento (não inventa preços ou serviços fora da base).
- Monitoramento e auditoria de conversas com LangSmith.

## Tecnologias
- Python
- LangChain & LangGraph
- Google Gemini API (`gemini-3.5-flash-lite`)
- LangSmith
- python-dotenv

## Como executar
1. Clone o repositório e crie um ambiente virtual:
   ```bash
   python -m venv venv