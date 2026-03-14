## 🚀 API Catálogo de Produtos — Flask + MongoDB + Redis

Sistema completo de gerenciamento de produtos com API REST, cache em Redis, interface web moderna, exportação para Excel/BI e pipeline de testes automatizados.

### 🛠️ Tecnologias Utilizadas

| Categoria | Tecnologia | Versão | Uso |
|-----------|------------|--------|-----|
| **Backend** | Flask | 3.0.3 | Framework web e API REST |
| **Banco de Dados** | MongoDB | Latest | Persistência NoSQL |
| **Cache** | Redis | Latest | Cache em memória |
| **Containerização** | Docker + Docker Compose | Latest | Orquestração de serviços |
| **Processamento** | Pandas | 2.2.3 | Manipulação de dados |
| **Excel** | Openpyxl | 3.1.2 | Geração de Excel com gráficos |
| **BI** | PyArrow | 17.0.0 | Exportação Parquet |
| **Testes** | Pytest | 7.4.3 | Framework de testes |
| **Frontend** | HTML5 + CSS3 + JS | Vanilla | Interface web moderna |

### ✅ O que foi implementado
- ✅ API REST completa em Flask (`/produtos`) com CRUD, validação de payload e serialização amigável de ObjectIds.
- ✅ Persistência NoSQL com MongoDB, organizada em repositórios (`app/models/product_repository.py`) para manter a lógica de dados isolada.
- ✅ Cache de leitura em Redis: GETs batem primeiro no cache, HITs retornam sinalizados; escritas invalidam as chaves relevantes.
- ✅ Interface web moderna (HTML + CSS + JS vanilla) com design laranja/branco, servida pelo próprio Flask.
- ✅ Dashboard analítico em tempo real + histórico de alterações persistido em Mongo (`/produtos/dashboard` e `/produtos/historico`).
- ✅ Exportador para Excel com gráficos dinâmicos (pizza, barras, distribuição) e Parquet para BI (Power BI, Excel, etc.).
- ✅ Orquestração completa via Docker Compose (API Flask + MongoDB + Redis) - tudo em containers.
- ✅ Sistema de testes automatizados com pipeline de validação completo (19 testes, validação de código, dependências).

### 🏗️ Arquitetura do Sistema

```
┌─────────────────────────────────────────────────────────┐
│                    Interface Web                         │
│         (HTML + CSS + JavaScript Vanilla)                │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│              Flask Application (API)                    │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │  Blueprint   │  │  Blueprint   │  │  Blueprint   │ │
│  │   /produtos  │  │     /ui      │  │   /health    │ │
│  └──────┬───────┘  └──────────────┘  └──────────────┘ │
│         │                                               │
│         ▼                                               │
│  ┌──────────────────────────────────────┐             │
│  │      Cache Layer (Redis)             │             │
│  │  - products:all                       │             │
│  │  - products:<id>                      │             │
│  └──────┬───────────────────┬────────────┘             │
│         │                   │                           │
│         ▼ (MISS)           │ (HIT)                     │
│  ┌──────────────────────────────────────┐             │
│  │   Product Repository (MongoDB)       │             │
│  │  - products collection               │             │
│  │  - history collection                │             │
│  └──────────────────────────────────────┘             │
└─────────────────────────────────────────────────────────┘
```

### 📁 Estrutura do Projeto

```
bd/
├── app/
│   ├── __init__.py              # Inicialização Flask
│   ├── routes/
│   │   ├── products.py          # Rotas CRUD + exportação
│   │   └── ui.py                # Rotas da interface web
│   ├── models/
│   │   └── product_repository.py # Lógica de acesso MongoDB
│   ├── utils/
│   │   └── helpers.py           # Funções auxiliares
│   ├── static/
│   │   └── js/
│   │       └── app.js           # Lógica frontend
│   └── templates/
│       └── index.html           # Interface web
├── tests/
│   ├── test_api.py              # Testes da API (10 testes)
│   ├── test_utils.py            # Testes utilitários (7 testes)
│   └── test_export.py           # Testes de exportação (2 testes)
├── scripts/
│   ├── run_tests.py             # Pipeline de validação
│   ├── validate_code.py        # Validação de sintaxe
│   └── test_api_local.py       # Testes locais da API
├── data_lake/                   # Exportações (Parquet + Excel)
├── docker-compose.yml           # Orquestração de containers
├── Dockerfile                   # Imagem da API Flask
├── requirements.txt             # Dependências Python
├── pytest.ini                   # Configuração pytest
├── testar_tudo.bat              # Script único de testes
└── README.md                    # Este arquivo
```

### 🚀 Passo a passo (Docker - Tudo em um comando!)

1. **Ligue o Docker Desktop** (ícone na bandeja → "Running"). Sem ele, os containers não sobem.

2. **Execute o Docker Compose** (tudo sobe junto: API Flask + MongoDB + Redis):
   ```powershell
   PS C:\Users\Kayke> cd "C:\Users\Kayke\OneDrive\Área de Trabalho\bd"
   PS C:\Users\Kayke\OneDrive\Área de Trabalho\bd> docker compose up --build
   ```
   - Na primeira vez, o `--build` constrói a imagem da API.
   - Todos os serviços (API, MongoDB, Redis) sobem automaticamente.
   - Adicione `-d` se quiser deixar rodando em background: `docker compose up -d --build`

3. **Acesse a aplicação**:
   - Interface web: `http://localhost:5000`
   - API REST: `http://localhost:5000/produtos`
   - Health check: `http://localhost:5000/health`

4. **Encerrar**:
   ```powershell
   docker compose down
   ```
   - Para ver os logs: `docker compose logs -f api`
   - Para reconstruir após mudanças: `docker compose up --build`

### 📊 Data Lake + Business Intelligence

- **Exportar via UI**: Botão "📊 Baixar Excel com Gráficos" na interface web chama `POST /produtos/exportar` e faz download automático de arquivo Excel com 3 abas (Produtos, Histórico, Dashboard com gráficos).
- **Exportar via CLI** (dentro do container):
  ```powershell
  docker compose exec api flask export-lake
  ```
- **Arquivos gerados**:
  - `data_lake/produtos_latest.parquet` - Última versão de produtos
  - `data_lake/historico_produtos_latest.parquet` - Última versão do histórico
  - Versões datadas em `data_lake/produtos/<timestamp>.parquet`, etc.
  - `data_lake/manifest.json` - Metadados de cada dataset (linhas, caminhos, horários)
- **Conectar no Power BI / Excel**:
  1. Abra o Power BI Desktop → `Obter Dados` → `Parquet`.
  2. Aponte para o arquivo `produtos_latest.parquet` e `historico_produtos_latest.parquet`.
  3. Monte visuais (ex.: contagem de produtos por categoria, timeline de ações).
  4. Atualize os arquivos executando novamente o botão da UI ou o comando `flask export-lake`.

### 🔄 Fluxo de Cache e Invalidação

**Leitura (GET):**
- `GET /produtos` e `GET /produtos/<id>`:
  1. Primeiro checam Redis (`products:all` ou `products:<id>`)
  2. **Cache HIT** → Retorna dados com `from_cache = true` (badge verde na UI)
  3. **Cache MISS** → Consulta MongoDB, retorna dados e grava no Redis com TTL (60s padrão)

**Escrita (POST/PUT/DELETE):**
- Persistem no MongoDB primeiro
- Depois invalidam `products:all` e a chave específica do item alterado
- Garante que próxima leitura busque dados atualizados do MongoDB

### ⚙️ Variáveis de Ambiente

| Variável | Padrão | Descrição |
|----------|--------|-----------|
| `MONGO_URI` | `mongodb://mongo:27017` | URI de conexão MongoDB |
| `MONGO_DB` | `catalogo_produtos` | Nome do banco de dados |
| `REDIS_HOST` | `redis` | Host do Redis |
| `REDIS_PORT` | `6379` | Porta do Redis |
| `REDIS_DB` | `0` | Database do Redis |
| `CACHE_TTL_SECONDS` | `60` | TTL do cache (segundos) |
| `DATA_LAKE_PATH` | `data_lake` | Caminho para exportações |

Podem ser definidas via `.env`, `.flaskenv` ou diretamente no `docker-compose.yml`.

### 📋 Roteiro Sugerido para Apresentação

1. **Criar produto** (`POST /produtos` ou formulário "Novo produto")
2. **Listar duas vezes** e mostrar o badge "Resposta via Redis" na segunda chamada (provar o cache)
3. **Mostrar dashboard** atualizando automaticamente (cards + top categorias)
4. **Atualizar um item** e destacar a nova linha no histórico (evento "ATUALIZADO")
5. **Exportar para Excel** e mostrar os gráficos gerados
6. **Remover item** e evidenciar a entrada "REMOVIDO" e a queda de métricas
7. **Executar pipeline de testes** (`.\testar_tudo.bat`) para mostrar validação completa

### 🧪 Pipeline de Testes e Validação

O projeto inclui um **sistema completo de testes automatizados** que valida todo o código antes de deploy ou apresentação.

#### **🚀 Como usar o Pipeline:**

**Forma mais fácil (recomendada):**
```powershell
# Duplo clique no arquivo ou execute no PowerShell:
.\testar_tudo.bat
```

Este script único executa **tudo automaticamente**:
- ✅ Verifica se Docker está instalado e funcionando
- ✅ Verifica se Docker Compose está disponível
- ✅ Mostra status dos containers (API, MongoDB, Redis)
- ✅ Lista todas as dependências Python instaladas
- ✅ Executa o pipeline completo de validação

#### **📋 O que o pipeline testa:**

1. **✅ Dependências** - Verifica se todas as bibliotecas do `requirements.txt` estão instaladas
2. **✅ Estrutura de arquivos** - Valida se todos os arquivos necessários existem (`app/`, `tests/`, `scripts/`, etc.)
3. **✅ Sintaxe Python** - Verifica se o código não tem erros de sintaxe em todos os arquivos `.py`
4. **✅ Docker** - Confirma que Docker está funcionando e acessível
5. **✅ Docker Compose** - Verifica se o Docker Compose está disponível
6. **✅ Testes automatizados** - Executa 19 testes completos (API, utilitários, exportação)

#### **📊 Testes Implementados:**

| Arquivo | Testes | Cobertura |
|---------|--------|-----------|
| `test_api.py` | 10 testes | Health check, CRUD completo, dashboard, histórico, exportação |
| `test_utils.py` | 7 testes | Validação de payloads, merge de dados, ObjectId |
| `test_export.py` | 2 testes | Criação de arquivos Excel/Parquet, estrutura do manifesto |

**Total: 19 testes automatizados**

#### **✅ Resultado Esperado:**

Quando tudo está funcionando, você verá:

```
✅ Verificando Docker...
✅ Docker instalado: v24.x.x
✅ Docker Compose disponível: v2.x.x

✅ Verificando serviços Docker...
✅ Container 'api' está rodando
✅ Container 'mongo' está rodando
✅ Container 'redis' está rodando

✅ Executando pipeline de validação...
✅ dependencies: OK
✅ file_structure: OK
✅ syntax: OK
✅ docker: OK
✅ docker_compose: OK
✅ pytest: OK

🎉 Todas as validações passaram!
19 passed, 7 warnings in 2.64s
```

#### **🔧 Executar Testes Específicos:**

```powershell
# Executar apenas testes pytest (dentro do Docker)
docker compose exec api pytest tests/ -v

# Executar apenas testes da API
docker compose exec api pytest tests/test_api.py -v

# Executar apenas validação de código
docker compose exec api python scripts/validate_code.py

# Executar pipeline completo manualmente (dentro do Docker)
docker compose exec api python scripts/run_tests.py
```

#### **⚠️ Troubleshooting:**

- **"Docker não está instalado"**: Instale o Docker Desktop e certifique-se de que está rodando
- **"Container não está rodando"**: Execute `docker compose up -d` antes de rodar o pipeline
- **"Testes falhando"**: Verifique se os containers estão saudáveis com `docker compose ps`
- **"Dependências não encontradas"**: Reconstrua a imagem com `docker compose up --build`

### 🎨 Interface Web

- **Design moderno** com cores laranja (`#ff6b35`) e branco, totalmente responsivo
- Servida por `@ui.index` + fallback `root_index` para garantir disponibilidade
- **Dashboard em tempo real** com 4 cards de métricas + top categorias
- **Formulários CRUD** completos com validação
- **Timeline visual** do histórico de alterações
- **Badge de cache** indica se dados vieram do Redis ou MongoDB
- `app/static/js/app.js` gerencia todas as interações (API, formulários, dashboard, exportação)

### ⚡ Comandos Rápidos

| Ação | Comando |
|------|---------|
| **Iniciar tudo** | `docker compose up --build` |
| **Iniciar em background** | `docker compose up -d --build` |
| **Parar tudo** | `docker compose down` |
| **Ver logs** | `docker compose logs -f api` |
| **Executar pipeline** | `.\testar_tudo.bat` |
| **Testes pytest** | `docker compose exec api pytest tests/ -v` |
| **Exportar dados** | `docker compose exec api flask export-lake` |
| **Acessar MongoDB** | `docker compose exec mongo mongosh` |
| **Acessar Redis** | `docker compose exec redis redis-cli` |
| **Reconstruir** | `docker compose up --build --force-recreate` |

### 📚 Endpoints da API

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| `GET` | `/health` | Health check da aplicação |
| `GET` | `/produtos` | Lista todos os produtos (com cache) |
| `GET` | `/produtos/<id>` | Busca produto por ID (com cache) |
| `POST` | `/produtos` | Cria novo produto |
| `PUT` | `/produtos/<id>` | Atualiza produto existente |
| `DELETE` | `/produtos/<id>` | Remove produto |
| `GET` | `/produtos/dashboard` | Métricas e estatísticas |
| `GET` | `/produtos/historico` | Histórico de alterações |
| `POST` | `/produtos/exportar` | Exporta para Excel (download) |

---

## 📝 Notas Finais

- **Tudo roda em Docker**: Não é necessário instalar Python, MongoDB ou Redis localmente
- **Hot Reload ativado**: Mudanças no código são refletidas automaticamente
- **Testes automatizados**: Execute `.\testar_tudo.bat` antes de qualquer deploy
- **Exportação dupla**: Excel para visualização imediata, Parquet para BI profissional

**Desenvolvido com ❤️ usando Flask, MongoDB, Redis e Docker**

