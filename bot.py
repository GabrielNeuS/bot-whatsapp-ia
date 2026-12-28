import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.tools import tool
from langchain.agents import create_agent
from langgraph.checkpoint.memory import MemorySaver

load_dotenv()

def extrair_texto(conteudo) -> str:
    """Extrai apenas o texto limpo da resposta do Gemini."""
    if isinstance(conteudo, list):
        return "".join(
            bloco.get("text", "")
            for bloco in conteudo
            if isinstance(bloco, dict)
        )
    return str(conteudo)

# 1. Tool: lê os dados da empresa
@tool
def consultar_info_empresa() -> str:
    """Consulta endereço, horários, serviços, preços e regras da clínica."""
    with open("info_empresa.txt", "r", encoding="utf-8") as f:
        return f.read()

# 2. Modelo atualizado
llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")

system_prompt = (
    "Você é o assistente virtual de atendimento via WhatsApp da clínica. "
    "Seja cordial, breve e direto (como uma mensagem real de WhatsApp). "
    "Sempre use a ferramenta `consultar_info_empresa` antes de responder sobre preços, "
    "horários, endereço ou serviços. Nunca invente informações que não estejam no arquivo. "
    "Se o cliente quiser agendar, peça o nome completo e a preferência de período."
)

# 3. Memória (no WhatsApp real, o thread_id será o telefone do cliente)
memory = MemorySaver()

# 4. Agente atualizado (parâmetro system_prompt)
agente = create_agent(
    model=llm,
    tools=[consultar_info_empresa],
    system_prompt=system_prompt,
    checkpointer=memory,
)

# 5. Teste no terminal
if __name__ == "__main__":
    config = {"configurable": {"thread_id": "cliente_teste_01"}}
    print("🤖 Bot iniciado! Digite 'sair' para encerrar.\n")

    while True:
        user_input = input("Você: ")
        if user_input.lower() in ["sair", "exit"]:
            break

        resposta = agente.invoke(
            {"messages": [("user", user_input)]},
            config=config
        )
        texto_limpo = extrair_texto(resposta["messages"][-1].content)
        print(f"Bot: {texto_limpo}\n")