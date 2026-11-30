# Exemplos completos

Os exemplos abaixo seguem o padrão “exemplo mínimo + interpretação”: mostram a configuração, a chamada, o tipo retornado e como ler o resultado. As datas são explícitas para tornar a consulta reproduzível.

## Breakdown de custos por serviço

```python
import asyncio
from datetime import date

from remora_fin.services import AWSSession, CostService


async def main() -> None:
    session = AWSSession(profile="finops-readonly", region="sa-east-1")
    costs = CostService(session=session)

    breakdown = await costs.get_cost_by_service_async(
        start=date(2026, 10, 1),
        end=date(2026, 11, 1),  # fim exclusivo
        metric="AmortizedCost",
        region="sa-east-1",
    )

    print(f"Total: {breakdown.total_cost} USD")
    for group in breakdown.groups[:5]:
        print(f"{group.key}: {group.cost} ({group.percentage:.1f}%)")


asyncio.run(main())
```

Fluxo dessa chamada:

```mermaid
sequenceDiagram
    participant A as Aplicação
    participant C as CostService
    participant K as CacheService
    participant AWS as Cost Explorer
    A->>C: get_cost_by_service_async(start, end, metric, region)
    C->>K: get_json(chave contextual)
    alt cache válido
        K-->>C: resposta
    else cache ausente
        C->>AWS: get_cost_and_usage
        AWS-->>C: páginas de custo
        C->>K: set_json(...)
    end
    C-->>A: CostBreakdown
```

## Forecast e intervalo de confiança

```python
import asyncio
from datetime import date

from remora_fin.schemas import ForecastMetric
from remora_fin.services import AWSSession, ForecastService


async def main() -> None:
    service = ForecastService(AWSSession(profile="finops-readonly"))
    result = await service.get_aws_native_forecast_async(
        start=date(2026, 11, 19),
        end=date(2026, 12, 19),
        metric=ForecastMetric.AMORTIZED_COST,
        granularity="DAILY",
        use_cache=True,
    )

    print(result.model_used)
    print(result.total_predicted_cost)
    for point in result.predictions[:3]:
        print(point.date, point.lower_bound, point.predicted_cost, point.upper_bound)


asyncio.run(main())
```

O gráfico abaixo é ilustrativo e mostra como interpretar limites, não valores reais da sua conta:

As linhas representam, de cima para baixo, limite superior, previsão central e limite inferior.

```mermaid
xychart-beta
    title "Forecast diário ilustrativo (USD)"
    x-axis [D1, D2, D3, D4, D5, D6, D7]
    y-axis "USD" 0 --> 160
    line [120, 128, 132, 140, 145, 150, 154]
    line [100, 105, 109, 115, 119, 122, 126]
    line [80, 82, 86, 90, 93, 95, 98]
```

## Recomendações com escopo reduzido

```python
import asyncio

from remora_fin.services import AWSSession, RecommendationService


async def main() -> None:
    service = RecommendationService(
        session=AWSSession(profile="finops-readonly", region="sa-east-1")
    )
    summary = await service.get_recommendations(
        days=14,
        services=["ec2", "rds"],
        required_tags=["owner", "cost-center"],
    )

    print("Achados:", summary.total_findings)
    print("Economia estimada:", summary.total_estimated_monthly_savings)
    for item in summary.recommendations:
        print(item.severity, item.resource_id, item.suggested_action)


asyncio.run(main())
```

`partial_failures` precisa ser inspecionado: uma lista não vazia indica que alguma fonte falhou, embora outros achados tenham sido preservados.

## Gerar um relatório em Markdown

```python
from pathlib import Path

from remora_fin.schemas import ReportConfig, ReportFormat
from remora_fin.services import ReportService

# `breakdown` é um CostBreakdown obtido no primeiro exemplo.
config = ReportConfig(
    format=ReportFormat.MARKDOWN,
    output_path=Path("reports/custos-outubro.md"),
    include_charts=True,
)

content = ReportService().generate_report(breakdown, config=config)
assert isinstance(content, str)
```

Quando `output_path=None`, o serviço apenas retorna o conteúdo. O comportamento de criar um nome automático em `reports/` pertence ao comando CLI `remora-fin report`.

## Testar sem acessar a AWS

A injeção de dependências permite usar `unittest.mock`:

```python
from unittest.mock import AsyncMock, Mock

from remora_fin.services import RecommendationService

session = Mock()
inventory = Mock()
inventory.list_resources_async = AsyncMock(return_value=[])

service = RecommendationService(
    session=session,
    inventory=inventory,
    pricing=Mock(),
    metrics=Mock(),
    governance=Mock(),
)
```

Para exemplos que acessam AWS, use sempre perfil somente leitura e uma conta não produtiva ao experimentar novos filtros.

