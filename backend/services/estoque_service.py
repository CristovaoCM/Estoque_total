from typing import Optional
from sqlalchemy import text
from backend.database import engine
from backend.schemas import (
    PecaCreate,
    PecaUpdate,
    MontadoraCreate,
    MontadoraUpdate,
    LocalizacaoCreate,
    LocalizacaoUpdate,
)


# ==================== MONTADORAS ====================

def listar_montadoras():
    query = text("SELECT id_montadora, nome FROM montadora ORDER BY nome")
    with engine.connect() as conn:
        return [dict(row) for row in conn.execute(query).mappings().all()]


def criar_montadora(dados: MontadoraCreate):
    nome_limpo = dados.nome.strip()
    query = text("INSERT INTO montadora (nome) VALUES (:nome)")
    with engine.begin() as conn:
        result = conn.execute(query, {"nome": nome_limpo})
        return {"id_montadora": result.lastrowid, "nome": nome_limpo}


def atualizar_montadora(id_montadora: int, dados: MontadoraUpdate):
    nome_limpo = dados.nome.strip()
    query = text("UPDATE montadora SET nome = :nome WHERE id_montadora = :id")
    with engine.begin() as conn:
        result = conn.execute(query, {"nome": nome_limpo, "id": id_montadora})
        if result.rowcount == 0:
            return None
    return {"id_montadora": id_montadora, "nome": nome_limpo}


def excluir_montadora(id_montadora: int) -> bool:
    query = text("DELETE FROM montadora WHERE id_montadora = :id")
    with engine.begin() as conn:
        result = conn.execute(query, {"id": id_montadora})
        return result.rowcount > 0


# ==================== LOCALIZAÇÕES ====================

def listar_localizacoes():
    query = text("SELECT id_localizacao, descricao FROM localizacao ORDER BY descricao")
    with engine.connect() as conn:
        return [dict(row) for row in conn.execute(query).mappings().all()]


def criar_localizacao(dados: LocalizacaoCreate):
    desc_limpa = dados.descricao.strip()
    query = text("INSERT INTO localizacao (descricao) VALUES (:descricao)")
    with engine.begin() as conn:
        result = conn.execute(query, {"descricao": desc_limpa})
        return {"id_localizacao": result.lastrowid, "descricao": desc_limpa}


def atualizar_localizacao(id_localizacao: int, dados: LocalizacaoUpdate):
    desc_limpa = dados.descricao.strip()
    query = text("UPDATE localizacao SET descricao = :descricao WHERE id_localizacao = :id")
    with engine.begin() as conn:
        result = conn.execute(query, {"descricao": desc_limpa, "id": id_localizacao})
        if result.rowcount == 0:
            return None
    return {"id_localizacao": id_localizacao, "descricao": desc_limpa}


def excluir_localizacao(id_localizacao: int) -> bool:
    query = text("DELETE FROM localizacao WHERE id_localizacao = :id")
    with engine.begin() as conn:
        result = conn.execute(query, {"id": id_localizacao})
        return result.rowcount > 0


# ==================== PEÇAS (ITEM_ESTOQUE) ====================

def buscar_pecas(
    codigo: Optional[str] = None,
    modelo: Optional[str] = None,
    tipo: Optional[str] = None,
    status: Optional[str] = None,
):
    sql = """
        SELECT 
            i.SKU,
            i.Codigo_OEM,
            i.Nome_da_Peca,
            i.Lado_LE_LD,
            m.nome AS Montadora,
            i.Modelo_Ano,
            i.Estado_da_Peca,
            i.Quantidade,
            i.Preco_Sugerido_BRL,
            l.descricao AS Localizacao,
            i.Observacoes,
            i.Status,
            i.id_montadora,
            i.id_localizacao
        FROM item_estoque i
        LEFT JOIN montadora m ON i.id_montadora = m.id_montadora
        LEFT JOIN localizacao l ON i.id_localizacao = l.id_localizacao
        WHERE 1=1
    """
    params = {}

    if codigo:
        sql += " AND (i.SKU LIKE :codigo OR i.Codigo_OEM LIKE :codigo)"
        params["codigo"] = f"%{codigo.strip()}%"
    if modelo:
        sql += " AND i.Modelo_Ano LIKE :modelo"
        params["modelo"] = f"%{modelo.strip()}%"
    if tipo:
        sql += " AND i.Nome_da_Peca LIKE :tipo"
        params["tipo"] = f"%{tipo.strip()}%"
    if status and status != "Todos":
        sql += " AND i.Status = :status"
        params["status"] = status

    sql += " ORDER BY i.SKU"

    with engine.connect() as conn:
        return [dict(row) for row in conn.execute(text(sql), params).mappings().all()]


def obter_peca_por_sku(sku: str):
    query = text("""
        SELECT 
            i.SKU,
            i.Codigo_OEM,
            i.Nome_da_Peca,
            i.Lado_LE_LD,
            m.nome AS Montadora,
            i.Modelo_Ano,
            i.Estado_da_Peca,
            i.Quantidade,
            i.Preco_Sugerido_BRL,
            l.descricao AS Localizacao,
            i.Observacoes,
            i.Status,
            i.id_montadora,
            i.id_localizacao
        FROM item_estoque i
        LEFT JOIN montadora m ON i.id_montadora = m.id_montadora
        LEFT JOIN localizacao l ON i.id_localizacao = l.id_localizacao
        WHERE i.SKU = :sku
    """)
    with engine.connect() as conn:
        row = conn.execute(query, {"sku": sku.strip().upper()}).mappings().first()
        return dict(row) if row else None


def criar_peca(dados: PecaCreate):
    query = text("""
        INSERT INTO item_estoque (
            SKU, Codigo_OEM, Nome_da_Peca, Lado_LE_LD, Modelo_Ano,
            Estado_da_Peca, Quantidade, Preco_Sugerido_BRL, Observacoes,
            Status, id_montadora, id_localizacao
        ) VALUES (
            :SKU, :Codigo_OEM, :Nome_da_Peca, :Lado_LE_LD, :Modelo_Ano,
            :Estado_da_Peca, :Quantidade, :Preco_Sugerido_BRL, :Observacoes,
            :Status, :id_montadora, :id_localizacao
        )
    """)
    payload = dados.model_dump()
    payload["SKU"] = payload["SKU"].strip().upper()

    with engine.begin() as conn:
        conn.execute(query, payload)
    return obter_peca_por_sku(payload["SKU"])


def atualizar_peca(sku: str, dados: PecaUpdate):
    sku_limpo = sku.strip().upper()
    query = text("""
        UPDATE item_estoque
        SET
            Codigo_OEM = :Codigo_OEM,
            Nome_da_Peca = :Nome_da_Peca,
            Lado_LE_LD = :Lado_LE_LD,
            Modelo_Ano = :Modelo_Ano,
            Estado_da_Peca = :Estado_da_Peca,
            Quantidade = :Quantidade,
            Preco_Sugerido_BRL = :Preco_Sugerido_BRL,
            Observacoes = :Observacoes,
            Status = :Status,
            id_montadora = :id_montadora,
            id_localizacao = :id_localizacao
        WHERE SKU = :SKU
    """)
    payload = dados.model_dump()
    payload["SKU"] = sku_limpo

    with engine.begin() as conn:
        result = conn.execute(query, payload)
        if result.rowcount == 0:
            return None
    return obter_peca_por_sku(sku_limpo)


def excluir_peca(sku: str) -> bool:
    query = text("DELETE FROM item_estoque WHERE SKU = :sku")
    with engine.begin() as conn:
        result = conn.execute(query, {"sku": sku.strip().upper()})
        return result.rowcount > 0