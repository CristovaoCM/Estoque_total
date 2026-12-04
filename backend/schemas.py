from typing import Optional
from pydantic import BaseModel, Field


class MontadoraCreate(BaseModel):
    nome: str = Field(..., min_length=1, max_length=50)


class MontadoraUpdate(BaseModel):
    nome: str = Field(..., min_length=1, max_length=50)


class LocalizacaoCreate(BaseModel):
    descricao: str = Field(..., min_length=1, max_length=100)


class LocalizacaoUpdate(BaseModel):
    descricao: str = Field(..., min_length=1, max_length=100)


class PecaCreate(BaseModel):
    SKU: str = Field(..., min_length=1, max_length=30)
    Codigo_OEM: Optional[str] = None
    Nome_da_Peca: str = Field(..., min_length=1)
    Lado_LE_LD: Optional[str] = None
    Modelo_Ano: Optional[str] = None
    Estado_da_Peca: Optional[str] = "Usado"
    Quantidade: int = Field(default=1, ge=0)
    Preco_Sugerido_BRL: Optional[float] = Field(default=None, ge=0)
    Observacoes: Optional[str] = None
    Status: str = "Em estoque"
    id_montadora: Optional[int] = None
    id_localizacao: Optional[int] = None


class PecaUpdate(BaseModel):
    Codigo_OEM: Optional[str] = None
    Nome_da_Peca: str = Field(..., min_length=1)
    Lado_LE_LD: Optional[str] = None
    Modelo_Ano: Optional[str] = None
    Estado_da_Peca: Optional[str] = "Usado"
    Quantidade: int = Field(default=1, ge=0)
    Preco_Sugerido_BRL: Optional[float] = Field(default=None, ge=0)
    Observacoes: Optional[str] = None
    Status: str = "Em estoque"
    id_montadora: Optional[int] = None
    id_localizacao: Optional[int] = None