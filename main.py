import cache
from fastapi import FastAPI, HTTPException, status

from itertools import count

from time import perf_counter

from schemas import Livro, LivroCreate
from cache import (
    buscar_livros_redis,
    salvar_livros_redis,
    deletar_livros_redis
)

from contextlib import asynccontextmanager
from redis_config import redis_client


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        # Testar conexão com Redis
        await redis_client.ping()
        await deletar_livros_redis(livros)
        print("Conexão com Redis estabelecida")
       
        yield
    finally:
        await redis_client.aclose()

app = FastAPI(
title="Async library Redis",
lifespan=lifespan
)

# Gerador de ID único
contador_id = count(1)





# Base de dados em memória
livros: list[Livro] = []


@app.get("/livros", response_model=list[Livro])
async def get_livros(sem_cache: bool = False):
    """Retorna todos os livros"""
    inicio = perf_counter()
    if sem_cache:
        
        duracao = (perf_counter() - inicio) * 1000
        print(f"CACHE BYPASS | Tempo: {duracao:.3f} ms")
        return livros
    livros_cache = await buscar_livros_redis()
    if livros_cache is not None:
        
        duracao = (perf_counter() - inicio) * 1000
        print(f"CACHE HIT | Tempo: {duracao:.3f} ms")
        return livros_cache
    
    await salvar_livros_redis(livros)
    duracao = (perf_counter() - inicio) * 1000
    print(f"CACHE MISS | Tempo: {duracao:.3f} ms")
    return livros

@app.post("/livros", response_model=Livro, status_code=status.HTTP_201_CREATED)
async def criar_livro(livro: LivroCreate):
    """Cria um novo livro"""
    novo_livro = Livro(
        id=next(contador_id),
        **livro.model_dump()
    )
    livros.append(novo_livro)
    await deletar_livros_redis(livros)
    return novo_livro

@app.put("/livros/{id}", response_model=Livro, status_code=status.HTTP_200_OK)
async def atualizar_livro(id: int, livro: LivroCreate):
    """Atualiza um livro existente"""
    for i, livro_existente in enumerate(livros):
        if livro_existente.id == id:
            livros[i] = Livro(
                id=id,
                **livro.model_dump()
            )
            await deletar_livros_redis(livros)
            return livros[i]
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Livro não encontrado")

@app.delete("/livros/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def deletar_livro(id: int):
    """Deleta um livro"""
    for i, livro_existente in enumerate(livros):
        if livro_existente.id == id:
            livros.pop(i)
            await deletar_livros_redis(livros)
            return
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Livro não encontrado")
