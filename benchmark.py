import asyncio
import httpx
from time import perf_counter
from statistics import mean
from math import ceil
from redis_config import redis_client
from cache import CACHE_KEY

URL_SEM_CACHE = "http://127.0.0.1:8000/livros?sem_cache=true"
URL_COM_CACHE = "http://127.0.0.1:8000/livros"
TOTAL_REQUESTS = 100

async def executar_benchmark(
    url: str,
    warmup: bool = False,
    forcar_miss: bool = False
) -> list[float]:
    """Executa requisições HTTP e retorna as latências."""
    tempos: list[float] = []

    async with httpx.AsyncClient(timeout=10.0) as client:
        if warmup:
            response = await client.get(url)
            response.raise_for_status()
        for _ in range(TOTAL_REQUESTS):
            if forcar_miss:
                await redis_client.delete(CACHE_KEY)
            inicio = perf_counter()
            response = await client.get(url)
            duracao = (perf_counter() - inicio) * 1000
            response.raise_for_status()
            tempos.append(duracao)
    return tempos


def calcular_estatisticas(tempos: list[float]) -> dict:
    """Calcula as estatísticas das latências."""
    if not tempos:
        raise ValueError("A lista de tempos não pode estar vazia.")
    tempos_ordenados = sorted(tempos)
    indice = ceil(0.95 * len(tempos)) - 1
    p95 = tempos_ordenados[indice]
    return {
        "total": len(tempos),
        "media": mean(tempos),
        "minimo": min(tempos),
        "maximo": max(tempos),
        "p95": p95
    }


def exibir_resultados(nome: str, estatisticas: dict) -> None:
    """Exibe as estatísticas de um cenário."""
    print(f"--- {nome} ---")
    print(f"Total de requisições: {estatisticas['total']}")
    print(f"Latência média: {estatisticas['media']:.3f} ms")
    print(f"Latência mínima: {estatisticas['minimo']:.3f} ms")
    print(f"Latência máxima: {estatisticas['maximo']:.3f} ms")
    print(f"P95: {estatisticas['p95']:.3f} ms")
    print()


async def main():
    """Executa os três cenários de benchmark."""
    try:
        # Cenário 1: Sem cache
        tempos_sem_cache = await executar_benchmark(
            URL_SEM_CACHE,
            warmup=True
        )
        estatisticas_sem_cache = calcular_estatisticas(
            tempos_sem_cache
        )
        exibir_resultados(
            "Sem cache", estatisticas_sem_cache
        )

        # Cenário 2: Cache Hit
        tempos_com_cache = await executar_benchmark(
            URL_COM_CACHE,
            warmup=True
        )
        estatisticas_com_cache = calcular_estatisticas(
            tempos_com_cache
        )
        exibir_resultados(
            "Cache Hit", estatisticas_com_cache
        )

        # Cenário 3: Cache Miss
        tempos_cache_miss = await executar_benchmark(
            URL_COM_CACHE,
            warmup=True,
            forcar_miss=True
        )
        estatisticas_cache_miss = calcular_estatisticas(
            tempos_cache_miss
        )
        exibir_resultados(
            "Cache Miss", estatisticas_cache_miss
        )

    finally:
        await redis_client.aclose()


if __name__ == "__main__":
    asyncio.run(main())
