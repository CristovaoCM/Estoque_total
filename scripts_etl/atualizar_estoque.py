import pandas as pd
import numpy as np
from sqlalchemy import create_engine, text

# 1. Conexão com o banco de dados
url_base_dados = "mysql+mysqlconnector://root:cris9191@localhost/estoque_autopecas"
engine = create_engine(url_base_dados)

# 2. Leitura do arquivo CSV
df_csv = pd.read_csv("dados/estoque_total.csv")

if ' ' in df_csv.columns:
    df_csv.rename(columns={' ': 'SKU'}, inplace=True)

if 'Preco_Sugerido_BRL' in df_csv.columns:
    df_csv['Preco_Sugerido_BRL'] = (
        df_csv['Preco_Sugerido_BRL']
        .astype(str)
        .str.replace('.', '', regex=False)
        .str.replace(',', '.', regex=False)
    )
    df_csv['Preco_Sugerido_BRL'] = pd.to_numeric(df_csv['Preco_Sugerido_BRL'], errors='coerce')

if 'Quantidade' in df_csv.columns:
    df_csv['Quantidade'] = pd.to_numeric(df_csv['Quantidade'], errors='coerce')

# 4. Atualização das tabelas dimensionais
with engine.begin() as conn:
    montadoras_csv = df_csv['Montadora'].dropna().unique()
    localizacoes_csv = df_csv['Localizacao_Fisica'].dropna().unique()
    
    for montadora in montadoras_csv:
        conn.execute(
            text("INSERT IGNORE INTO montadora (nome) VALUES (:nome)"),
            {"nome": montadora}
        )
    
    for loc in localizacoes_csv:
        conn.execute(
            text("INSERT IGNORE INTO localizacao (descricao) VALUES (:desc)"),
            {"desc": loc}
        )

# 5. Mapeamento das Chaves Estrangeiras (IDs)
df_montadoras_db = pd.read_sql("SELECT id_montadora, nome FROM montadora", engine)
df_localizacoes_db = pd.read_sql("SELECT id_localizacao, descricao FROM localizacao", engine)

df_csv = df_csv.merge(df_montadoras_db, left_on='Montadora', right_on='nome', how='left')
df_csv = df_csv.merge(df_localizacoes_db, left_on='Localizacao_Fisica', right_on='descricao', how='left')

colunas_para_remover = ['Montadora', 'Localizacao_Fisica', 'nome', 'descricao']
df_final = df_csv.drop(columns=colunas_para_remover)

# Remove linhas sem SKU
df_final = df_final.dropna(subset=['SKU'])


df_final['Quantidade'] = df_final['Quantidade'].apply(lambda x: int(x) if pd.notnull(x) else None)
df_final['Preco_Sugerido_BRL'] = df_final['Preco_Sugerido_BRL'].apply(lambda x: round(float(x), 2) if pd.notnull(x) else None)

#NaNs para None
df_final_limpo = df_final.astype(object).where(pd.notnull(df_final), None)

registros = df_final_limpo.to_dict(orient='records')

# 6. Comando SQL de Atualização
sql_upsert = text("""
    INSERT INTO item_estoque (
        SKU, Codigo_OEM, Nome_da_Peca, Lado_LE_LD, Modelo_Ano, 
        Estado_da_Peca, Quantidade, Preco_Sugerido_BRL, Observacoes, 
        Status, id_montadora, id_localizacao
    ) VALUES (
        :SKU, :Codigo_OEM, :Nome_da_Peca, :Lado_LE_LD, :Modelo_Ano, 
        :Estado_da_Peca, :Quantidade, :Preco_Sugerido_BRL, :Observacoes, 
        :Status, :id_montadora, :id_localizacao
    )
    ON DUPLICATE KEY UPDATE
        Codigo_OEM = VALUES(Codigo_OEM),
        Nome_da_Peca = VALUES(Nome_da_Peca),
        Lado_LE_LD = VALUES(Lado_LE_LD),
        Modelo_Ano = VALUES(Modelo_Ano),
        Estado_da_Peca = VALUES(Estado_da_Peca),
        Quantidade = VALUES(Quantidade),
        Preco_Sugerido_BRL = VALUES(Preco_Sugerido_BRL),
        Observacoes = VALUES(Observacoes),
        Status = VALUES(Status),
        id_montadora = VALUES(id_montadora),
        id_localizacao = VALUES(id_localizacao)
""")

try:
    with engine.begin() as conn:
        conn.execute(sql_upsert, registros)
    print(f"Sincronização concluída! {len(registros)} itens gravados com valores numéricos corrigidos.")
except Exception as e:
    print("Erro durante a atualização do banco de dados.")
    print("Detalhe do erro:", e)