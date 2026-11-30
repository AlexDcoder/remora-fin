# Instalação

O projeto usa [uv](https://docs.astral.sh/uv/) para resolver dependências, criar o ambiente virtual e executar ferramentas.

## Requisitos

- Python 3.12 ou 3.13;
- `uv` instalado;
- credenciais AWS disponíveis por perfil, variáveis de ambiente ou role.

## Ambiente de desenvolvimento

Na raiz do repositório:

```bash
uv sync --all-groups
```

Esse comando instala a aplicação e os grupos `dev` e `docs` descritos em `pyproject.toml`, respeitando as versões registradas em `uv.lock`.

Configure e valide o acesso:

```bash
uv run remora-fin login
uv run remora-fin profile
```

Para abrir o dashboard:

```bash
uv run remora-fin dashboard
```

Relatórios sem `--output` explícito são criados em `reports/`, separadamente dos arquivos-fonte do site em `docs/`.

## Variáveis de ambiente

| Variável | Finalidade | Padrão |
|---|---|---|
| `AWS_PROFILE` | Perfil AWS | `default` |
| `AWS_DEFAULT_REGION` | Região padrão | `us-east-1` |
| `AWS_ROLE_ARN` | Role opcional | vazio |
| `REMORA_CACHE_ENABLED` | Habilita o cache | `true` |
| `REMORA_CACHE_TTL` | TTL do cache em segundos | `3600` |
| `REMORA_UI_THEME` | Tema da interface | `dark` |
| `REMORA_DEFAULT_DAYS` | Janela padrão da UI | `30` |
| `REMORA_DATA_DIR` | Diretório de dados FinOps | `~/.remora/data` |

!!! tip
    Use `uv run remora-fin --help` e `uv run remora-fin <comando> --help` como referência operacional dos argumentos da versão instalada.

