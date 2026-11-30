# Como contribuir

## Fluxo local

```bash
uv sync --all-groups
uv run ruff check .
uv run mypy
uv run pytest
uv run invoke docs --no-serve --no-open-browser
```

## Ao alterar uma API

- mantenha tipos completos na assinatura;
- atualize a docstring da classe, função ou método;
- documente parâmetros, retorno, exceções e unidade dos valores;
- atualize a página metodológica se a fórmula, fonte ou premissa mudar;
- adicione testes para o comportamento, não apenas para a implementação.

## Ao adicionar um módulo

Registre o módulo na página apropriada em `docs/referencia/` com uma diretiva `:::`. Se o módulo criar um novo conceito analítico, acrescente uma página em `docs/metodologia/` e inclua-a em `nav` no `mkdocs.yml`.

## Critérios para documentação metodológica

Uma análise está suficientemente documentada quando responde: de onde vêm os dados, qual período é usado, como o valor é calculado, qual unidade é exibida, quais hipóteses foram adotadas e em quais situações o resultado pode induzir a erro.

