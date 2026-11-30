# Metodologia

Esta seção registra como o Remora-Fin transforma dados AWS em informação de decisão. Cada análise deve deixar explícitos origem, janela temporal, unidade, agregação, premissas e limitações.

O texto descreve o código atual. Quando uma justificativa está registrada em comentários, nomes ou padrões implementados, ela é apresentada como **decisão**. Quando decorre apenas do comportamento observado, é apresentada como **efeito** ou **trade-off**, não como intenção histórica do autor.

## Princípios

1. **Rastreabilidade:** resultados devem apontar para uma API, métrica ou estado local identificável.
2. **Reprodutibilidade:** perfil, conta, região, período, granularidade e filtros fazem parte do contexto.
3. **Precisão monetária:** valores monetários usam `Decimal` nos contratos de domínio.
4. **Separação entre fato e heurística:** custo observado não é apresentado como economia potencial, e recomendação não é execução.
5. **Falha segura:** ausência de telemetria não equivale a ociosidade.
6. **Somente leitura por padrão:** decisões e aprovações permanecem com o operador.

## Pipeline analítico

```mermaid
flowchart LR
    A[Coleta] --> N[Normalização]
    N --> V[Validação]
    V --> G[Agregação]
    G --> H[Heurísticas/modelos]
    H --> O[Saída e evidências]
```

## Mapa entre metodologia e código

| Tema | Entrada principal | Implementação | Saída |
|---|---|---|---|
| Custos | Cost Explorer `get_cost_and_usage` | `CostQueryBuilder`, `CostService` | `CostSummary`, `CostBreakdown`, `CostTrend` |
| Anomalias | Cost Explorer `get_anomalies` | `AnomalyService` | `AnomalyReport` |
| Forecast | Cost Explorer `get_cost_forecast` e histórico de custos | `ForecastService`, estratégias de forecast | `ForecastResult`, `ForecastComparison` |
| Recomendações | Inventário, CloudWatch, Pricing e tags | `RecommendationService` | `RecommendationSummary` |
| Eficiência | Inventário, preço e métricas | `UnitEconomicsService` | listas de indicadores normalizados |
| Governança | Resource Groups Tagging API | `GovernanceService` | score e detalhes de conformidade |
| Estado FinOps | Arquivos JSON locais | `FinOpsLocalStore` | budgets, alertas, histórico e decisões |

## Ordem recomendada de leitura

1. [Decisões de implementação](decisoes.md), para entender cache, precisão, retries e erros;
2. [Custos e alocação](custos.md), base dos demais cálculos financeiros;
3. [Anomalias](anomalias.md) e [forecast](forecast.md), que preservam resultados nativos da AWS e adicionam enriquecimentos locais;
4. [Recomendações e eficiência](recomendacoes.md), que combina várias fontes e aplica heurísticas;
5. [Governança e FinOps local](governanca.md), para estado persistente e regras organizacionais.

!!! warning "Metodologia não é garantia financeira"
    Forecast, economia potencial, classificação de anomalias e sinais de subutilização são instrumentos de triagem. O código não executa rightsizing e não substitui validação de arquitetura, compromissos de preço, sazonalidade ou requisitos de disponibilidade.


