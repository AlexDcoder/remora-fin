# Como ler a API

Este guia segue a organização consagrada pela documentação do scikit-learn: **guia conceitual**, **referência da API** extraída do código e **exemplos completos**. A referência responde “qual é a assinatura?”; este guia responde “quando usar?”, “o que cada parâmetro muda?” e “como interpretar o resultado?”.

## Contrato de uma classe

Cada classe pública é documentada segundo cinco blocos:

1. **Finalidade:** responsabilidade e posição na arquitetura;
2. **Parâmetros:** tipo, valor padrão, significado e efeito de `None`;
3. **Atributos:** estado disponível após a construção ou processamento;
4. **Retorno:** schema produzido e possíveis valores ausentes;
5. **Exemplo:** menor trecho reproduzível que demonstra o comportamento.

```mermaid
flowchart LR
    P[Parâmetros de entrada] --> V[Validação]
    V --> C[Classe de serviço]
    C --> AWS[AWS ou armazenamento local]
    AWS --> S[Schema Pydantic]
    S --> O[CLI, UI ou relatório]
```

## Convenções de parâmetros

| Convenção | Significado |
|---|---|
| `session=None` | Usa `AWSSession.get_instance()` com a configuração padrão |
| `cache=None` | Cria `CacheService` a partir de `ConfigService` |
| `use_cache=True` | Tenta reutilizar uma resposta ainda válida antes de consultar a AWS |
| `start`, `end` | Intervalo de datas; nas APIs de custo, início inclusivo e fim exclusivo |
| `days` | Janela retrospectiva em dias, normalmente contando a partir da data atual |
| `metric` | Métrica do Cost Explorer, como `UnblendedCost` ou `AmortizedCost` |
| `region=None` | Não adiciona filtro regional; não significa necessariamente “região da sessão” |
| `services=None` | Avalia todos os serviços suportados pela operação |

!!! warning "`None` não tem um único significado"
    Em parâmetros de dependência, `None` geralmente solicita a implementação padrão. Em filtros, normalmente significa “não filtrar”. Em campos de resultado, significa que a fonte não informou o valor ou que o cálculo não se aplica. Consulte sempre a classe específica.

## Famílias de objetos

```mermaid
classDiagram
    class AWSSession {
      +region: str
      +profile: str
      +async_client(service)
    }
    class BaseService {
      +session: AWSSession
      +cache: CacheService
      +get_cached_or_fetch_async()
    }
    class CostService
    class ForecastService
    class RecommendationService
    class BaseModel {
      +model_validate()
      +model_dump()
    }
    class CostBreakdown
    class ForecastResult
    class RecommendationSummary

    BaseService <|-- CostService
    BaseService <|-- ForecastService
    AWSSession <-- BaseService
    BaseModel <|-- CostBreakdown
    BaseModel <|-- ForecastResult
    BaseModel <|-- RecommendationSummary
    CostService --> CostBreakdown
    ForecastService --> ForecastResult
    RecommendationService --> RecommendationSummary
```

## Próximas leituras

- [Serviços e parâmetros](servicos.md): construtores, dependências e métodos principais;
- [Schemas e validação](schemas.md): campos, imutabilidade e propriedades calculadas;
- [Exemplos completos](exemplos.md): coleta, análise e exportação;
- [Referência da API](../referencia/index.md): todos os módulos, classes e funções diretamente do código.

## Referência de estilo

A separação entre guia, documentação de API e exemplos, assim como a ênfase em parâmetros, atributos, retornos, notas e exemplos, foi inspirada nas [diretrizes oficiais de documentação do scikit-learn](https://scikit-learn.org/stable/developers/contributing.html#documentation).

