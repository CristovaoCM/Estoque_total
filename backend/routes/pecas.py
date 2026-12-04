from typing import Optional
from fastapi import APIRouter, HTTPException, status
from sqlalchemy.exc import IntegrityError
from backend.schemas import PecaCreate, PecaUpdate
from backend.services import estoque_service

router = APIRouter(prefix="/pecas", tags=["Peças"])


@router.get("/")
def obter_pecas(
    codigo: Optional[str] = None,
    modelo: Optional[str] = None,
    tipo: Optional[str] = None,
    status_peca: Optional[str] = None,
):
    return estoque_service.buscar_pecas(
        codigo=codigo,
        modelo=modelo,
        tipo=tipo,
        status=status_peca,
    )


@router.get("/{sku}")
def obter_peca(sku: str):
    peca = estoque_service.obter_peca_por_sku(sku)
    if not peca:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Peça com SKU '{sku}' não encontrada.",
        )
    return peca


@router.post("/", status_code=status.HTTP_201_CREATED)
def cadastrar_peca(dados: PecaCreate):
    try:
        return estoque_service.criar_peca(dados)
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Já existe uma peça cadastrada com o SKU '{dados.SKU}' ou chave estrangeira inválida.",
        )


@router.put("/{sku}")
def editar_peca(sku: str, dados: PecaUpdate):
    try:
        atualizada = estoque_service.atualizar_peca(sku, dados)
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Erro de integridade: verifique se a montadora e a localização informadas existem.",
        )
    if not atualizada:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Peça com SKU '{sku}' não encontrada.",
        )
    return atualizada


@router.delete("/{sku}")
def remover_peca(sku: str):
    try:
        removida = estoque_service.excluir_peca(sku)
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não é possível excluir: esta peça está vinculada a um pedido de venda.",
        )
    if not removida:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Peça com SKU '{sku}' não encontrada.",
        )
    return {"mensagem": f"Peça '{sku}' excluída com sucesso."}