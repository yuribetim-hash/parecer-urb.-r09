import streamlit as st

# -------------------------
# LOGIN
# -------------------------
usuarios = {
    "admin": "1234",
    "analista": "abcd"
}

def tela_login():
    st.title("Login do Sistema")

    usuario = st.text_input("Usuário")
    senha = st.text_input("Senha", type="password")

    if st.button("Entrar"):
        if usuario in usuarios and usuarios[usuario] == senha:
            st.session_state["logado"] = True
            st.session_state["usuario"] = usuario
            st.rerun()
        else:
            st.error("Usuário ou senha inválidos")

if "logado" not in st.session_state:
    st.session_state["logado"] = False

if not st.session_state["logado"]:
    tela_login()
    st.stop()

st.sidebar.write(f"👤 Usuário: {st.session_state['usuario']}")
if st.sidebar.button("Sair"):
    st.session_state["logado"] = False
    st.rerun()

# -------------------------
# IMPORTAÇÕES
# -------------------------
from docxtpl import DocxTemplate
from io import BytesIO
from datetime import datetime

# -------------------------
# PERGUNTAS
# -------------------------
perguntas = [
    {
        "id": "aceite_prazo",
        "pergunta": "Aceite Urbanístico deferido dentro do prazo?",
        "opcoes": ["Sim", "Não"],
        "regras": {
            "Não": {
                "texto": "Apresentar Aceite urbanístico aprovado, dentro do prazo de validade."
            }
        }
    },
    {
        "id": "alteracao_lotes",
        "pergunta": "Alterou a quantidade de lotes aprovado no Aceite urbanístico?",
        "opcoes": ["Não", "Sim"],
        "regras": {
            "Sim": {
                "texto": "Deverá retornar à análise do aceite urbanístico para compatibilização do empreendimento. Obs¹ – verificar compatibilidade dos projetos de redes de água, esgoto, drenagem, licenciamento ambiental e acesso viário."
            }
        }
    }
]

# -------------------------
# FUNÇÕES
# -------------------------
def definir_conclusao(respostas):
    for p in perguntas:
        if respostas[p["id"]] in p.get("regras", {}):
            return "DESFAVORÁVEL"
    return "FAVORÁVEL"


def gerar_docx_template(dados, respostas, observacoes, conclusao, analista, matricula, setor):

    doc = DocxTemplate("modelo_parecer.docx")

    # -------------------------
    # INCONFORMIDADES
    # -------------------------
    lista = []
    contador = 1

    for p in perguntas:
        resposta = respostas[p["id"]]

        if resposta in p.get("regras", {}):
            regra = p["regras"][resposta]
            obs = observacoes[p["id"]]

            texto = f"{contador}. {regra['texto']}"

            if obs.strip() != "":
                texto += f"\n   Observação: {obs}"

            lista.append(texto)
            contador += 1

    if not lista:
        lista.append("Não foram identificadas inconformidades.")

    inconformidades_texto = "\n".join(lista)

    # -------------------------
    # DATA AUTOMÁTICA
    # -------------------------
    data_atual = datetime.now().strftime("%d/%m/%Y")

    # -------------------------
    # CONTEXTO
    # -------------------------
    context = {
        "protocolo": dados["protocolo"],
        "tipo": dados["tipo"],
        "interessado": dados["interessado"],
        "n_lotes": dados["n_lotes"],
        "inconformidades": inconformidades_texto,
        "conclusao": conclusao,
        "data": data_atual,
        "analista": analista,
        "matricula": matricula,
        "setor": setor
    }

    doc.render(context)

    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)

    return buffer


# -------------------------
# INTERFACE
# -------------------------
st.title("Gerador de Parecer Urbanístico")

st.header("Dados do Empreendimento")

protocolo = st.text_input("N° Protocolo")
tipo = st.selectbox("Tipo do Empreendimento", ["Loteamento", "Condomínio fechado de lotes"])
interessado = st.text_input("Nome do Requerente/Interessado")
n_lotes = st.number_input("Número de Lotes", min_value=1)

st.header("Dados do Analista")

analista = st.text_input("Nome do Analista")
matricula = st.text_input("Matrícula")
setor = st.text_input("Setor")

st.header("Análise")

respostas = {}
observacoes = {}

for p in perguntas:
    st.subheader(p["pergunta"])

    respostas[p["id"]] = st.selectbox(
        "Resposta",
        p["opcoes"],
        key=p["id"]
    )

    observacoes[p["id"]] = st.text_area(
        "Observação do analista (opcional)",
        key=f"obs_{p['id']}"
    )

# -------------------------
# EXECUÇÃO
# -------------------------
if st.button("Gerar Documento Word"):

    dados = {
        "protocolo": protocolo,
        "tipo": tipo,
        "interessado": interessado,
        "n_lotes": n_lotes
    }

    conclusao = definir_conclusao(respostas)

    docx = gerar_docx_template(
        dados,
        respostas,
        observacoes,
        conclusao,
        analista,
        matricula,
        setor
    )

    st.download_button(
        label="📝 Baixar Parecer (.docx)",
        data=docx,
        file_name="parecer_urbanistico.docx",
        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )