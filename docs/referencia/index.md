# Referência da API

Esta seção é gerada diretamente de `src/remora_fin` a cada build. A navegação lateral segue a hierarquia **pacote → módulo → classe ou função**, de maneira semelhante à referência do scikit-learn.

## Como navegar

1. expanda `remora_fin` na barra lateral;
2. escolha `services`, `schemas`, `commands` ou `ui`;
3. abra um módulo;
4. selecione a classe ou função desejada.

Cada página de classe contém:

- nome qualificado e assinatura completa;
- parâmetros ou campos, tipos e valores padrão;
- significado de `None` para parâmetros conhecidos;
- valores disponíveis para enums;
- descrição extraída da docstring;
- métodos, atributos, propriedades e retornos;
- código-fonte recolhível.

## Atalhos

| Objeto | Responsabilidade |
|---|---|
| [`AWSSession`](remora_fin/services/aws_service/AWSSession.md) | Sessões e clientes AWS síncronos e assíncronos |
| [`CostService`](remora_fin/services/cost_service/CostService.md) | Custos, breakdowns e tendências |
| [`ForecastService`](remora_fin/services/forecast_service/ForecastService.md) | Forecast nativo e estratégias locais |
| [`RecommendationService`](remora_fin/services/recommendation_service/RecommendationService.md) | Recomendações priorizadas e somente leitura |
| [`ReportService`](remora_fin/services/report_service/ReportService.md) | Exportação PDF, Excel, CSV, Markdown e JSON |
| [`CostBreakdown`](remora_fin/schemas/cost/CostBreakdown.md) | Contrato tipado de breakdown de custos |
| [`ForecastResult`](remora_fin/schemas/forecast/ForecastResult.md) | Série prevista e metadados do modelo |
| [`Recommendation`](remora_fin/schemas/recommendation/Recommendation.md) | Recomendação individual com evidências |

!!! info "Fonte da verdade"
    Assinaturas e membros são obtidos do código. Descrições vêm das docstrings. Ao modificar uma API pública, atualize sua docstring e execute `uv run invoke docs --no-serve --no-open-browser`.

