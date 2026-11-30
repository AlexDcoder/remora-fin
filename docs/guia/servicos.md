# Serviços e parâmetros

Serviços encapsulam I/O e regras de negócio. Eles recebem dependências no construtor, o que permite substituir AWS, cache, inventário ou métricas por objetos controlados em testes.

## Infraestrutura

| Classe | Parâmetros principais | Responsabilidade |
|---|---|---|
| `AWSSession` | `region="us-east-1"`, `profile="default"` | Mantém sessões síncronas e assíncronas por par perfil/região |
| `CacheService` | `cache_dir=None`, `enabled=True`, `ttl_seconds=3600` | Persiste respostas JSON e DataFrames Parquet com expiração |
| `ConfigService` | sem parâmetros públicos | Carrega e salva `~/.remora/config.json` |
| `ConfigBuilder` | sem parâmetros | Monta `AppSettings` com API fluente |
| `FinOpsLocalStore` | `data_dir=None` | Persiste budgets, histórico, alertas e decisões locais |

### `AWSSession`

`AWSSession` é um multiton: chamadas com o mesmo `profile` e `region` reutilizam a mesma instância. `profile` seleciona as credenciais boto3; `region` define o endpoint regional para os clientes que dependem de região.

```python
from remora_fin.services import AWSSession

session = AWSSession(profile="finops-readonly", region="sa-east-1")

if not session.validate_credentials():
    raise RuntimeError("Credenciais AWS inválidas")

identity = session.get_caller_identity()
print(identity["account"], identity["arn"])
```

!!! note
    O Cost Explorer usa endpoint global, mas região ainda participa do escopo do cache e dos demais clientes AWS.

### `ConfigBuilder`

Cada método `with_*` atualiza uma seção e retorna o próprio builder. `build()` produz um `AppSettings` validado.

```python
from remora_fin.services import ConfigBuilder

settings = (
    ConfigBuilder()
    .with_aws_profile("finops-readonly")
    .with_region("sa-east-1")
    .with_cache_enabled(True)
    .with_cache_ttl(1800)
    .with_theme("dark")
    .build()
)
```

## Serviços analíticos

| Classe | Construtor | Resultado principal |
|---|---|---|
| `CostService` | `session=None`, `cache=None` | `CostSummary`, `CostBreakdown`, `CostTrend` |
| `AnomalyService` | `session=None`, `cache=None` | `AnomalyReport` |
| `ForecastService` | `session=None`, `cost_service=None`, `cache=None` | `ForecastResult`, `ForecastComparison` |
| `InventoryService` | `session=None`, `cache=None` | lista de recursos normalizados |
| `MetricsService` | `session=None`, `cache=None` | `MetricSummary` |
| `PricingService` | `session=None`, `cache=None` | `PricingDetail` |
| `GovernanceService` | `session=None`, `cache=None` | resumo de conformidade de tags |
| `UnitEconomicsService` | `session=None`, serviços opcionais | indicadores de eficiência por serviço |
| `RecommendationService` | sessão e quatro dependências opcionais | `RecommendationSummary` |
| `ReportService` | sem parâmetros | `str` ou `bytes`, conforme o formato |

Parâmetros de dependência com `None` criam a implementação padrão. Passe explicitamente objetos alternativos em testes ou quando precisar compartilhar cache e sessão.

## `CostQueryBuilder`

O builder produz o dicionário aceito por `get_cost_and_usage`. A chamada `with_time_period()` é obrigatória; as demais têm padrões seguros.

| Método | Parâmetro | Valores e efeito |
|---|---|---|
| `with_time_period` | `start`, `end` | Datas; `end` é exclusivo |
| `with_granularity` | `granularity` | `DAILY` ou `MONTHLY` |
| `with_metric` | `metric` | Uma métrica presente em `VALID_METRICS` |
| `with_filter` | `key`, `value`, `match_option="EQUALS"` | Dimensão conhecida ou tag; vários filtros formam `And` |
| `with_group_by` | `group_type`, `key` | Tipo `DIMENSION`, `TAG` ou `COST_CATEGORY` |
| `build` | nenhum | Valida e devolve um novo dicionário de consulta |

```python
from datetime import date

from remora_fin.services import CostQueryBuilder

query = (
    CostQueryBuilder()
    .with_time_period(date(2026, 10, 1), date(2026, 11, 1))
    .with_granularity("DAILY")
    .with_metric("AmortizedCost")
    .with_filter("REGION", "sa-east-1")
    .with_group_by("DIMENSION", "SERVICE")
    .build()
)
```

## Seleção de serviços em recomendações

```mermaid
flowchart TD
    A[services=None] --> ALL[EC2 + RDS + Lambda + S3 + Tags]
    B[services fornecido] --> N[Normaliza para minúsculas]
    N --> EC2{contém ec2?}
    N --> RDS{contém rds?}
    N --> L{contém lambda?}
    N --> S3{contém s3?}
    EC2 -->|sim| E[Regra EC2]
    RDS -->|sim| R[Regra RDS]
    L -->|sim| F[Regra Lambda]
    S3 -->|sim| S[Regra S3]
    E --> G[Ordena e agrega]
    R --> G
    F --> G
    S --> G
```

`RecommendationService.get_recommendations(days=14, services=None, required_tags=None)` usa:

- `days`: janela das métricas; não altera a estimativa mensal já normalizada;
- `services`: restringe coletores e reduz chamadas AWS;
- `required_tags`: habilita regras de governança para as chaves informadas;
- `None`: todos os serviços suportados, ou nenhuma tag obrigatória quando aplicado a `required_tags`.

## Estratégias de relatório

`ReportService` escolhe o formatter por `ReportConfig.format`.

```mermaid
flowchart LR
    D[Schema de entrada] --> RS[ReportService]
    RS --> PDF[PDFFormatter → bytes]
    RS --> XLS[ExcelFormatter → bytes]
    RS --> CSV[FastTableFormatter → str]
    RS --> MD[MarkdownFormatter → str]
    RS --> JSON[JSONFormatter → str]
```

Consulte as assinaturas completas na [referência de serviços](../referencia/remora_fin/services/index.md).

