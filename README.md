# AsyncLibrary Redis

API REST assíncrona para gerenciamento de livros, desenvolvida com Python, FastAPI e Redis, como parte das atividades práticas do curso de Desenvolvimento Full Stack Python da EBAC.

## 1. Sobre o projeto

O AsyncLibrary Redis tem como objetivo demonstrar a implementação de estratégias de cache em uma API REST, utilizando operações assíncronas, serialização de dados, expiração automática e invalidação de cache.

O projeto também inclui um benchmark automatizado para avaliar o impacto do Redis no desempenho da aplicação.

## 2. Tecnologias utilizadas

| Tecnologia | Versão |
|---|---|
| Python | 3.14.6 |
| FastAPI | 0.165.0 |
| Redis Server | 8.0.5 |
| Redis Python Client | 8.2.0 |
| Poetry | 2.4.1 |
| HTTPX | 0.29.0 |
| Uvicorn | 0.55.0 |

Ferramentas complementares:

- Pydantic
- Bruno
- Swagger UI
- Redis CLI
- Windows 11
- WSL2 com Ubuntu

## 3. Funcionalidades

- Cadastro de livros.
- Listagem de livros.
- Atualização de livros.
- Exclusão de livros.
- Validação de dados com Pydantic.
- Conexão assíncrona com Redis.
- Serialização e desserialização em JSON.
- Implementação do padrão Cache-aside.
- Expiração automática do cache com TTL de 60 segundos.
- Invalidação do cache após alterações nos dados.
- Gerenciamento da conexão Redis com Lifespan.
- Monitoramento de latência.
- Benchmark comparativo automatizado.

## 4. Estrutura do projeto

| Arquivo | Responsabilidade |
|---|---|
| main.py | Endpoints, operações CRUD e ciclo de vida da aplicação |
| schemas.py | Modelos e validação de dados |
| redis_config.py | Configuração do cliente Redis |
| cache.py | Armazenamento, recuperação e invalidação do cache |
| benchmark.py | Testes comparativos de desempenho |
| pyproject.toml | Configuração e dependências |
| poetry.lock | Controle das versões das dependências |
| README.md | Documentação do projeto |

## 5. Estratégia de cache

A aplicação utiliza o padrão Cache-aside.

Quando uma requisição GET é recebida, a aplicação consulta inicialmente o Redis.

**Cache Hit:** caso os dados estejam disponíveis, eles são recuperados, desserializados e retornados ao cliente.

**Cache Miss:** caso a chave não exista, os dados são recuperados da lista em memória, armazenados no Redis e retornados ao cliente.

**Cache Bypass:** permite consultar diretamente a fonte original sem utilizar o Redis, por meio do parâmetro `sem_cache=true`.

### Configuração do cache

| Configuração | Valor |
|---|---|
| Host | localhost |
| Porta | 6379 |
| Banco Redis | 0 |
| Chave | livros |
| TTL | 60 segundos |
| Formato | JSON |

### Funções de gerenciamento

- `salvar_livros_redis()`: serializa e armazena a lista de livros no Redis.
- `buscar_livros_redis()`: recupera e desserializa os dados armazenados.
- `deletar_livros_redis()`: remove a chave utilizada pelo cache.

### Invalidação

Após uma operação POST, PUT ou DELETE bem-sucedida, a chave do cache é removida.

A próxima requisição GET reconstrói o cache com os dados atualizados.

O cache também é invalidado durante a inicialização da aplicação, evitando a utilização de dados antigos após a reinicialização da lista em memória.

## 6. Instalação

### Pré-requisitos

- Python compatível com o projeto.
- Poetry.
- Redis Server.
- Terminal PowerShell ou Linux.

Na raiz do projeto, instale as dependências:

```bash
poetry install
```

### Configuração do Redis no Ubuntu/WSL

Caso o Redis ainda não esteja instalado:

```bash
sudo apt update
sudo apt install redis-server
```

Inicie o serviço:

```bash
sudo service redis-server start
```

Verifique a conexão:

```bash
redis-cli ping
```

Resultado esperado:

```text
PONG
```

### Alternativa utilizando Docker

```bash
docker run -d --name asynclibrary-redis -p 127.0.0.1:6379:6379 redis:8.0.5
```

Utilize apenas uma das opções de execução do Redis para evitar conflitos na porta 6379.

## 7. Executando a aplicação

Na raiz do projeto:

```bash
poetry run uvicorn main:app --port 8000
```

A API estará disponível em:

- API: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## 8. Endpoints

| Método | Endpoint | Descrição | Status |
|---|---|---|---|
| GET | /livros | Lista os livros utilizando cache | 200 |
| GET | /livros?sem_cache=true | Lista os livros sem utilizar cache | 200 |
| POST | /livros | Cadastra um livro | 201 |
| PUT | /livros/{id} | Atualiza um livro | 200 |
| DELETE | /livros/{id} | Exclui um livro | 204 |

As operações de atualização e exclusão retornam HTTP 404 quando o livro informado não existe.

## 9. Exemplos de utilização

Os comandos abaixo utilizam a sintaxe Bash e podem ser executados no Ubuntu/WSL.

### Cadastrar um livro

```bash
curl -X POST "http://127.0.0.1:8000/livros" \
-H "Content-Type: application/json" \
-d '{
  "titulo": "Clean Code",
  "autor": "Robert C. Martin",
  "ano_publicacao": 2008,
  "disponivel": true
}'
```

### Listar livros

```bash
curl http://127.0.0.1:8000/livros
```

### Listar livros sem cache

```bash
curl "http://127.0.0.1:8000/livros?sem_cache=true"
```

### Atualizar um livro

```bash
curl -X PUT "http://127.0.0.1:8000/livros/1" \
-H "Content-Type: application/json" \
-d '{
  "titulo": "Clean Code",
  "autor": "Robert C. Martin",
  "ano_publicacao": 2008,
  "disponivel": false
}'
```

### Excluir um livro

```bash
curl -X DELETE "http://127.0.0.1:8000/livros/1"
```

Substitua o ID 1 pelo identificador do livro cadastrado, quando necessário.

## 10. Verificação do cache

Acesse o Redis CLI:

```bash
redis-cli
```

Verifique se a chave existe:

```bash
EXISTS livros
```

Consulte os dados armazenados:

```bash
GET livros
```

Verifique o tempo restante de expiração:

```bash
TTL livros
```

Resultados possíveis do TTL:

- Valor positivo ou zero: tempo restante de expiração.
- -1: chave existente sem expiração.
- -2: chave inexistente.

Para testar a invalidação, execute uma operação de cadastro, atualização ou exclusão bem-sucedida e consulte novamente a existência da chave.

## 11. Benchmark de desempenho

O arquivo `benchmark.py` realiza testes comparativos utilizando HTTPX e `perf_counter()`.

Para executar o benchmark, mantenha o Redis e a API em funcionamento:

```bash
poetry run python benchmark.py
```

### Metodologia

Foram realizadas 300 requisições HTTP sequenciais, distribuídas em três cenários:

- 100 requisições sem cache.
- 100 requisições no cenário Cache Hit.
- 100 requisições no cenário Cache Miss.

O benchmark utiliza requisições de aquecimento e, no cenário Cache Miss, remove a chave Redis antes de cada requisição medida.

O tempo de preparação do cache não é incluído no cronômetro.

As métricas coletadas são:

- Latência média.
- Latência mínima.
- Latência máxima.
- Percentil 95 (P95).

### Resultados obtidos

| Métrica | Sem cache | Cache Hit | Cache Miss |
|---|---:|---:|---:|
| Requisições | 100 | 100 | 100 |
| Média | 8,152 ms | 9,743 ms | 11,488 ms |
| Mínimo | 7,500 ms | 9,112 ms | 10,765 ms |
| Máximo | 9,165 ms | 10,970 ms | 21,426 ms |
| P95 | 8,602 ms | 10,407 ms | 12,055 ms |

### Análise dos resultados

O acesso direto à lista em memória apresentou a menor latência média.

O cenário Cache Hit apresentou um aumento de aproximadamente 19,52% na latência média em relação ao acesso sem cache.

O cenário Cache Miss apresentou um aumento de aproximadamente 40,92%.

Esse comportamento é esperado para a arquitetura atual, pois a fonte original já está armazenada na memória do processo Python.

A utilização do Redis adiciona operações de comunicação entre processos, serialização e desserialização de dados.

Em aplicações que utilizam bancos de dados remotos, consultas complexas ou serviços externos, o cache pode contribuir para reduzir a latência e a carga sobre a fonte original.

Os resultados demonstram a importância de avaliar o contexto da aplicação antes de implementar estratégias de otimização.

## 12. Limitações

- Os livros são armazenados em memória e não possuem persistência após a reinicialização da aplicação.
- A arquitetura atual foi projetada para execução com um único worker.
- Não há proteção completa contra condições de corrida entre leituras e invalidações concorrentes.
- A aplicação depende da disponibilidade do Redis.
- O parâmetro de bypass foi desenvolvido para fins de aprendizado e benchmark.
- Os resultados de desempenho representam uma execução local e não devem ser generalizados para ambientes de produção.

## 13. Melhorias futuras

- Integração com PostgreSQL.
- Persistência dos dados com SQLAlchemy.
- Implementação de testes automatizados com Pytest.
- Tratamento de indisponibilidade do Redis.
- Proteção contra Cache Stampede.
- Implementação de Singleflight.
- Monitoramento com métricas de Cache Hit e Cache Miss.
- Testes de carga e concorrência.
- Containerização com Docker Compose.

## 14. Conclusão

O projeto permitiu aplicar conceitos de programação assíncrona, desenvolvimento de APIs REST, gerenciamento de cache, invalidação de dados e análise de desempenho.

A implementação demonstrou que a utilização de cache deve ser orientada pelas características da arquitetura e por resultados mensuráveis, e não apenas pela adoção de uma tecnologia.

## Autor

**Schnev Thompson**

Estudante de Desenvolvimento Full Stack Python — EBAC.

GitHub: https://github.com/Schnev-dev

Projeto desenvolvido para fins educacionais.