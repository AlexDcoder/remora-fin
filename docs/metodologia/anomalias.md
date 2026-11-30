# Anomalias

## Fonte

As anomalias vêm do AWS Cost Anomaly Detection por meio do Cost Explorer. O Remora-Fin normaliza identificador, intervalo, score, impacto financeiro, causas-raiz, feedback e recorrência.

O comentário de módulo declara a API `get_anomalies()` como fonte **primária**. A classificação local não substitui o detector estatístico da AWS; ela apenas converte o evento para schemas consistentes e acrescenta rótulos operacionais.

## Fluxo implementado

```mermaid
flowchart LR
    API[get_anomalies] --> P[Paginação]
    P --> RAW[Anomalias AWS]
    RAW --> PARSE[_parse_anomaly]
    PARSE --> SEV[Severidade local]
    PARSE --> TYPE[Tipo local]
    SEV --> REPORT[AnomalyReport]
    TYPE --> REPORT
```

`_fetch_all_pages()` e `_fetch_all_pages_async()` montam `DateInterval` e acrescentam somente filtros fornecidos:

- `MonitorArn`, para restringir o detector;
- `Feedback`, com o valor esperado pela AWS;
- `TotalImpact >= min_impact`, quando definido.

As chamadas possuem três retries para throttling. Cada página é processada isoladamente; uma anomalia com campo obrigatório ausente ou valor inválido é registrada em log e ignorada, sem descartar as demais.

**Por que processar item a item:** APIs paginadas podem conter um registro inesperado entre dezenas de registros válidos. Isolar o parsing aumenta disponibilidade do relatório. **Trade-off:** o total final pode ser menor que o total bruto da AWS; o log é necessário para auditoria.

## Mapeamento da AWS para os schemas

| AWS | Schema | Tratamento |
|---|---|---|
| `AnomalyId` | `Anomaly.id` | obrigatório e validado como não vazio |
| `MonitorArn` | `monitor_arn` | obrigatório |
| `AnomalyStartDate` | `start_date` | convertido com `date.fromisoformat` |
| `AnomalyEndDate` | `end_date` | `None` quando o evento ainda não encerrou |
| `RootCauses` | `AnomalyRootCause[]` | campos ausentes recebem `None` ou zero |
| `AnomalyScore` | `AnomalyScore` | preserva score máximo e atual |
| `Impact` | `AnomalyImpact` | valores monetários convertidos para `Decimal` |
| `Feedback` | `AnomalyFeedback` | enum somente quando presente |

`contribution`, impactos e gastos são construídos diretamente das strings decimais da AWS. Isso evita perda de precisão financeira.

## Classificação

A severidade é uma classificação operacional derivada do percentual de variação e das regras do schema. Ela facilita priorização, mas não substitui a avaliação do impacto absoluto.

Uma análise deve considerar em conjunto:

- impacto total e impacto máximo diário;
- percentual observado versus esperado;
- serviço, conta, região e usage type indicados na causa-raiz;
- duração e recorrência;
- feedback já registrado no provedor.

### Severidade efetiva

`AnomalySeverity.from_percentage()` usa `Impact.TotalImpactPercentage`:

| Percentual | Severidade |
|---:|---|
| menor que 10% | `low` |
| de 10% até menos de 25% | `medium` |
| de 25% até menos de 50% | `high` |
| 50% ou mais | `critical` |

**Por que percentual:** facilita comparar desvios entre contas de escalas diferentes. **Trade-off:** uma variação de 60% sobre USD 1 pode ser `critical`, enquanto 9% sobre USD 100 mil é `low`. A decisão deve combinar severidade com `total_impact`.

### Tipo efetivo

`_classify_type()` implementa hoje apenas duas saídas:

- sem causas-raiz: `unknown`;
- causas-raiz de um único serviço distinto: `spike`;
- mais de um serviço: `unknown`.

Embora o enum contenha `new_service` e `seasonal`, o código atual não os atribui. `dimension_value` é recebido pelo método, mas não participa da regra. Da mesma forma, `is_recurring` permanece no padrão `False` durante o parsing.

Essa distinção é deliberadamente documentada para não apresentar capacidades ainda não implementadas. Detectar serviço novo ou sazonalidade exigiria histórico adicional, comparação por calendário e critérios explícitos.

## Agregação do relatório

`_build_report()` percorre os eventos uma vez e acumula:

- contagem por severidade;
- contagem por tipo;
- soma de `total_actual_spend`;
- soma de `total_expected_spend`.

`net_financial_impact` é uma propriedade calculada do schema:

```text
impacto líquido = gasto real agregado − gasto esperado agregado
```

Ela não soma `TotalImpact` diretamente. O cálculo parte das duas bases agregadas para manter a relação real-versus-esperado verificável.

## Cache e APIs administrativas

O resumo usa uma chave composta por serviço, início, fim e monitor ARN. O schema é serializado como JSON e revalidado por `AnomalyReport.model_validate()` na leitura.

`create_monitor()`, `list_monitors()` e `delete_monitor()` também existem no serviço. Criação e exclusão **modificam configuração AWS** e não fazem parte do fluxo analítico somente leitura descrito para os comandos comuns. Devem ser usados com autorização explícita e permissões específicas.

## Interpretação

Anomalia significa desvio estatístico, não necessariamente desperdício. Lançamentos, sazonalidade, migrações e correções de faturamento podem produzir desvios legítimos. A causa-raiz retornada pela AWS é evidência para investigação, não uma conclusão causal garantida.

!!! note
    O relatório preserva impactos positivos e negativos. O impacto financeiro líquido não deve ocultar eventos individuais relevantes que se compensem.

!!! warning "Score não é probabilidade"
    `max_score` e `current_score` são valores fornecidos pelo detector da AWS. O Remora-Fin os preserva, mas não os converte em probabilidade nem os usa para definir severidade; a severidade local usa somente o percentual de impacto.

## Executando pela linha de comando

```powershell
# Visão geral dos últimos 30 dias
uv run remora-fin anomalies --days 30

# Investigar somente eventos críticos
uv run remora-fin anomalies --days 90 --severity critical --detail

# Restringir a um monitor AWS
uv run remora-fin anomalies `
  --days 30 `
  --monitor-arn "arn:aws:ce::123456789012:anomalymonitor/EXEMPLO"
```

O comando consulta eventos; ele não cria nem exclui monitores. Consulte as demais opções no [guia da CLI](../guia/linha-de-comando.md#anomalias).

Veja [`AnomalyService`](../referencia/remora_fin/services/anomaly_service/AnomalyService.md) e o schema [`Anomaly`](../referencia/remora_fin/schemas/anomaly/Anomaly.md).

