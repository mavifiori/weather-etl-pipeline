# weather-etl-pipeline

Pipeline de ETL automatizado para coleta, transformação e armazenamento de dados meteorológicos de São Paulo, orquestrado pelo Apache Airflow e containerizado com Docker.

---

## Arquitetura

```
┌─────────────────────┐     ┌──────────────────────┐     ┌─────────────────────┐
│   OpenWeatherMap    │────▶│   Apache Airflow      │────▶│     PostgreSQL      │
│       API           │     │  (CeleryExecutor)     │     │   (sp_weather)      │
└─────────────────────┘     └──────────────────────┘     └─────────────────────┘
                                       │
                              ┌────────┴────────┐
                              │                 │
                         ┌────▼────┐      ┌─────▼────┐
                         │  Redis  │      │  Worker  │
                         │(broker) │      │ (Celery) │
                         └─────────┘      └──────────┘
```

O pipeline segue o padrão **ETL** em três etapas encadeadas como tasks no Airflow:

1. **Extract** — Requisição à API do OpenWeatherMap para São Paulo. O JSON bruto é salvo localmente em `data/weather_data.json`.
2. **Transform** — O JSON é normalizado com `pandas`, colunas renomeadas para padrão snake_case, colunas desnecessárias removidas e campos de data/hora convertidos para o timezone `America/Sao_Paulo`. O resultado é serializado em Parquet.
3. **Load** — O Parquet é lido e carregado na tabela `sp_weather` do PostgreSQL via SQLAlchemy (modo `append`).

O DAG é executado **a cada hora** (`@hourly`) sem catchup.

---

## Tecnologias

| Camada | Tecnologia |
|---|---|
| Orquestração | Apache Airflow 3.1.7 (CeleryExecutor) |
| Linguagem | Python 3.12+ |
| Transformação | pandas |
| Banco de dados | PostgreSQL |
| ORM / Conexão DB | SQLAlchemy + psycopg2 |
| Message broker | Redis |
| Containerização | Docker / Docker Compose |
| Fonte de dados | OpenWeatherMap API (Current Weather) |
| Gerenciador de pacotes | uv |

---

## Estrutura do Projeto

```
pipeline_weather/
├── config/
│   ├── .env                  # Variáveis de ambiente (não versionado)
│   └── airflow.cfg           # Configuração do Airflow
├── dags/
│   └── weather_dag.py        # Definição do DAG ETL
├── data/
│   └── weather_data.json     # Dados brutos extraídos (gerado em runtime)
├── notebooks/
│   └── analysis_data.ipynb   # Análise exploratória dos dados
├── scripts/
│   └── run_local.py          # Script para execução local (sem Airflow)
├── src/
│   ├── extract_data.py       # Extração via OpenWeatherMap API
│   ├── transform_data.py     # Transformações com pandas
│   └── load_data.py          # Carga no PostgreSQL via SQLAlchemy
├── .env                      # Variáveis de ambiente raiz
├── .gitignore
├── .python-version
├── docker-compose.yaml       # Stack completa: Airflow + Redis + PostgreSQL
├── pyproject.toml
└── requirements.txt
```

---

## Pré-requisitos

- [Docker](https://www.docker.com/) e Docker Compose
- Chave de API do [OpenWeatherMap](https://openweathermap.org/api) (gratuita)

---

## Como Rodar

### 1. Clone o repositório

```bash
git clone https://github.com/seu-usuario/weather-etl-pipeline.git
cd weather-etl-pipeline
```

### 2. Configure as variáveis de ambiente

Crie o arquivo `config/.env` com base no exemplo abaixo:

```env
API_KEY=sua_chave_openweathermap
DB_USER=airflow
password=airflow
database=airflow
DB_HOST=postgres
```

### 3. Suba a stack com Docker Compose

```bash
docker-compose up -d
```

Aguarde todos os serviços iniciarem (pode levar alguns minutos na primeira execução).

### 4. Acesse o Airflow

Abra [http://localhost:8080](http://localhost:8080) no navegador.

- **Usuário:** `airflow`
- **Senha:** `airflow`

### 5. Ative o DAG

No painel do Airflow, localize o DAG `project_weather` e ative-o. Ele passará a executar automaticamente a cada hora.

### Execução local (sem Docker)

Para testar o pipeline fora do Airflow:

```bash
uv sync
python scripts/run_local.py
```

---

## Variáveis de Ambiente

| Variável | Descrição |
|---|---|
| `API_KEY` | Chave de acesso à OpenWeatherMap API |
| `DB_USER` | Usuário do PostgreSQL |
| `password` | Senha do PostgreSQL |
| `database` | Nome do banco de dados |
| `DB_HOST` | Host do PostgreSQL (padrão: `postgres`) |

---

## Schema da Tabela `sp_weather`

| Coluna | Tipo | Descrição |
|---|---|---|
| `datetime` | timestamp with tz | Data e hora da medição |
| `city_name` | varchar | Nome da cidade |
| `country` | varchar | Código do país |
| `temperature` | float | Temperatura atual (K) |
| `feels_like` | float | Sensação térmica (K) |
| `temp_min` / `temp_max` | float | Temperaturas mín/máx (K) |
| `humidity` | int | Umidade relativa (%) |
| `pressure` | int | Pressão atmosférica (hPa) |
| `wind_speed` | float | Velocidade do vento (m/s) |
| `weather_description` | varchar | Descrição do clima |
| `sunrise` / `sunset` | timestamp with tz | Nascer e pôr do sol |

---

## Licença

Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

---

## Créditos

Este projeto foi inspirado no trabalho de [@vbluuiza](https://github.com/vbluuiza).
