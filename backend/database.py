from sqlalchemy import create_engine, text
from backend.config import DATABASE_URL

engine = create_engine(DATABASE_URL, pool_pre_ping=True)

def testar_conexao() -> bool:
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    return True