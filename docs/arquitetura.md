# Arquitetura

O Remora-Fin separa entrada, regras de negócio, integração e modelos de dados. Essa divisão permite usar os mesmos serviços pela CLI e pelo dashboard.

```mermaid
flowchart TD
    E[cli.py] --> CMD[commands]
    CMD --> SV[services]
    UI[ui / Textual] --> FAC[UIFacade]
    FAC --> SV
    SV --> SC[schemas Pydantic]
    SV --> SES[AWSSession]
    SES --> API[AWS APIs]
    SV --> CACHE[(~/.remora/cache)]
    SV --> STORE[(~/.remora/data)]
```

## Camadas

| Camada | Responsabilidade | Exemplos |
|---|---|---|
| Entrada | Parser, validação inicial e apresentação | `cli.py`, `commands`, `ui` |
| Aplicação | Orquestra casos de uso e compõe dados | `DashboardService`, `UIFacade`, `ReportService` |
| Domínio | Custos, anomalias, forecast, inventário e governança | `services` |
| Contratos | Dados tipados, validação e serialização | `schemas` |
| Infraestrutura | Sessões AWS, cache, configuração e armazenamento local | `AWSSession`, `CacheService`, `ConfigService`, `FinOpsLocalStore` |

## Fluxo de uma consulta

```mermaid
sequenceDiagram
    actor U as Usuário
    participant C as Comando/UI
    participant S as Serviço
    participant K as Cache
    participant A as AWS
    U->>C: solicita análise
    C->>S: parâmetros validados
    S->>K: consulta chave por conta/perfil/região
    alt dado válido no cache
        K-->>S: resposta serializada
    else ausente ou expirado
        S->>A: chamada paginada
        A-->>S: resposta AWS
        S->>K: persiste resposta
    end
    S-->>C: schema tipado
    C-->>U: tabela, painel ou arquivo
```

## Persistência

O cache técnico é descartável e possui TTL. Dados FinOps locais representam decisões ou séries históricas e têm outro ciclo de vida.

| Local | Conteúdo |
|---|---|
| `~/.remora/config.json` | Perfil, região, role, cache e UI |
| `~/.remora/cache/` | Respostas AWS em JSON ou Parquet |
| `~/.remora/data/budgets.json` | Metas de orçamento |
| `~/.remora/data/history.json` | Snapshots de custos |
| `~/.remora/data/alerts.json` | Alertas e reconhecimentos |
| `~/.remora/data/recommendations.json` | Estado das recomendações |
| `./reports/` | Relatórios exportados pela CLI quando `--output` é omitido |

## Padrões de extensão

Um novo caso de uso normalmente inclui: um schema imutável, um serviço derivado de `BaseService`, uma função de comando e testes. Consultas AWS devem usar paginação, escopo de cache e variantes assíncronas quando houver I/O concorrente.

