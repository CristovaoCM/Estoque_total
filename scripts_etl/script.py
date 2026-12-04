import pandas as pd
from sqlalchemy import create_engine, text
import numpy as np

#conexao com o banco de dados
url_base_dados = "mysql+mysqlconnector://root:cris9191@localhost/estoque_autopecas"
engine = create_engine(url_base_dados)

# Ler o novo arquivo CSV bruto
df_csv = pd.read_csv("dados/estoque_total.csv")

if ' ' in df_csv.columns:
    df_csv.rename(columns={' ': 'SKU'}, inplace=True)

if 'Preco_Sugerido_BRL' in df_csv.columns:
    df_csv['Preco_Sugerido_BRL'] = df_csv['Preco_Sugerido_BRL'].astype(str)
    df_csv['Preco_Sugerido_BRL'] = df_csv['Preco_Sugerido_BRL'].str.replace('.', '', regex=False)
    df_csv['Preco_Sugerido_BRL'] = df_csv['Preco_Sugerido_BRL'].str.replace(',', '.', regex=False)
    df_csv['Preco_Sugerido_BRL'] = pd.to_numeric(df_csv['Preco_Sugerido_BRL'], errors='coerce')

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

df_montadoras_db = pd.read_sql("SELECT id_montadora, nome FROM montadora", engine)
df_localizacoes_db = pd.read_sql("SELECT id_localizacao, descricao FROM localizacao", engine)

df_csv = df_csv.merge(df_montadoras_db, left_on='Montadora', right_on='nome', how='left')
df_csv = df_csv.merge(df_localizacoes_db, left_on='Localizacao_Fisica', right_on='descricao', how='left')

colunas_para_remover = ['Montadora', 'Localizacao_Fisica', 'nome', 'descricao']
df_final = df_csv.drop(columns=colunas_para_remover)


df_final = df_final.dropna(subset=['SKU'])

df_skus_existentes = pd.read_sql("SELECT SKU FROM item_estoque", engine)
lista_skus_cadastrados = df_skus_existentes['SKU'].tolist()


df_final_novos = df_final[~df_final['SKU'].isin(lista_skus_cadastrados)]


try:
    if len(df_final_novos) == 0:
        print("Todos os SKUs do CSV já estão no banco de dados. Nenhuma peça nova precisou ser inserida.")
    else:
        df_final_novos.to_sql(
            name='item_estoque', 
            con=engine, 
            if_exists='append', 
            index=False
        )
        print(f"Sucesso! {len(df_final_novos)} NOVOS itens foram inseridos na tabela item_estoque.")

except Exception as e:
    print("Erro durante a inserção.")
    print("Detalhe do erro:", e)