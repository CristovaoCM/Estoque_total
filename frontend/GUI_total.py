import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
import os

# 1. Configuração da página e conexão com o banco
st.set_page_config(page_title="Sistema de Estoque", page_icon="📦", layout="wide")

@st.cache_resource
def iniciar_conexao():
    url = "mysql+mysqlconnector://root:cris9191@localhost/estoque_autopecas"
    return create_engine(url)

engine = iniciar_conexao()

st.title("📦 Consulta de Estoque - Administração")
st.markdown("Preencha um ou mais campos abaixo para filtrar as peças.")

# 2. Criação dos campos de busca na tela (colocados lado a lado)
col1, col2, col3 = st.columns(3)

with col1:
    busca_codigo = st.text_input("Código (SKU ou OEM)")
with col2:
    busca_modelo = st.text_input("Modelo ou Ano do Carro")
with col3:
    busca_tipo = st.text_input("Tipo de Peça (Ex: Retrovisor)")

# 3. Lógica de Pesquisa ao clicar no botão
if st.button("Pesquisar Peças", type="primary"):
    
    # Monta a query base cruzando as tabelas para trazer nomes ao invés de IDs
    query = """
        SELECT 
            i.SKU, 
            i.Codigo_OEM AS 'Código OEM', 
            i.Nome_da_Peca AS 'Peça',
            i.Lado_LE_LD AS 'Lado',  
            m.nome AS 'Montadora',
            i.Modelo_Ano AS 'Aplicação', 
            i.Estado_da_Peca AS 'Estado',
            i.Quantidade AS 'Qtd', 
            i.Preco_Sugerido_BRL AS 'Preço (R$)', 
            l.descricao AS 'Localização Físca',
            i.Status
        FROM item_estoque i
        LEFT JOIN montadora m ON i.id_montadora = m.id_montadora
        LEFT JOIN localizacao l ON i.id_localizacao = l.id_localizacao
        WHERE 1=1
    """
    
    filtros = {}
    
    # Adiciona filtros dinamicamente se o funcionário digitou algo
    if busca_codigo:
        query += " AND (i.SKU LIKE %(codigo)s OR i.Codigo_OEM LIKE %(codigo)s)"
        filtros['codigo'] = f"%{busca_codigo}%"
        
    if busca_modelo:
        query += " AND i.Modelo_Ano LIKE %(modelo)s"
        filtros['modelo'] = f"%{busca_modelo}%"
        
    if busca_tipo:
        query += " AND i.Nome_da_Peca LIKE %(tipo)s"
        filtros['tipo'] = f"%{busca_tipo}%"

    # 4. Executa a busca e exibe na tela
    try:
        df_resultados = pd.read_sql(query, engine, params=filtros)
        
        if df_resultados.empty:
            st.warning("Nenhuma peça encontrada com estes filtros.")
        else:
            st.success(f"{len(df_resultados)} peça(s) encontrada(s) no estoque.")
            
            # Função que pinta a linha de vermelho se o Status for Baixado ou Retirado
            def destacar_retirados(linha):
                status_atual = str(linha['Status']).strip().lower()
                if status_atual in ['baixado', 'retirado']:
                    return ['background-color: #8b0000; color: white'] * len(linha)
                return [''] * len(linha)

            # Aplica o estilo linha por linha (axis=1)
            df_estilizado = df_resultados.style.apply(destacar_retirados, axis=1)
            
           # Formata o visual da tabela na tela cravando o tipo
            st.dataframe(
                df_estilizado,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Qtd": st.column_config.NumberColumn(format="%d"),
                    "Preço (R$)": st.column_config.NumberColumn(format="%.2f")
                }
            )
    except Exception as e:
        st.error(f"Erro ao conectar com o banco de dados: {e}")

st.divider() # Cria uma linha separadora na tela
st.subheader("📷 Galeria de Imagens da Peça")

# CORREÇÃO 1: Adição obrigatória da barra invertida após os dois pontos
CAMINHO_BASE_HD = r"E:" 

# O funcionário digita apenas o número
sku_selecionado = st.text_input("Digite o número do SKU (ex: 1, 0001, 15) para carregar as fotos:")

if sku_selecionado:
    # Filtra para garantir que só extrairemos os números
    numeros_digitados = "".join(filter(str.isdigit, sku_selecionado))
    
    if numeros_digitados:
        numero_int = int(numeros_digitados) # Converte para inteiro matemático (ex: "0703" ou "703" vira 703)
        
        # Prepara os dois padrões de pastas possíveis para a busca
        nome_pasta_com_zero = f"ITE - {str(numero_int).zfill(4)}" # Padrão: ITE - 0703
        nome_pasta_sem_zero = f"ITE - {str(numero_int)}"          # Padrão: ITE - 703
        
        caminho_com_zero = os.path.join(CAMINHO_BASE_HD, nome_pasta_com_zero)
        caminho_sem_zero = os.path.join(CAMINHO_BASE_HD, nome_pasta_sem_zero)
        
        # CORREÇÃO 2: Lógica inteligente (Se não achar a com zero, tenta a sem zero)
        caminho_definitivo = None
        nome_encontrado = None
        
        if os.path.exists(caminho_com_zero):
            caminho_definitivo = caminho_com_zero
            nome_encontrado = nome_pasta_com_zero
        elif os.path.exists(caminho_sem_zero):
            caminho_definitivo = caminho_sem_zero
            nome_encontrado = nome_pasta_sem_zero
            
        if caminho_definitivo:
            # Lista todos os arquivos da pasta encontrada no HD
            arquivos = os.listdir(caminho_definitivo)
            # Filtra apenas imagens válidas
            imagens = [arq for arq in arquivos if arq.lower().endswith(('.png', '.jpg', '.jpeg'))]
            
            if imagens:
                st.success(f"Encontramos {len(imagens)} foto(s) na pasta '{nome_encontrado}'.")
                
                # Exibe as fotos lado a lado
                colunas_fotos = st.columns(len(imagens))
                for idx, imagem_nome in enumerate(imagens):
                    caminho_completo_imagem = os.path.join(caminho_definitivo, imagem_nome)
                    with colunas_fotos[idx]:
                        st.image(caminho_completo_imagem, caption=imagem_nome, use_container_width=True)
            else:
                st.warning(f"A pasta '{nome_encontrado}' existe, mas não há imagens salvas nela.")
        else:
            st.error(f"Não encontramos a pasta '{nome_pasta_com_zero}' nem '{nome_pasta_sem_zero}'. Verifique se o HD 'E:\\' está conectado.")
    else:
        st.warning("Por favor, digite um número válido.")