import json
from redis_config import redis_client
from schemas import Livro



CACHE_KEY = "livros"
CACHE_TTL = 60

async def salvar_livros_redis(livros: list[Livro]) -> None:
    """
    Salva a lista de livros no Redis como JSON.
    
    Args:
        livros: Lista de objetos Livro a serem salvos
    """
    dados_json = json.dumps([livro.model_dump() for livro in livros])
    await redis_client.set(
        name=CACHE_KEY,
        value=dados_json,
        ex=CACHE_TTL
)


async def deletar_livros_redis(livros: list[Livro]) -> None:
    """
    Deleta a lista de livros do Redis.
    """
    await redis_client.delete(CACHE_KEY)



async def buscar_livros_redis() -> list[Livro] | None:
    """
    Busca a lista de livros do Redis.
    
    Returns:
        Lista de objetos Livro ou None se não houver cache
    """
    dados_json = await redis_client.get(CACHE_KEY)
    if dados_json is None:
        return None
    return [Livro(**livro) for livro in json.loads(dados_json)]

