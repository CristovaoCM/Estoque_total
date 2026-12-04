from fastapi import APIRouter, HTTPException, status
from sqlalchemy.exc import IntegrityError
from backend.schemas import LocalizacaoCreate, LocalizacaoUpdate
from backend.services import estoque_service

router = APIRouter(prefix="/localizacoes", tags=["Localizações"])


@router.get("/")
def obter_localizacoes():
    return estoque_service.listar_localizacoes()


@router.post("/", status_code=status.HTTP_201_CREATED)
def cadastrar_localizacao(dados: LocalizacaoCreate):
    try:
        return estoque_service.criar_localizacao(dados)
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"A localização '{dados.descricao}' já está cadastrada.",
        )


@router.put("/{id_localizacao}")
def editar_localizacao(id_localizacao: int, dados: LocalizacaoUpdate):
    try:
        atualizada = estoque_service.atualizar_localizacao(id_localizacao, dados)
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Já existe outra localização com a descrição '{dados.descricao}'.",
        )
    if not atualizada:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Localização não encontrada.",
        )
    return atualizada


@router.delete("/{id_localizacao}")
def remover_localizacao(id_localizacao: int):
    try:
        removida = estoque_service.excluir_localizacao(id_localizacao)
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não é possível excluir: existem peças cadastradas nesta localização.",
        )
    if not removida:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Localização não encontrada.",
        )
    return {"mensagem": "Localização excluída com sucesso."}