import os
import requests
from dotenv import load_dotenv

load_dotenv()
API_URL = os.getenv("API_URL", "http://localhost:8000")

SKU_TESTE = "ITE-TESTE-CRUD"
MONTADORA_TESTE = "Montadora Teste CRUD"
MONTADORA_ATUALIZADA = "Montadora Teste Editada"
LOC_TESTE = "Caixa Teste CRUD"
LOC_ATUALIZADA = "Caixa Teste Editada"


def executar_testes_crud():
    print("=== INICIANDO TESTES CRUD INTEGRADOS (3 TABELAS) ===")

    # 0. Health check
    r = requests.get(f"{API_URL}/health", timeout=5)
    assert r.status_code == 200, f"Health check falhou: {r.text}"
    print("[OK] 0. Conexão Backend + MySQL validada.")

    # 1. CREATE Montadora & Localizacao
    r_m = requests.post(f"{API_URL}/montadoras/", json={"nome": MONTADORA_TESTE}, timeout=5)
    assert r_m.status_code == 201, f"Erro ao criar montadora: {r_m.text}"
    id_m = r_m.json()["id_montadora"]
    print(f"[OK] 1a. Montadora criada (id={id_m}).")

    r_l = requests.post(f"{API_URL}/localizacoes/", json={"descricao": LOC_TESTE}, timeout=5)
    assert r_l.status_code == 201, f"Erro ao criar localização: {r_l.text}"
    id_l = r_l.json()["id_localizacao"]
    print(f"[OK] 1b. Localização criada (id={id_l}).")

    # 2. CREATE Peça vinculada às duas tabelas dimensionais (FKs)
    payload_peca = {
        "SKU": SKU_TESTE,
        "Codigo_OEM": "OEM-TEST-01",
        "Nome_da_Peca": "Farol Teste",
        "Lado_LE_LD": "LE",
        "Modelo_Ano": "Modelo Teste 2026",
        "Estado_da_Peca": "Novo",
        "Quantidade": 2,
        "Preco_Sugerido_BRL": 450.0,
        "Observacoes": "Criado via teste CRUD",
        "Status": "Em estoque",
        "id_montadora": id_m,
        "id_localizacao": id_l,
    }
    r_p = requests.post(f"{API_URL}/pecas/", json=payload_peca, timeout=5)
    assert r_p.status_code == 201, f"Erro ao criar peça: {r_p.text}"
    print(f"[OK] 2. Peça '{SKU_TESTE}' criada com FKs válidas.")

    # 3. READ com JOIN entre as 3 tabelas
    r_get = requests.get(f"{API_URL}/pecas/{SKU_TESTE}", timeout=5)
    assert r_get.status_code == 200, f"Erro ao consultar peça: {r_get.text}"
    dados_lidos = r_get.json()
    assert dados_lidos["Montadora"] == MONTADORA_TESTE
    assert dados_lidos["Localizacao"] == LOC_TESTE
    print("[OK] 3. Consulta com JOIN entre item_estoque, montadora e localizacao validada.")

    # 4. UPDATE nas 3 tabelas
    r_um = requests.put(f"{API_URL}/montadoras/{id_m}", json={"nome": MONTADORA_ATUALIZADA}, timeout=5)
    assert r_um.status_code == 200, f"Erro ao atualizar montadora: {r_um.text}"

    r_ul = requests.put(f"{API_URL}/localizacoes/{id_l}", json={"descricao": LOC_ATUALIZADA}, timeout=5)
    assert r_ul.status_code == 200, f"Erro ao atualizar localização: {r_ul.text}"

    payload_update = dict(payload_peca)
    payload_update.pop("SKU")
    payload_update["Preco_Sugerido_BRL"] = 399.90
    payload_update["Status"] = "Retirado"
    payload_update["Quantidade"] = 0
    r_up = requests.put(f"{API_URL}/pecas/{SKU_TESTE}", json=payload_update, timeout=5)
    assert r_up.status_code == 200, f"Erro ao atualizar peça: {r_up.text}"
    peca_atualizada = r_up.json()
    assert peca_atualizada["Status"] == "Retirado"
    assert peca_atualizada["Montadora"] == MONTADORA_ATUALIZADA
    assert peca_atualizada["Localizacao"] == LOC_ATUALIZADA
    print("[OK] 4. UPDATE validado nas 3 tabelas (status alterado para 'Retirado').")

    # 5. TESTE DE INTEGRIDADE REFERENCIAL (não deve permitir excluir montadora com peça vinculada)
    r_fk = requests.delete(f"{API_URL}/montadoras/{id_m}", timeout=5)
    assert r_fk.status_code == 409, f"Esperava erro 409 (FK), recebeu {r_fk.status_code}"
    print("[OK] 5. Proteção de Chave Estrangeira (409 Conflict) confirmada.")

    # 6. DELETE na ordem correta (Filho -> Pais)
    r_dp = requests.delete(f"{API_URL}/pecas/{SKU_TESTE}", timeout=5)
    assert r_dp.status_code == 200, f"Erro ao excluir peça: {r_dp.text}"

    r_dm = requests.delete(f"{API_URL}/montadoras/{id_m}", timeout=5)
    assert r_dm.status_code == 200, f"Erro ao excluir montadora: {r_dm.text}"

    r_dl = requests.delete(f"{API_URL}/localizacoes/{id_l}", timeout=5)
    assert r_dl.status_code == 200, f"Erro ao excluir localização: {r_dl.text}"
    print("[OK] 6. Exclusão (DELETE) concluída nas 3 tabelas.")

    # 7. Confirmar remoção (404 Not Found)
    r_check = requests.get(f"{API_URL}/pecas/{SKU_TESTE}", timeout=5)
    assert r_check.status_code == 404, f"Peça ainda existe após exclusão: {r_check.status_code}"
    print("[OK] 7. Confirmação de remoção (404 Not Found) validada.")

    print("=== TODOS OS TESTES CRUD PASSARAM COM SUCESSO! ===")


if __name__ == "__main__":
    executar_testes_crud()