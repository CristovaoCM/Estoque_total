from fastapi import APIRouter, HTTPException, status
from sqlalchemy.exc import IntegrityError
from backend.schemas import MontadoraCreate, MontadoraUpdate
from backend.services import estoque_service

router = APIRouter(prefix="/montadoras", tags=["Montadoras"])


@router.get("/")
def obter_montadoras():
    return estoque_service.listar_montadoras()


@router.post("/", status_code=status.HTTP_201_CREATED)
def cadastrar_montadora(dados: MontadoraCreate):
    try:
        return estoque_service.criar_montadora(dados)
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"A montadora '{dados.nome}' já está cadastrada.",
        )


@router.put("/{id_montadora}")
def editar_montadora(id_montadora: int, dados: MontadoraUpdate):
    try:
        atualizada = estoque_service.atualizar_montadora(id_montadora, dados)
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Já existe outra montadora com o nome '{dados.nome}'.",
        )
    if not atualizada:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Montadora não encontrada.",
        )
    return atualizada


@router.delete("/{id_montadora}")
def remover_montadora(id_montadora: int):
    try:
        removida = estoque_service.excluir_montadora(id_montadora)
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não é possível excluir: existem peças cadastradas vinculadas a esta montadora.",
        )
    if not removida:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Montadora não encontrada.",
        )
    return {"mensagem": "Montadora excluída com sucesso."}