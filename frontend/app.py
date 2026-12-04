import os
import requests
import pandas as pd
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

API_URL = os.getenv("API_URL", "http://localhost:8000")
CAMINHO_BASE_HD = os.getenv("CAMINHO_BASE_HD", r"E:")

st.set_page_config(page_title="Sistema de Estoque", page_icon="📦", layout="wide")
st.title("📦 Sistema de Estoque - Autopeças")


# ==================== FUNÇÕES AUXILIARES DE API ====================

def carregar_montadoras():
    try:
        resp = requests.get(f"{API_URL}/montadoras/", timeout=5)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        st.error(f"Erro ao carregar montadoras da API: {e}")
        return []


def carregar_localizacoes():
    try:
        resp = requests.get(f"{API_URL}/localizacoes/", timeout=5)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        st.error(f"Erro ao carregar localizações da API: {e}")
        return []


def destacar_retirados(linha):
    status_atual = str(linha["Status"]).strip().lower()
    if status_atual in ["baixado", "retirado"]:
        return ["background-color: #8b0000; color: white"] * len(linha)
    return [""] * len(linha)


def garantir_opcao(lista_opcoes, valor_atual):
    opcoes = list(lista_opcoes)
    valor = valor_atual if valor_atual is not None else ""
    if valor not in opcoes:
        opcoes.append(valor)
    return opcoes, opcoes.index(valor)


# ==================== ABAS DE NAVEGAÇÃO ====================

aba_consulta, aba_cadastro, aba_edicao, aba_auxiliares = st.tabs([
    "🔍 Consultar Estoque",
    "➕ Cadastrar Peça",
    "✏️ Editar / Excluir Peça",
    "🏭 Montadoras e Localizações",
])

# ------------------------------------------------------------------
# ABA 1: CONSULTAR ESTOQUE + GALERIA DE IMAGENS (READ)
# ------------------------------------------------------------------
with aba_consulta:
    st.subheader("Pesquisa de Peças")
    st.markdown("Preencha um ou mais campos abaixo para filtrar as peças.")

    col1, col2, col3, col4 = st.columns([2, 2, 2, 1.5])
    with col1:
        busca_codigo = st.text_input("Código (SKU ou OEM)")
    with col2:
        busca_modelo = st.text_input("Modelo ou Ano do Carro")
    with col3:
        busca_tipo = st.text_input("Tipo de Peça (Ex: Retrovisor)")
    with col4:
        busca_status = st.selectbox(
            "Status",
            ["Todos", "Em estoque", "Reservado", "Baixado", "Retirado", "Vendido"],
        )

    if st.button("Pesquisar Peças", type="primary"):
        params = {}
        if busca_codigo:
            params["codigo"] = busca_codigo
        if busca_modelo:
            params["modelo"] = busca_modelo
        if busca_tipo:
            params["tipo"] = busca_tipo
        if busca_status != "Todos":
            params["status_peca"] = busca_status

        try:
            resp = requests.get(f"{API_URL}/pecas/", params=params, timeout=10)
            resp.raise_for_status()
            dados = resp.json()

            if not dados:
                st.warning("Nenhuma peça encontrada com estes filtros.")
            else:
                st.success(f"{len(dados)} peça(s) encontrada(s) no estoque.")
                df = pd.DataFrame(dados)

                colunas_exibicao = {
                    "SKU": "SKU",
                    "Codigo_OEM": "Código OEM",
                    "Nome_da_Peca": "Peça",
                    "Lado_LE_LD": "Lado",
                    "Montadora": "Montadora",
                    "Modelo_Ano": "Aplicação",
                    "Estado_da_Peca": "Estado",
                    "Quantidade": "Qtd",
                    "Preco_Sugerido_BRL": "Preço (R$)",
                    "Localizacao": "Localização Física",
                    "Observacoes": "Observações",
                    "Status": "Status",
                }
                df_exibir = df[list(colunas_exibicao.keys())].rename(columns=colunas_exibicao)
                df_estilizado = df_exibir.style.apply(destacar_retirados, axis=1)

                st.dataframe(
                    df_estilizado,
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "Qtd": st.column_config.NumberColumn(format="%d"),
                        "Preço (R$)": st.column_config.NumberColumn(format="R$ %.2f"),
                    },
                )
        except requests.exceptions.ConnectionError:
            st.error("Não foi possível conectar ao Backend FastAPI (porta 8000).")
        except Exception as e:
            st.error(f"Erro na consulta: {e}")

    st.divider()
    st.subheader("📷 Galeria de Imagens da Peça")

    sku_selecionado = st.text_input(
        "Digite o número do SKU (ex: 1, 0001, 703) para carregar as fotos:"
    )

    if sku_selecionado:
        numeros_digitados = "".join(filter(str.isdigit, sku_selecionado))

        if numeros_digitados:
            numero_int = int(numeros_digitados)
            nome_pasta_com_zero = f"ITE - {str(numero_int).zfill(4)}"
            nome_pasta_sem_zero = f"ITE - {str(numero_int)}"

            caminho_com_zero = os.path.join(CAMINHO_BASE_HD, nome_pasta_com_zero)
            caminho_sem_zero = os.path.join(CAMINHO_BASE_HD, nome_pasta_sem_zero)

            caminho_definitivo = None
            nome_encontrado = None

            if os.path.exists(caminho_com_zero):
                caminho_definitivo = caminho_com_zero
                nome_encontrado = nome_pasta_com_zero
            elif os.path.exists(caminho_sem_zero):
                caminho_definitivo = caminho_sem_zero
                nome_encontrado = nome_pasta_sem_zero

            if caminho_definitivo:
                arquivos = os.listdir(caminho_definitivo)
                imagens = [
                    arq for arq in arquivos
                    if arq.lower().endswith((".png", ".jpg", ".jpeg"))
                ]

                if imagens:
                    st.success(f"Encontramos {len(imagens)} foto(s) na pasta '{nome_encontrado}'.")
                    colunas_fotos = st.columns(len(imagens))
                    for idx, imagem_nome in enumerate(imagens):
                        caminho_completo_imagem = os.path.join(caminho_definitivo, imagem_nome)
                        with colunas_fotos[idx]:
                            st.image(
                                caminho_completo_imagem,
                                caption=imagem_nome,
                                use_container_width=True,
                            )
                else:
                    st.warning(f"A pasta '{nome_encontrado}' existe, mas não há imagens salvas nela.")
            else:
                st.error(
                    f"Não encontramos a pasta '{nome_pasta_com_zero}' nem '{nome_pasta_sem_zero}'. "
                    f"Verifique se o HD '{CAMINHO_BASE_HD}' está conectado."
                )
        else:
            st.warning("Por favor, digite um número válido.")


# ------------------------------------------------------------------
# ABA 2: CADASTRAR NOVA PEÇA (CREATE)
# ------------------------------------------------------------------
with aba_cadastro:
    st.subheader("Cadastrar Novo Item no Estoque")

    montadoras = carregar_montadoras()
    localizacoes = carregar_localizacoes()

    mapa_montadoras = {"— Selecione —": None}
    mapa_montadoras.update({m["nome"]: m["id_montadora"] for m in montadoras})

    mapa_localizacoes = {"— Selecione —": None}
    mapa_localizacoes.update({l["descricao"]: l["id_localizacao"] for l in localizacoes})

    with st.form("form_cadastro_peca", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        with c1:
            sku = st.text_input("SKU *", placeholder="Ex: ITE-0900")
            codigo_oem = st.text_input("Código OEM", placeholder="Ex: RFYE09CE")
            nome_peca = st.text_input("Nome da Peça *", placeholder="Ex: Retrovisor")
            lado = st.selectbox("Lado", ["", "LE", "LD", "Par", "Central", "N/A"])

        with c2:
            montadora_sel = st.selectbox("Montadora", list(mapa_montadoras.keys()))
            modelo_ano = st.text_input("Modelo / Ano", placeholder="Ex: Hilux 2018-2023")
            estado = st.selectbox("Estado da Peça", ["Novo", "Seminovo", "Usado", "Avariado"])
            localizacao_sel = st.selectbox("Localização Física", list(mapa_localizacoes.keys()))

        with c3:
            quantidade = st.number_input("Quantidade", min_value=0, step=1, value=1)
            preco = st.number_input("Preço Sugerido (R$)", min_value=0.0, step=10.0, format="%.2f")
            status_item = st.selectbox(
                "Status",
                ["Em estoque", "Reservado", "Baixado", "Retirado", "Vendido"],
            )
            observacoes = st.text_area("Observações", height=68)

        enviado = st.form_submit_button("Salvar Peça no Banco", type="primary")

        if enviado:
            if not sku.strip() or not nome_peca.strip():
                st.error("Os campos SKU e Nome da Peça são obrigatórios.")
            else:
                payload = {
                    "SKU": sku.strip().upper(),
                    "Codigo_OEM": codigo_oem.strip() or None,
                    "Nome_da_Peca": nome_peca.strip(),
                    "Lado_LE_LD": lado or None,
                    "Modelo_Ano": modelo_ano.strip() or None,
                    "Estado_da_Peca": estado,
                    "Quantidade": int(quantidade),
                    "Preco_Sugerido_BRL": float(preco) if preco > 0 else None,
                    "Observacoes": observacoes.strip() or None,
                    "Status": status_item,
                    "id_montadora": mapa_montadoras[montadora_sel],
                    "id_localizacao": mapa_localizacoes[localizacao_sel],
                }
                try:
                    resp = requests.post(f"{API_URL}/pecas/", json=payload, timeout=10)
                    if resp.status_code == 201:
                        st.success(f"Peça '{payload['SKU']}' cadastrada com sucesso!")
                    elif resp.status_code == 409:
                        st.warning(resp.json().get("detail", "SKU já cadastrado."))
                    else:
                        st.error(f"Erro ao cadastrar ({resp.status_code}): {resp.text}")
                except Exception as e:
                    st.error(f"Falha de comunicação com o Backend: {e}")


# ------------------------------------------------------------------
# ABA 3: EDITAR OU EXCLUIR PEÇA (UPDATE & DELETE)
# ------------------------------------------------------------------
with aba_edicao:
    st.subheader("Editar ou Excluir Item do Estoque")

    if "peca_em_edicao" not in st.session_state:
        st.session_state["peca_em_edicao"] = None

    col_busca_sku, col_btn_buscar = st.columns([3, 1])
    with col_busca_sku:
        sku_busca_edicao = st.text_input(
            "Digite o SKU exato para carregar (ex: ITE-0001 ou ITE-9999):",
            key="input_sku_edicao",
        )
    with col_btn_buscar:
        st.write("")
        st.write("")
        if st.button("Carregar Peça", type="primary", use_container_width=True):
            if not sku_busca_edicao.strip():
                st.warning("Informe um SKU para buscar.")
            else:
                try:
                    resp = requests.get(
                        f"{API_URL}/pecas/{sku_busca_edicao.strip().upper()}",
                        timeout=5,
                    )
                    if resp.status_code == 200:
                        st.session_state["peca_em_edicao"] = resp.json()
                    elif resp.status_code == 404:
                        st.session_state["peca_em_edicao"] = None
                        st.warning(resp.json().get("detail", "Peça não encontrada."))
                    else:
                        st.error(f"Erro ao carregar peça: {resp.text}")
                except Exception as e:
                    st.error(f"Erro de conexão: {e}")

    peca_atual = st.session_state.get("peca_em_edicao")

    if peca_atual:
        st.info(f"Editando registro do SKU: **{peca_atual['SKU']}**")

        montadoras_ed = carregar_montadoras()
        localizacoes_ed = carregar_localizacoes()

        mapa_m_ed = {"— Selecione —": None}
        mapa_m_ed.update({m["nome"]: m["id_montadora"] for m in montadoras_ed})
        lista_nomes_m = list(mapa_m_ed.keys())
        montadora_atual_nome = peca_atual.get("Montadora") or "— Selecione —"
        idx_m = lista_nomes_m.index(montadora_atual_nome) if montadora_atual_nome in lista_nomes_m else 0

        mapa_l_ed = {"— Selecione —": None}
        mapa_l_ed.update({l["descricao"]: l["id_localizacao"] for l in localizacoes_ed})
        lista_nomes_l = list(mapa_l_ed.keys())
        loc_atual_nome = peca_atual.get("Localizacao") or "— Selecione —"
        idx_l = lista_nomes_l.index(loc_atual_nome) if loc_atual_nome in lista_nomes_l else 0

        opcoes_lado, idx_lado = garantir_opcao(
            ["", "LE", "LD", "Par", "Central", "N/A"], peca_atual.get("Lado_LE_LD")
        )
        opcoes_estado, idx_estado = garantir_opcao(
            ["Novo", "Seminovo", "Usado", "Avariado"], peca_atual.get("Estado_da_Peca") or "Usado"
        )
        opcoes_status, idx_status = garantir_opcao(
            ["Em estoque", "Reservado", "Baixado", "Retirado", "Vendido"],
            peca_atual.get("Status") or "Em estoque",
        )

        qtd_inicial = int(peca_atual["Quantidade"]) if peca_atual.get("Quantidade") is not None else 0
        preco_inicial = (
            float(peca_atual["Preco_Sugerido_BRL"])
            if peca_atual.get("Preco_Sugerido_BRL") is not None
            else 0.0
        )

        with st.form("form_editar_peca"):
            c1, c2, c3 = st.columns(3)
            with c1:
                ed_oem = st.text_input("Código OEM", value=peca_atual.get("Codigo_OEM") or "")
                ed_nome = st.text_input("Nome da Peça *", value=peca_atual.get("Nome_da_Peca") or "")
                ed_lado = st.selectbox("Lado", opcoes_lado, index=idx_lado)

            with c2:
                ed_montadora = st.selectbox("Montadora", lista_nomes_m, index=idx_m)
                ed_modelo = st.text_input("Modelo / Ano", value=peca_atual.get("Modelo_Ano") or "")
                ed_estado = st.selectbox("Estado da Peça", opcoes_estado, index=idx_estado)
                ed_localizacao = st.selectbox("Localização Física", lista_nomes_l, index=idx_l)

            with c3:
                ed_qtd = st.number_input("Quantidade", min_value=0, step=1, value=qtd_inicial)
                ed_preco = st.number_input(
                    "Preço Sugerido (R$)",
                    min_value=0.0,
                    step=10.0,
                    value=preco_inicial,
                    format="%.2f",
                )
                ed_status = st.selectbox("Status", opcoes_status, index=idx_status)
                ed_obs = st.text_area("Observações", value=peca_atual.get("Observacoes") or "", height=68)

            salvar_alteracoes = st.form_submit_button("💾 Salvar Alterações", type="primary")

            if salvar_alteracoes:
                if not ed_nome.strip():
                    st.error("O Nome da Peça é obrigatório.")
                else:
                    payload_update = {
                        "Codigo_OEM": ed_oem.strip() or None,
                        "Nome_da_Peca": ed_nome.strip(),
                        "Lado_LE_LD": ed_lado or None,
                        "Modelo_Ano": ed_modelo.strip() or None,
                        "Estado_da_Peca": ed_estado or None,
                        "Quantidade": int(ed_qtd),
                        "Preco_Sugerido_BRL": float(ed_preco) if ed_preco > 0 else None,
                        "Observacoes": ed_obs.strip() or None,
                        "Status": ed_status,
                        "id_montadora": mapa_m_ed[ed_montadora],
                        "id_localizacao": mapa_l_ed[ed_localizacao],
                    }
                    try:
                        resp = requests.put(
                            f"{API_URL}/pecas/{peca_atual['SKU']}",
                            json=payload_update,
                            timeout=10,
                        )
                        if resp.status_code == 200:
                            st.session_state["peca_em_edicao"] = resp.json()
                            st.success(f"Peça '{peca_atual['SKU']}' atualizada com sucesso!")
                        else:
                            st.error(resp.json().get("detail", resp.text))
                    except Exception as e:
                        st.error(f"Erro ao atualizar: {e}")

        st.divider()
        st.markdown("### 🗑️ Zona de Exclusão")
        confirmar_exclusao_peca = st.checkbox(
            f"Confirmo que desejo excluir permanentemente o item **{peca_atual['SKU']}**."
        )
        if st.button("Excluir Peça", disabled=not confirmar_exclusao_peca):
            try:
                resp = requests.delete(f"{API_URL}/pecas/{peca_atual['SKU']}", timeout=10)
                if resp.status_code == 200:
                    sku_removido = peca_atual["SKU"]
                    st.session_state["peca_em_edicao"] = None
                    st.success(f"Peça '{sku_removido}' excluída com sucesso!")
                    st.rerun()
                else:
                    st.warning(resp.json().get("detail", resp.text))
            except Exception as e:
                st.error(f"Erro ao excluir peça: {e}")


# ------------------------------------------------------------------
# ABA 4: MONTADORAS E LOCALIZAÇÕES (CRUD COMPLETO NAS DIMENSÕES)
# ------------------------------------------------------------------
with aba_auxiliares:
    st.subheader("Gerenciamento de Tabelas Auxiliares (Dimensões 3FN)")

    col_m, col_l = st.columns(2)

    # ---------- MONTADORAS ----------
    with col_m:
        st.markdown("### 🚗 Montadoras")
        with st.form("form_montadora_create", clear_on_submit=True):
            nova_montadora = st.text_input("Cadastrar Nova Montadora", placeholder="Ex: Peugeot")
            if st.form_submit_button("Cadastrar Montadora", type="primary"):
                if not nova_montadora.strip():
                    st.error("Informe o nome da montadora.")
                else:
                    resp = requests.post(
                        f"{API_URL}/montadoras/",
                        json={"nome": nova_montadora.strip()},
                        timeout=5,
                    )
                    if resp.status_code == 201:
                        st.success(f"Montadora '{nova_montadora.strip()}' cadastrada!")
                        st.rerun()
                    else:
                        st.warning(resp.json().get("detail", resp.text))

        lista_m = carregar_montadoras()
        if lista_m:
            st.dataframe(pd.DataFrame(lista_m), use_container_width=True, hide_index=True)

            mapa_m_ops = {f"{m['id_montadora']} - {m['nome']}": m for m in lista_m}
            sel_m_label = st.selectbox("Selecionar Montadora para Editar/Excluir", list(mapa_m_ops.keys()))
            m_escolhida = mapa_m_ops[sel_m_label]

            novo_nome_m = st.text_input("Novo nome da Montadora", value=m_escolhida["nome"], key="ed_nome_m")
            cm1, cm2 = st.columns(2)
            with cm1:
                if st.button("Salvar Nome", key="btn_upd_m", use_container_width=True):
                    resp = requests.put(
                        f"{API_URL}/montadoras/{m_escolhida['id_montadora']}",
                        json={"nome": novo_nome_m.strip()},
                        timeout=5,
                    )
                    if resp.status_code == 200:
                        st.success("Montadora atualizada!")
                        st.rerun()
                    else:
                        st.warning(resp.json().get("detail", resp.text))
            with cm2:
                if st.button("Excluir Montadora", key="btn_del_m", use_container_width=True):
                    resp = requests.delete(
                        f"{API_URL}/montadoras/{m_escolhida['id_montadora']}",
                        timeout=5,
                    )
                    if resp.status_code == 200:
                        st.success("Montadora excluída!")
                        st.rerun()
                    else:
                        st.warning(resp.json().get("detail", resp.text))

    # ---------- LOCALIZAÇÕES ----------
    with col_l:
        st.markdown("### 📍 Localizações Físicas")
        with st.form("form_localizacao_create", clear_on_submit=True):
            nova_loc = st.text_input("Cadastrar Nova Localização", placeholder="Ex: Caixa 18 - Sala 04")
            if st.form_submit_button("Cadastrar Localização", type="primary"):
                if not nova_loc.strip():
                    st.error("Informe a descrição da localização.")
                else:
                    resp = requests.post(
                        f"{API_URL}/localizacoes/",
                        json={"descricao": nova_loc.strip()},
                        timeout=5,
                    )
                    if resp.status_code == 201:
                        st.success(f"Localização '{nova_loc.strip()}' cadastrada!")
                        st.rerun()
                    else:
                        st.warning(resp.json().get("detail", resp.text))

        lista_l = carregar_localizacoes()
        if lista_l:
            st.dataframe(pd.DataFrame(lista_l), use_container_width=True, hide_index=True)

            mapa_l_ops = {f"{l['id_localizacao']} - {l['descricao']}": l for l in lista_l}
            sel_l_label = st.selectbox("Selecionar Localização para Editar/Excluir", list(mapa_l_ops.keys()))
            l_escolhida = mapa_l_ops[sel_l_label]

            nova_desc_l = st.text_input(
                "Nova descrição da Localização", value=l_escolhida["descricao"], key="ed_desc_l"
            )
            cl1, cl2 = st.columns(2)
            with cl1:
                if st.button("Salvar Descrição", key="btn_upd_l", use_container_width=True):
                    resp = requests.put(
                        f"{API_URL}/localizacoes/{l_escolhida['id_localizacao']}",
                        json={"descricao": nova_desc_l.strip()},
                        timeout=5,
                    )
                    if resp.status_code == 200:
                        st.success("Localização atualizada!")
                        st.rerun()
                    else:
                        st.warning(resp.json().get("detail", resp.text))
            with cl2:
                if st.button("Excluir Localização", key="btn_del_l", use_container_width=True):
                    resp = requests.delete(
                        f"{API_URL}/localizacoes/{l_escolhida['id_localizacao']}",
                        timeout=5,
                    )
                    if resp.status_code == 200:
                        st.success("Localização excluída!")
                        st.rerun()
                    else:
                        st.warning(resp.json().get("detail", resp.text))