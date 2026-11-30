# Governança e FinOps local

## Conformidade de tags

A governança compara as tags presentes no inventário com uma lista explícita de tags obrigatórias. O resultado deve informar recursos avaliados, conformes, não conformes e quais chaves faltam. Uma chave presente com valor vazio pode exigir política organizacional adicional.

### Como a varredura funciona

`GovernanceService` usa o paginator de `resourcegroupstaggingapi.get_resources`. Para cada `ResourceTagMappingList`:

```python
tags = {item["Key"]: item["Value"] for item in mapping.get("Tags", [])}
missing = [required for required in required_tags if required not in tags]
```

O score é:

```text
recursos conformes / recursos encontrados × 100
```

Quando nenhum recurso é retornado, o código define score 100 em vez de dividir por zero.

**Por que:** matematicamente não existem violações no conjunto vazio. **Trade-off:** resultado vazio também pode significar permissão insuficiente, região incorreta ou serviço não coberto. Um score 100 com `total_resources=0` deve ser tratado como “sem população avaliada”, não evidência de conformidade plena.

### O que significa “conforme”

- a comparação de chaves é exata e sensível a maiúsculas/minúsculas;
- valor vazio conta como tag presente;
- não há regex, lista de valores permitidos ou herança organizacional;
- apenas recursos retornados pela Resource Groups Tagging API entram no denominador.

**Por que verificar somente presença:** é uma regra objetiva que não impõe taxonomia específica. Validação semântica varia por organização e deve ser adicionada como política explícita.

O resultado fica em cache por até duas horas. Tags alteradas recentemente podem não aparecer até expirar o cache ou `use_cache=False` ser usado.

## Budgets

Budgets locais comparam custo acumulado com limite mensal. O consumo percentual é:

<math xmlns="http://www.w3.org/1998/Math/MathML" display="block" aria-label="Consumo é igual ao custo acumulado dividido pelo limite mensal, multiplicado por 100">
  <mrow>
    <mtext>consumo</mtext>
    <mo>=</mo>
    <mfrac>
      <mtext>custo acumulado</mtext>
      <mtext>limite mensal</mtext>
    </mfrac>
    <mo>×</mo>
    <mn>100</mn>
  </mrow>
</math>

O estado é saudável, alerta ou excedido conforme o percentual configurado. Esses budgets não criam nem modificam AWS Budgets.

`FinOpsLocalStore.check_budgets()` procura o realizado pela chave `(scope, target)`. Ausência da chave significa custo zero. Para cada budget:

```text
se realizado >= limite: exceeded
senão, se realizado >= limite × warning_percent / 100: warning
senão: healthy
```

O teste usa `>=`; atingir exatamente o limite já é `exceeded`, e atingir exatamente o threshold já é `warning`.

**Por que budgets locais:** permitem planejamento e teste sem criar recursos AWS Budgets nem exigir permissões de escrita. **Trade-off:** não recebem avaliação gerenciada ou notificações nativas da AWS; a CLI precisa executar `budget check`/`alerts check` periodicamente.

Escopos são enums (`total`, `service`, `account`, `region`, `tag`), mas o cálculo depende de `actual_by_scope` já ter sido montado pelo chamador. O store não consulta Cost Explorer por conta própria.

## Histórico e alertas

Snapshots preservam contexto de conta, perfil, região e período para comparação posterior. Alertas são deduplicados por fingerprint e podem ser reconhecidos localmente. Reconhecimento significa ciência do operador, não resolução automática.

### Persistência atômica

Toda escrita cria primeiro `arquivo.json.tmp` e usa `Path.replace()` para promover o conteúdo:

```mermaid
sequenceDiagram
    participant S as FinOpsLocalStore
    participant T as arquivo.tmp
    participant F as arquivo.json
    S->>T: grava JSON completo
    S->>F: replace atômico
```

**Por que:** escrever diretamente sobre o arquivo final poderia deixá-lo truncado após queda ou interrupção. A substituição reduz essa janela.

**Trade-off:** não existe lock entre processos. Duas instâncias escrevendo simultaneamente podem ler o mesmo estado e a última substituição vencer.

### Leitura tolerante

Arquivo ausente, erro de I/O ou JSON inválido devolve o valor padrão, normalmente lista vazia. Isso mantém a aplicação utilizável, mas não distingue corrupção de ausência na API pública.

Para dados de decisão, recomenda-se backup de `~/.remora/data` e monitoramento de logs; esses arquivos não são cache descartável.

### Retenção efetiva

| Arquivo | Regra no código |
|---|---|
| `history.json` | mantém os 365 últimos elementos da lista |
| `alerts.json` | mantém os 1.000 últimos elementos |
| `budgets.json` | sem limite automático |
| `recommendations.json` | sem limite automático, uma entrada por ID |

“365” é quantidade de snapshots, não necessariamente dias. Várias capturas no mesmo dia consomem várias posições, exceto quando `captured_at` é exatamente igual.

### Deduplicação de alertas

`alert_id()` calcula os primeiros 16 caracteres de SHA-256 sobre `kind:title`. `create_alert()` retorna o alerta ativo existente com o mesmo fingerprint.

**Por que:** reavaliar o mesmo budget não deve criar um novo alerta a cada execução. **Trade-off:** mudanças apenas em `detail` ou `severity` não produzem novo ID enquanto kind e título forem iguais.

`acknowledge_alert()` cria uma cópia com status `acknowledged`; não apaga o histórico e não verifica se a condição financeira deixou de existir.

## Cache versus registro de decisão

| Característica | Cache técnico | Dados FinOps locais |
|---|---|---|
| Finalidade | Evitar chamadas repetidas | Preservar histórico e decisões |
| Expiração | TTL | Regra própria de retenção |
| Pode ser limpo sem perda de decisão | Sim | Não |
| Exemplos | Respostas Cost Explorer | budgets, alertas, recomendações |

## Estados de recomendação

```mermaid
stateDiagram-v2
    [*] --> new
    new --> reviewing
    reviewing --> accepted
    reviewing --> rejected
    accepted --> implemented
    new --> ignored
    reviewing --> ignored
```

O diagrama representa um fluxo operacional sugerido. O código não impõe transições: qualquer `RecommendationState` válido pode substituir o anterior. Essa flexibilidade permite adaptar o processo, mas a governança de transições pertence à organização.

## Diretório e precedência

`FinOpsLocalStore` escolhe o diretório nesta ordem:

1. argumento `directory` do construtor;
2. variável `REMORA_DATA_DIR`;
3. `~/.remora/data`.

Essa precedência facilita testes isolados e execução em ambientes containerizados sem alterar o diretório pessoal.

## Executando pela linha de comando

```powershell
# Criar e verificar budget total
uv run remora-fin budget set --scope total --monthly 5000
uv run remora-fin budget check

# Criar alertas a partir de budgets e listar ativos
uv run remora-fin alerts check
uv run remora-fin alerts list --active

# Capturar e exportar histórico
uv run remora-fin history capture --days 30
uv run remora-fin history export `
  --format json `
  --output reports/historico.json

# Showback por serviço
uv run remora-fin allocation --days 30
```

Esses comandos misturam consultas AWS com persistência local. `budget set`, `alerts acknowledge` e atualização de recomendações não alteram recursos AWS. Veja todos os exemplos no [guia de linha de comando](../guia/linha-de-comando.md).

Veja [`GovernanceService`](../referencia/remora_fin/services/governance_service/GovernanceService.md) e [`FinOpsLocalStore`](../referencia/remora_fin/services/finops_service/FinOpsLocalStore.md).

