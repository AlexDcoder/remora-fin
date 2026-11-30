# Linha de comando

Este guia apresenta exemplos executáveis da CLI. Dentro do repositório, use `uv run` para garantir o interpretador e as dependências definidos em `uv.lock`.

```powershell
uv run remora-fin --help
uv run remora-fin --version
```

Em uma instalação global feita com `uv tool install remora-fin`, o prefixo `uv run` pode ser omitido.

## Preparação e credenciais

### Instalar o ambiente

```powershell
uv sync --all-groups
```

### Configuração interativa

```powershell
uv run remora-fin login
```

### Configuração não interativa

```powershell
uv run remora-fin login `
  --profile finops-readonly `
  --region sa-east-1
```

No PowerShell, o acento grave no fim da linha continua o comando. Em Bash, use `\`.

### Validar identidade

```powershell
uv run remora-fin profile
uv run remora-fin profile --profile finops-readonly --region sa-east-1
```

`profile` consulta STS e mostra conta, ARN, região, perfil e configuração local. Execute-o antes de relatórios financeiros para confirmar que a conta ativa é a esperada.

## Convenções comuns

| Opção | Significado |
|---|---|
| `--profile`, `-p` | substitui o perfil salvo para aquela execução |
| `--region`, `-r` | substitui a região salva para aquela execução |
| `--days`, `-d` | janela retrospectiva ou horizonte, conforme o comando |
| `--output`, `-o` | caminho explícito de saída |
| `--help` | assinatura e valores aceitos pelo comando instalado |

!!! warning "Precedência de datas em relatórios e anomalias"
    O helper `parse_dates()` avalia `--end`, depois usa `--days` antes de `--start`. Como esses parsers definem `--days=30` por padrão, informar somente `--start` não substitui a janela. Para resultados previsíveis, prefira `--days N` com `--end AAAA-MM-DD`. O comando `forecast` possui parsing próprio e aceita `--start` normalmente.

## Relatórios de custo

### PDF completo dos últimos 30 dias

```powershell
uv run remora-fin report --type full --days 30 --format pdf
```

Sem `--output`, o arquivo recebe nome com tipo, conta e região em `reports/`.

### Breakdown por serviço em Markdown

```powershell
uv run remora-fin report `
  --type breakdown `
  --days 30 `
  --metric AmortizedCost `
  --service ec2 s3 `
  --format markdown `
  --output reports/custos-ec2-s3.md
```

### Tendência diária em CSV

```powershell
uv run remora-fin report `
  --type trend `
  --days 90 `
  --metric UnblendedCost `
  --format csv `
  --output reports/tendencia-90-dias.csv
```

### Custos por conta vinculada

```powershell
uv run remora-fin report `
  --type account `
  --days 30 `
  --format excel `
  --output reports/custos-por-conta.xlsx
```

Formatos disponíveis: `pdf`, `excel`, `csv`, `markdown` e `json`. Tipos disponíveis: `breakdown`, `trend`, `account` e `full`.

## Anomalias

```powershell
# Últimos 30 dias
uv run remora-fin anomalies --days 30

# Somente severidade alta
uv run remora-fin anomalies --days 90 --severity high --detail

# Monitor específico
uv run remora-fin anomalies `
  --days 30 `
  --monitor-arn "arn:aws:ce::123456789012:anomalymonitor/EXEMPLO"
```

O filtro `--severity` é aplicado depois da normalização local. Os valores são `low`, `medium`, `high` e `critical`.

## Forecast

```powershell
# Próximos 30 dias
uv run remora-fin forecast --days 30

# Forecast mensal amortizado
uv run remora-fin forecast `
  --start 2026-12-01 `
  --end 2027-03-01 `
  --metric AmortizedCost `
  --granularity MONTHLY

# Cenários what-if
uv run remora-fin forecast --days 60 --scenarios

# Agrupamento por serviço
uv run remora-fin forecast `
  --days 30 `
  --group-by-type DIMENSION `
  --group-by-key SERVICE
```

Por padrão, o início é amanhã, a métrica é `UnblendedCost` e a granularidade é `DAILY`. Os cenários usam `optimistic=-10%`, `baseline=0%` e `pessimistic=+15%`.

!!! note "Agrupamento no caminho atual"
    O agrupamento é aplicado pelo caminho síncrono da estratégia nativa. O caminho assíncrono tentado primeiro pela CLI não recebe esses parâmetros atualmente.

## Recomendações

```powershell
# Todos os coletores
uv run remora-fin recommendations --days 14

# EC2 e RDS com severidade alta
uv run remora-fin recommendations `
  --days 30 `
  --service ec2 rds `
  --severity high

# Exportar backlog
uv run remora-fin recommendations `
  --format markdown `
  --output reports/recomendacoes.md

uv run remora-fin recommendations `
  --format json `
  --output reports/recomendacoes.json
```

### Registrar decisão local

```powershell
uv run remora-fin recommendations `
  --update-id 0123456789abcdef `
  --state reviewing `
  --owner plataforma `
  --note "Validar sazonalidade antes do rightsizing"
```

Essa operação altera somente `recommendations.json`; não modifica o recurso AWS.

## Utilização e dashboard

```powershell
uv run remora-fin utilization --days 14
uv run remora-fin dashboard --days 30 --theme dark
```

`utilization` correlaciona inventário, CloudWatch e Pricing. O dashboard abre a interface Textual; `q` ou `Ctrl+C` encerra e `r` atualiza.

## Budgets locais

```powershell
# Total mensal
uv run remora-fin budget set --scope total --monthly 5000

# Budget de serviço
uv run remora-fin budget set `
  --scope service `
  --target EC2 `
  --monthly 1500 `
  --id ec2-producao

# Listar e verificar
uv run remora-fin budget list
uv run remora-fin budget check --profile finops-readonly --region sa-east-1
```

`budget check` consulta do primeiro dia do mês até hoje. No código atual, a verificação monta valores para escopos `total` e `service`; budgets de conta, região ou tag ficam com realizado zero até que o comando passe essas dimensões.

## Alertas locais

```powershell
uv run remora-fin alerts check
uv run remora-fin alerts list
uv run remora-fin alerts list --active
uv run remora-fin alerts acknowledge 0123456789abcdef
```

`alerts check` reavalia budgets e cria ou reutiliza alertas pelo fingerprint. `acknowledge` registra ciência local.

## Histórico

```powershell
uv run remora-fin history capture --days 30
uv run remora-fin history show --limit 12
uv run remora-fin history export `
  --format csv `
  --output reports/historico.csv
uv run remora-fin history export `
  --format json `
  --output reports/historico.json
```

Histórico é estado FinOps persistente, diferente do cache técnico.

## Alocação e showback

```powershell
uv run remora-fin allocation --days 30
```

O comando usa grupos por `SERVICE` e apresenta custo e participação. Ele não redistribui custos não alocados.

## Cache

```powershell
uv run remora-fin cache info
uv run remora-fin cache clear
```

`cache clear` remove JSON e Parquet do cache técnico. Não remove budgets, histórico, alertas, recomendações nem relatórios.

## Documentação

```powershell
# Build, servidor localhost e abertura do navegador
uv run invoke docs

# Somente build estrito
uv run invoke docs --no-serve --no-open-browser
```

## Diagnóstico rápido

```powershell
uv run remora-fin --version
uv run remora-fin profile
uv run remora-fin report --help
uv run remora-fin cache info
```

!!! tip
    Ao compartilhar comandos, substitua account IDs, ARNs, nomes de recursos e caminhos internos por exemplos anonimizados.

