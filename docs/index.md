# Remora-Fin

O **Remora-Fin** é uma CLI e uma interface terminal para análises FinOps na AWS. Ele consulta as APIs da AWS, normaliza os dados em modelos tipados e produz análises de custos, anomalias, previsão, utilização, governança, recomendações e relatórios.

Esta documentação tem duas camadas complementares:

- a seção **Metodologia** explica o objetivo, as premissas, as fórmulas e os limites de cada análise;
- a **Referência da API** é gerada do código e descreve módulos, classes, parâmetros, propriedades, funções e retornos.

## Comece por aqui

| Objetivo | Página |
|---|---|
| Instalar e executar o projeto | [Instalação](primeiros-passos/instalacao.md) |
| Entender componentes e fluxo de dados | [Arquitetura](arquitetura.md) |
| Entender como as análises são calculadas | [Metodologia](metodologia/index.md) |
| Integrar ou estender o código Python | [Referência da API](referencia/index.md) |
| Atualizar e publicar esta documentação | [Uso da documentação](primeiros-passos/documentacao.md) |

!!! note "Segurança operacional"
    O fluxo padrão é somente leitura na AWS. Os estados de budgets, alertas, histórico e recomendações são persistidos localmente; o Remora-Fin não redimensiona, exclui, etiqueta nem interrompe recursos.

## Visão do sistema

```mermaid
flowchart LR
    U[Usuário] --> CLI[CLI / Rich]
    U --> TUI[Dashboard / Textual]
    CLI --> S[Serviços de domínio]
    TUI --> F[UIFacade]
    F --> S
    S --> AWS[AWS APIs]
    S --> C[(Cache técnico)]
    S --> L[(Dados FinOps locais)]
    S --> R[PDF / Excel / CSV / Markdown / JSON]
```

