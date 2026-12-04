# Sistema de Controle de Estoque de Autopeças

Aplicação full-stack para gerenciamento de inventário de autopeças, construída com arquitetura em camadas (**FastAPI** no backend, **Streamlit** no frontend e **MySQL 8.0** normalizado na 3ª Forma Normal), com suporte a operações CRUD completas em tabelas relacionadas, pipeline ETL para carga/sincronização via CSV e visualização de imagens armazenadas em unidade externa.

## Arquitetura e Estrutura de Pastas

```text
estoque_autopecas/
├── backend/
│   ├── config.py              # Carregamento de variáveis de ambiente (.env)
│   ├── database.py            # Engine SQLAlchemy e teste de conexão MySQL
│   ├── schemas.py             # Modelos Pydantic para validação de entrada
│   ├── main.py                # Servidor FastAPI, CORS e rotas principais
│   ├── routes/
│   │   ├── pecas.py           # Endpoints REST de item_estoque
│   │   ├── montadoras.py      # Endpoints REST de montadora
│   │   └── localizacoes.py    # Endpoints REST de localizacao
│   └── services/
│       └── estoque_service.py # Camada de regras de negócio e queries SQL
├── frontend/
│   └── app.py                 # Interface web Streamlit (4 abas operacionais)
├── scripts_etl/
│   ├── script.py              # Carga inicial (CSV -> MySQL 3FN)
│   └── atualizar_estoque.py   # Sincronização em lote (UPSERT)
├── database/
│   └── script.sql             # Dump SQL para recriação do banco e dados
├── dados/
│   └── estoque_total.csv      # Planilha base de inventário
├── tests/
│   └── test_crud.py           # Testes automatizados de integração CRUD
├── iniciar_sistema.bat        # Inicializador de produção (Windows/LAN)
├── .env.example               # Modelo de variáveis de ambiente
├── .gitignore
└── requirements.txt           # Dependências Python
```

---

## Banco de Dados (Modelo Relacional 3FN)

O schema `estoque_autopecas` é normalizado até a 3FN, separando atributos repetitivos em tabelas dimensionais integradas por chaves estrangeiras:

* **`montadora`** (`id_montadora` PK, `nome` UNIQUE)
* **`localizacao`** (`id_localizacao` PK, `descricao` UNIQUE)
* **`item_estoque`** (`SKU` PK, `Codigo_OEM`, `Nome_da_Peca`, `Lado_LE_LD`, `Modelo_Ano`, `Estado_da_Peca`, `Quantidade`, `Preco_Sugerido_BRL`, `Observacoes`, `Status`, `id_montadora` FK, `id_localizacao` FK)
* **`pedido_venda`** e **`item_pedido`** (módulo transacional preparado para integração de vendas)

As imagens das peças são mantidas fora do banco de dados (em diretórios nomeados pelo padrão `ITE - 0001` / `ITE - 703` na unidade configurada em `CAMINHO_BASE_HD`), preservando o desempenho das consultas e o tamanho do backup.

---

## Pré-requisitos

* **Python 3.12+** (testado em Python 3.13)
* **MySQL Server 8.0**
* **Git** https://github.com/CristovaoCM/Estoque_total.git
---

## Instalação e Execução Local

### 1. Clonar o projeto e criar o ambiente virtual
```powershell
cd C:\estoque_total
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Restaurar o banco de dados MySQL
Importe o arquivo `database/script.sql` pelo MySQL Workbench (**Server > Data Import**) ou via terminal:
```powershell
mysql -u root -p < database/script.sql
```

### 3. Configurar variáveis de ambiente
Crie o arquivo `.env` na raiz a partir do modelo `.env.example` e informe sua senha local do MySQL:
```env
DB_USER=root
DB_PASSWORD=sua_senha_mysql
DB_HOST=localhost
DB_PORT=3306
DB_NAME=estoque_autopecas

API_URL=http://localhost:8000
CAMINHO_BASE_HD=E:
```

### 4. Iniciar em modo de desenvolvimento
Abra dois terminais na raiz do projeto com a `venv` ativada:

* **Terminal 1 (Backend FastAPI):**
  ```powershell
  uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
  ```
* **Terminal 2 (Frontend Streamlit):**
  ```powershell
  streamlit run frontend/app.py
  ```

### 5. Iniciar em modo de produção (Rede Local / LAN)
Execute o arquivo **`iniciar_sistema.bat`** na raiz do projeto. Ele inicia a API restrita ao host local (`127.0.0.1:8000`) e disponibiliza a interface web na rede local (`0.0.0.0:8501`).

* **Interface Web (local):** `http://localhost:8501`
* **Interface Web (rede LAN):** `http://<HOSTNAME_DO_SERVIDOR>:8501`
* **Documentação interativa da API (Swagger):** `http://localhost:8000/docs`
* **Autenticação:** o acesso via rede local (LAN) não exige login na interface nesta versão; as credenciais de banco ficam isoladas no arquivo `.env`.

---

## Endpoints da API REST

| Recurso | Métodos | Descrição |
| :--- | :--- | :--- |
| `/health` | `GET` | Verifica status da API e conexão com o MySQL |
| `/pecas/` | `GET`, `POST` | Filtra peças (com `JOIN` nas dimensões) e cadastra novos SKUs |
| `/pecas/{sku}` | `GET`, `PUT`, `DELETE` | Consulta, atualiza e exclui um SKU específico |
| `/montadoras/` | `GET`, `POST` | Lista e cadastra montadoras |
| `/montadoras/{id}` | `PUT`, `DELETE` | Atualiza e exclui montadora (com validação de FK `409`) |
| `/localizacoes/` | `GET`, `POST` | Lista e cadastra localizações físicas |
| `/localizacoes/{id}` | `PUT`, `DELETE` | Atualiza e exclui localização (com validação de FK `409`) |

---

## Testes Automatizados CRUD

Com o servidor backend ativo na porta `8000`, execute:
```powershell
python tests/test_crud.py
```

O script valida automaticamente:
1. Conexão API + MySQL (`/health`);
2. Inserção (`POST`) em `montadora`, `localizacao` e `item_estoque`;
3. Consulta (`GET`) com `JOIN` entre as 3 tabelas;
4. Atualização (`PUT`) em todas as tabelas relacionadas;
5. Bloqueio de exclusão por integridade referencial (`409 Conflict`);
6. Exclusão (`DELETE`) em cascata controlada (filho antes dos pais) e confirmação de remoção (`404 Not Found`).

---

## Pipeline ETL (Sincronização via CSV)

Para atualizar alterações feitas na planilha `dados/estoque_total.csv` diretamente no banco (inserindo novos SKUs e sobrescrevendo modificações via `ON DUPLICATE KEY UPDATE`):
```powershell
python scripts_etl/atualizar_estoque.py
```