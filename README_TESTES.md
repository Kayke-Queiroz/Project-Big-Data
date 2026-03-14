# 🚀 API Catálogo de Produtos

Um sistema completo de gerenciamento de produtos (CRUD) em forma de API REST, focado em alta velocidade com cache em memória, exportação de relatórios avançados e persistência de dados em NoSQL. O projeto inclui uma interface web moderna e um pipeline de testes automatizado usando containers.

## 📌 Sobre o Projeto
O objetivo desta aplicação é fornecer um ecossistema completo para gerenciar um catálogo de produtos e seu histórico de alterações. 

Funcionalidades em destaque:
- **Alta Performance nas Leituras:** O projeto mantém os registros frequentemente acessados em cache, permitindo que as consultas sejam retornadas rapidamente sem onerar o banco de dados.
- **Data Lake (Exportação BI):** Geração nativa de planilhas Excel formatadas (incluindo gráficos) e arquivos Parquet otimizados para ferramentas de Business Intelligence (como Power BI).
- **Dashboard Web:** Interface front-end para acompanhar em tempo real métricas gerais da aplicação, como quantidades, relatórios e top-categorias.
- **Pipeline de Testes:** Conta com script de testes para validação de ponta a ponta (verificação de código, dependências e funcionamento de rotas da API).

## 🛠️ Tecnologias Utilizadas

### Backend e Dados
- **Python (Flask):** Framework minimalista e rápido para construção das rotas e lógica principal da API.
- **MongoDB:** Banco de dados NoSQL (orientado a documentos), utilizado para persistência dos produtos e do histórico completo de alterações (Logs).
- **Redis:** Servidor de banco de dados em memória, utilizado como camada de cache estruturado, garantindo leitura mais rápida.

### Processamento e Data Lake
- **Pandas:** Utilizado na manipulação das bases de dados em segundo plano.
- **Openpyxl:** Para geração limpa de planilhas e relatórios XLSX e injeção de gráficos.
- **PyArrow:** Para exportação de dados no formato colunar Parquet (foco em Data Lakes).

### Frontend
- **HTML5, CSS3 & JavaScript (Vanilla):** Utilizado para entrega de uma interface web fluida, responsiva e nativa servida pelo próprio servidor web do Flask.

### Orquestração e DevOps
- **Docker & Docker Compose:** Todo o ecossistema (API Flask, MongoDB, Redis) está consolidado em imagens e containers. 
- **Pytest:** Framework base utilizado para os scripts de validação e testes automatizados (unitários).

## 🚀 Como Executar Localmente

Você não precisa instalar bibliotecas Python extras na máquina; todo o ambiente funciona em containers com o auxílio do Docker Compose.

1. Inicie o utilitário **Docker Desktop** no seu computador.
2. Com o Docker rodando em plano de fundo, abra o terminal na pasta raiz e suba os recipientes:
   ```bash
   docker compose up --build
   ```
3. A aplicação estará disponível localmente pelas URLs:
   - Interface Web (Dashboard e CRUD): `http://localhost:5000`
   - Respostas Rest API: `http://localhost:5000/produtos`
   - Healthcheck: `http://localhost:5000/health`

Para encerrar a aplicação, basta executar:
```bash
docker compose down
```

## 🧪 Validando a Estrutura (Testes)

Para confirmar o status operacional do sistema de forma automatizada (funciona apenas no sistema Windows/PowerShell), rode no terminal:
```powershell
.\testar_tudo.bat
```
Ao executar, o projeto validará conectividade com os serviços do Docker, o código, os containers e efetuará dezenas de testes pelas rotas da API.
