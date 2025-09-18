"""
crew_melhor_desenho.py

Sistema multiagente usando CrewAI para o tema:
"Melhor desenho animado de todos os tempos"

Fluxo:
1) Curador cria lista dos 10 melhores desenhos.
2) Analista avalia e define um top-3.
3) Redator escreve um artigo defendendo o melhor e cria um roteiro curto promocional.

Saídas:
- outputs/curadoria.md
- outputs/analise.json
- outputs/artigo.md
- outputs/roteiro.txt

Antes de executar:
1) Instale dependências:
   pip install crewai langchain-google-genai
"""

from crewai import Agent, Task, Crew, Process, LLM
import os
import sys
import json

# ---------------------------
# Configuração da chave LLM
# ---------------------------
API_KEY = os.environ.get("GOOGLE_API_KEY")
if not API_KEY:
    sys.exit(
        "ERRO: variável de ambiente GOOGLE_API_KEY não encontrada.\n"
        "Defina sua chave Gemini antes de executar. Ex:\n"
        "  export GOOGLE_API_KEY=\"SUA_CHAVE_AQUI\"  (Linux/macOS)\n"
        "  $env:GOOGLE_API_KEY=\"SUA_CHAVE_AQUI\"   (PowerShell)\n"
    )

# Inicializa o LLM
llm = LLM(
    model="gemini/gemini-2.0-flash-lite",
    verbose=True,
    temperature=0.35,
    api_key=API_KEY
)

# ---------------------------
# Definição dos agentes
# ---------------------------

curador = Agent(
    role="Curador de Conteúdo (Desenhos)",
    goal="Pesquisar e listar os 10 melhores desenhos animados considerados por críticos e público.",
    backstory="Bibliotecário cultural e curador de mídia especializado em produções audiovisuais.",
    verbose=True,
    llm=llm
)

analista = Agent(
    role="Analista Crítico",
    goal="Avaliar os 10 desenhos, atribuir notas e definir um top-3.",
    backstory="Crítico cultural acostumado a avaliar animações com critérios técnicos e artísticos.",
    verbose=True,
    llm=llm
)

redator = Agent(
    role="Redator / Narrador",
    goal="Escrever um artigo defendendo o melhor desenho e criar um roteiro curto promocional.",
    backstory="Jornalista e roteirista com experiência em cultura pop e escrita criativa.",
    verbose=True,
    llm=llm
)

# ---------------------------
# Definição das tasks
# ---------------------------

tarefa_curadoria = Task(
    description=(
        "Criar lista com os 10 melhores desenhos animados. "
        "Inclua ano de estreia, criador(es), país e justificativa curta."
    ),
    expected_output="Lista em Markdown com 10 itens, cada um com metadados e justificativa.",
    agent=curador
)

tarefa_analise = Task(
    description=(
        "Avaliar cada desenho com notas (0-10) em roteiro, direção, animação, impacto cultural, trilha sonora. "
        "Calcular médias e indicar top-3."
    ),
    expected_output="JSON com notas, médias, ranking e justificativa do top-3.",
    agent=analista
)

tarefa_artigo = Task(
    description=(
        "Com base no top-3, escrever artigo de opinião em PT-BR (700-1000 palavras) "
        "defendendo o melhor desenho de todos os tempos."
    ),
    expected_output="Artigo de opinião em Markdown.",
    agent=redator
)

tarefa_roteiro = Task(
    description=(
        "Criar roteiro curto estilo 'trailer' (1 página) promovendo o desenho escolhido. "
        "Inclua descrição de cenas, falas/locução e música."
    ),
    expected_output="Texto simples do roteiro.",
    agent=redator
)

# ---------------------------
# Execução da crew
# ---------------------------

crew = Crew(
    agents=[curador, analista, redator],
    tasks=[tarefa_curadoria, tarefa_analise, tarefa_artigo, tarefa_roteiro],
    process=Process.sequential,
    verbose=True
)

# Execução
resultados = crew.kickoff()

# ---------------------------
# Salvando saídas em arquivos
# ---------------------------
os.makedirs("outputs", exist_ok=True)

def salvar_arquivo(path, conteudo, modo="w"):
    with open(path, modo, encoding="utf-8") as f:
        f.write(conteudo)

# Tentativa de separar outputs por agente
if isinstance(resultados, dict):
    if "Curador de Conteúdo (Desenhos)" in resultados:
        salvar_arquivo("outputs/curadoria.md", resultados["Curador de Conteúdo (Desenhos)"])
    if "Analista Crítico" in resultados:
        try:
            data = json.loads(resultados["Analista Crítico"])
            salvar_arquivo("outputs/analise.json", json.dumps(data, indent=2, ensure_ascii=False))
        except Exception:
            salvar_arquivo("outputs/analise.json", resultados["Analista Crítico"])
    if "Redator / Narrador" in resultados:
        salvar_arquivo("outputs/artigo.md", resultados["Redator / Narrador"])
        salvar_arquivo("outputs/roteiro.txt", resultados["Redator / Narrador"], modo="a")
else:
    salvar_arquivo("outputs/resultados.txt", str(resultados))

print("\n===== Execução concluída! Resultados salvos na pasta 'outputs/' =====")
