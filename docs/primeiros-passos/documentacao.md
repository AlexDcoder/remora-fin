# Uso da documentação

## Servidor local

As dependências estão isoladas no grupo `docs`. Para instalar e servir com recarga automática:

```bash
uv sync --group docs
uv run invoke docs
```

Após o build, o navegador abre automaticamente em `http://127.0.0.1:8000/`. O servidor permanece ativo; pressione `Ctrl+C` no terminal para encerrá-lo. Para iniciar sem abrir uma nova aba, use `uv run invoke docs --no-open-browser`. Ao editar a documentação, encerre e execute a tarefa novamente para reconstruir o site.

## Ler o HTML sem servidor ou porta local

O build usa links diretos para arquivos `.html`, compatíveis com o protocolo `file://`. Para gerar o site e abrir a página inicial no navegador padrão:

```bash
uv run invoke docs --no-serve
```

Esse comando não inicia servidor nem ocupa porta: ele gera o site e abre `site/index.html`. Para apenas gerar os arquivos, use `uv run invoke docs --no-serve --no-open-browser`.

!!! note "Recursos do navegador"
    Navegação, estilos, diagramas e blocos de código funcionam localmente. Alguns navegadores podem limitar a busca dinâmica em páginas `file://`; isso não afeta a leitura das páginas e dos links.

## Validar o build

```bash
uv run invoke docs --no-serve --no-open-browser
```

O modo estrito transforma links inválidos, páginas ausentes e outros avisos em falhas, evitando publicar uma navegação quebrada.

A tarefa `docs` usa o grupo `docs` internamente. Para permitir avisos durante uma verificação exploratória, acrescente `--no-strict` ao comando de build.

## Organização

```text
docs/
├── index.md                 # apresentação e rotas de leitura
├── arquitetura.md           # componentes e dependências
├── primeiros-passos/        # instalação e manutenção do site
├── metodologia/             # regras, premissas e limites analíticos
└── referencia/              # API extraída do código Python
```

Para adicionar uma página, crie o Markdown em `docs/` e registre-o em `nav` no arquivo `mkdocs.yml`.

## Documentar código Python

A referência usa `mkdocstrings`. Escreva docstrings no estilo Google e mantenha tipos nas assinaturas:

```python
def calcular_taxa(total: Decimal, unidades: int) -> Decimal:
    """Calcula o custo por unidade.

    Args:
        total: Custo total no período.
        unidades: Quantidade de unidades de negócio.

    Returns:
        Custo médio por unidade.

    Raises:
        ValueError: Se unidades não for positivo.
    """
```

Parâmetros, tipos, valores padrão, retornos e exceções passam a aparecer na referência sem cópia manual.

