# Decisões de implementação

Esta página explica escolhas transversais presentes nos serviços. Elas afetam todas as metodologias e ajudam a entender por que dois resultados obtidos em momentos diferentes podem variar.

## Serviços assíncronos como caminho principal

Operações que consultam AWS oferecem métodos assíncronos para evitar bloquear a CLI e permitir composição concorrente. Alguns serviços mantêm wrappers síncronos com `asyncio.run()` para compatibilidade com chamadas legadas.

```mermaid
flowchart LR
    CLI[Comando assíncrono] --> ASYNC[Método async]
    ASYNC --> AWS[Cliente aioboto3]
    LEGACY[Consumidor síncrono] --> WRAP[asyncio.run]
    WRAP --> ASYNC
```

**Por que:** chamadas AWS são limitadas por latência de rede. O caminho assíncrono permite que dashboard e recomendações consultem fontes independentes sem serializar todo o tempo de espera.

**Trade-off:** wrappers com `asyncio.run()` não devem ser chamados dentro de um event loop já ativo. Código assíncrono deve preferir diretamente os métodos terminados em `_async`.

## Paginação explícita

`AWSSession.fetch_token_paginated()` e sua variante assíncrona repetem a chamada enquanto houver `NextPageToken`.

```python
while True:
    response = method(**current_kwargs)
    pages.append(response)
    token = response.get("NextPageToken")
    if not token:
        break
    current_kwargs["NextPageToken"] = token
```

**Por que:** Cost Explorer pode dividir períodos, grupos e anomalias em várias respostas. Tratar apenas a primeira página produziria totais silenciosamente incompletos.

**Limite:** o helper assume o nome `NextPageToken`. APIs com outro contrato precisam informar `token_field` ou usar o paginator nativo do SDK.

## Retry restrito a throttling

Os decorators `retry_with_backoff` e `async_retry_with_backoff` repetem somente três códigos AWS:

- `ThrottlingException`;
- `LimitExceededException`;
- `RequestLimitExceeded`.

O atraso começa em 1 segundo, dobra a cada tentativa e é limitado a 30 segundos. O número de retries varia por operação: custos usam até cinco; anomalias, forecast, métricas e governança normalmente usam três.

```mermaid
flowchart TD
    C[Chamada AWS] --> OK{Sucesso?}
    OK -->|sim| R[Retorna]
    OK -->|não| T{Código é throttling?}
    T -->|não| E[Propaga imediatamente]
    T -->|sim| N{Ainda há tentativa?}
    N -->|sim| W[Espera 1, 2, 4... segundos]
    W --> C
    N -->|não| E
```

**Por que:** repetir erros de autenticação, parâmetros ou permissões não os corrige e apenas aumenta a latência. O retry fica restrito a falhas reconhecidamente transitórias.

**Trade-off:** não há jitter aleatório; vários processos iniciados juntos podem repetir no mesmo instante. Também não são repetidos timeouts genéricos que não chegam como `ClientError` com um dos códigos listados.

## Cache contextual

`BaseService.cache_query()` envolve a consulta original com conta, perfil e região:

```python
{
    "cache_scope": {
        "account_id": identity["account"],
        "profile": session.profile,
        "region": session.region,
    },
    "query": query,
}
```

Depois, `CacheService` serializa a estrutura ordenada, calcula SHA-256 e usa o hash como nome do arquivo. DataFrames são armazenados em Parquet; schemas e dicionários, em JSON.

**Por que:** a mesma consulta textual em duas contas não pode compartilhar resultado. O escopo evita vazamento lógico entre ambientes e o hash produz nomes estáveis sem incluir ARNs ou filtros no nome do arquivo.

**Escrita segura:** o conteúdo é gravado primeiro em arquivo temporário no mesmo diretório e promovido com `os.replace()`. Isso reduz o risco de deixar um arquivo final parcialmente escrito se o processo for interrompido.

**Expiração:** o TTL padrão é 3.600 segundos. Cada leitura pode substituir esse limite por `max_age_hours`; governança usa duas horas e métricas uma hora. A limpeza automática remove JSON e Parquet com mais de sete dias, independentemente do TTL de consulta.

!!! note "Cache vazio"
    Em custos, um DataFrame vazio não é reaproveitado nem salvo. Isso evita transformar uma falha temporária em ausência persistente, mas faz consultas legitimamente vazias voltarem à AWS.

## Precisão monetária

Valores financeiros são convertidos para `Decimal` assim que saem da resposta AWS. Conversões de `float` passam por `str` antes de `Decimal`.

**Por que:** ponto flutuante binário pode introduzir diferenças em somas e percentuais monetários. `Decimal` preserva a representação decimal fornecida pelas APIs de billing.

**Exceção prática:** estatísticas como média, p95, MAPE e desvio-padrão usam `float`, pois representam telemetria e cálculos estatísticos. Ao voltar para valores monetários, o código converte com `Decimal(str(valor))`.

## Schemas congelados

Os modelos Pydantic usam predominantemente `ConfigDict(frozen=True)`. Alterações produzem novas instâncias com `model_copy(update=...)`.

**Por que:** o mesmo resultado pode ser consumido por cache, UI e relatório. Imutabilidade impede que um consumidor altere silenciosamente o valor observado pelos outros.

## Falha segura versus falha explícita

O projeto usa dois comportamentos:

| Contexto | Comportamento atual | Motivo operacional |
|---|---|---|
| Parâmetro inválido no builder | `ValueError` | Erro do chamador deve ser corrigido |
| Throttling AWS | retry e posterior exceção | Falha transitória pode desaparecer |
| Coleta de custos | log e DataFrame vazio | CLI continua e retorna contrato vazio |
| Fonte individual de recomendação | registra `partial_failures` | Um serviço não elimina achados dos demais |
| Leitura de estado local corrompido | usa valor padrão | Mantém a CLI utilizável |
| Escrita de cache | loga e continua | Cache é otimização, não fonte de verdade |

**Trade-off:** contratos vazios e valores padrão aumentam disponibilidade, mas podem esconder a diferença entre “não há dados” e “a coleta falhou” se o chamador ignorar logs ou `partial_failures`. Por isso, relatórios críticos devem registrar contexto e validar contagens antes de tomar decisões.

## Fonte de verdade e enriquecimento

```mermaid
flowchart LR
    AWS[AWS: custo, anomalia, forecast, métrica] --> N[Normalização tipada]
    N --> L[Enriquecimento local]
    L --> OUT[Relatório / recomendação]
    LOCAL[Estado FinOps local] --> OUT
```

- custo observado, score de anomalia e forecast nativo vêm da AWS;
- severidade, classificação, cenários, eficiência e recomendações são enriquecimentos locais;
- budget, reconhecimento de alerta e estado de recomendação são exclusivamente locais.

Essa separação existe no código por meio de schemas distintos e deve permanecer visível na apresentação: um valor nativo não deve ser rotulado como estimativa local, e uma heurística não deve parecer uma ação executada pela AWS.

