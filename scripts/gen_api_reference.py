"""Generate one MkDocs API page per public Python class and function."""

from __future__ import annotations

import ast
import re
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE_ROOT = ROOT / "src"
PACKAGE_ROOT = SOURCE_ROOT / "remora_fin"
REFERENCE_ROOT = ROOT / "docs" / "referencia"
GENERATED_ROOT = REFERENCE_ROOT / "remora_fin"
GENERATED_FILES: set[Path] = set()

COMMON_DESCRIPTIONS = {
    "session": "Sessão AWS compartilhada. Quando `None`, usa a sessão configurada como padrão.",
    "cache": "Serviço de cache opcional. Quando `None`, usa a configuração padrão do projeto.",
    "start": "Data inicial inclusiva do período analisado.",
    "end": "Data final do período; nas APIs de custo, é exclusiva.",
    "days": "Quantidade de dias da janela retrospectiva.",
    "region": "Região AWS usada como filtro. `None` não adiciona filtro regional.",
    "profile": "Nome do perfil de credenciais AWS.",
    "metric": "Métrica usada na consulta ou no cálculo.",
    "granularity": "Granularidade temporal da série, normalmente `DAILY` ou `MONTHLY`.",
    "use_cache": "Quando verdadeiro, reutiliza uma resposta válida antes de consultar a origem.",
    "services": "Serviços AWS selecionados. `None` representa todos os serviços suportados.",
    "required_tags": "Chaves de tags obrigatórias. `None` desativa esse filtro específico.",
    "data": "Dados tipados que serão processados ou formatados.",
    "config": "Configuração opcional da operação. `None` aplica os valores padrão.",
    "metadata": "Metadados opcionais anexados ao resultado.",
    "enabled": "Habilita ou desabilita o comportamento configurado.",
    "ttl_seconds": "Tempo de vida do item de cache, em segundos.",
    "cache_dir": "Diretório do cache. `None` usa o caminho configurado.",
    "data_dir": "Diretório de persistência local. `None` usa o caminho configurado.",
}


@dataclass(frozen=True)
class Parameter:
    """One constructor, function, or model-field parameter."""

    name: str
    annotation: str
    default: str
    description: str


def _unparse(node: ast.AST | None, fallback: str = "Any") -> str:
    return ast.unparse(node) if node is not None else fallback


def _escape_table(value: str) -> str:
    return value.replace("|", "\\|").replace("\n", " ")


def _open_generated(path: Path):
    """Open a generated Markdown file and remember it for stale-file cleanup."""
    resolved = path.resolve()
    if not resolved.is_relative_to(REFERENCE_ROOT.resolve()):
        raise ValueError(f"Generated path escapes the reference directory: {resolved}")
    resolved.parent.mkdir(parents=True, exist_ok=True)
    GENERATED_FILES.add(resolved)
    return resolved.open("w", encoding="utf-8", newline="\n")


def _summary(docstring: str | None, fallback: str) -> str:
    if not docstring:
        return fallback
    paragraphs = re.split(r"\n\s*\n", docstring.strip(), maxsplit=1)
    return " ".join(line.strip() for line in paragraphs[0].splitlines())


def _section_descriptions(docstring: str | None, section_names: set[str]) -> dict[str, str]:
    """Extract short Google-style Args/Attributes descriptions."""
    if not docstring:
        return {}

    descriptions: dict[str, str] = {}
    active = False
    current: str | None = None
    for line in docstring.splitlines():
        stripped = line.strip()
        if stripped.rstrip(":") in section_names and stripped.endswith(":"):
            active = True
            current = None
            continue
        if active and stripped.endswith(":") and not line.startswith(" "):
            break
        if not active:
            continue
        match = re.match(r"^\s{4}([*\w][\w-]*)(?:\s*\([^)]*\))?:\s*(.*)$", line)
        if match:
            current = match.group(1).lstrip("*")
            descriptions[current] = match.group(2).strip()
        elif current and line.startswith("        ") and stripped:
            descriptions[current] = f"{descriptions[current]} {stripped}".strip()
    return descriptions


def _description(name: str, explicit: dict[str, str]) -> str:
    return explicit.get(name) or COMMON_DESCRIPTIONS.get(
        name, f"Valor usado por esta API no campo `{name}`. Consulte as notas e os métodos abaixo."
    )


def _function_parameters(node: ast.FunctionDef | ast.AsyncFunctionDef) -> list[Parameter]:
    explicit = _section_descriptions(ast.get_docstring(node), {"Args", "Arguments", "Parameters"})
    positional = [*node.args.posonlyargs, *node.args.args]
    default_offset = len(positional) - len(node.args.defaults)
    defaults: list[ast.expr | None] = [None] * default_offset + list(node.args.defaults)
    parameters: list[Parameter] = []

    for argument, default in zip(positional, defaults, strict=True):
        if argument.arg in {"self", "cls"}:
            continue
        parameters.append(
            Parameter(
                argument.arg,
                _unparse(argument.annotation),
                _unparse(default, "obrigatório"),
                _description(argument.arg, explicit),
            )
        )

    if node.args.vararg:
        argument = node.args.vararg
        parameters.append(
            Parameter(
                f"*{argument.arg}",
                _unparse(argument.annotation),
                "()",
                _description(argument.arg, explicit),
            )
        )

    for argument, default in zip(node.args.kwonlyargs, node.args.kw_defaults, strict=True):
        parameters.append(
            Parameter(
                argument.arg,
                _unparse(argument.annotation),
                _unparse(default, "obrigatório"),
                _description(argument.arg, explicit),
            )
        )

    if node.args.kwarg:
        argument = node.args.kwarg
        parameters.append(
            Parameter(
                f"**{argument.arg}",
                _unparse(argument.annotation),
                "{}",
                _description(argument.arg, explicit),
            )
        )
    return parameters


def _field_default(value: ast.expr | None) -> str:
    if value is None:
        return "obrigatório"
    if isinstance(value, ast.Call) and _unparse(value.func) == "Field":
        for keyword in value.keywords:
            if keyword.arg == "default":
                return _unparse(keyword.value)
            if keyword.arg == "default_factory":
                return f"factory: {_unparse(keyword.value)}"
        if value.args:
            return _unparse(value.args[0])
        return "obrigatório"
    return _unparse(value)


def _class_parameters(node: ast.ClassDef) -> list[Parameter]:
    init = next(
        (
            item
            for item in node.body
            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and item.name == "__init__"
        ),
        None,
    )
    if init is not None:
        return _function_parameters(init)

    explicit = _section_descriptions(ast.get_docstring(node), {"Attributes", "Parameters"})
    parameters: list[Parameter] = []
    for item in node.body:
        if not isinstance(item, ast.AnnAssign) or not isinstance(item.target, ast.Name):
            continue
        name = item.target.id
        annotation = _unparse(item.annotation)
        if name.startswith("_") or "ClassVar" in annotation:
            continue
        parameters.append(
            Parameter(
                name,
                annotation,
                _field_default(item.value),
                _description(name, explicit),
            )
        )
    return parameters


def _enum_values(node: ast.ClassDef) -> list[tuple[str, str]]:
    bases = {_unparse(base).split(".")[-1] for base in node.bases}
    if not bases.intersection({"Enum", "StrEnum", "IntEnum"}):
        return []
    values: list[tuple[str, str]] = []
    for item in node.body:
        if (
            isinstance(item, ast.Assign)
            and len(item.targets) == 1
            and isinstance(item.targets[0], ast.Name)
            and not item.targets[0].id.startswith("_")
        ):
            values.append((item.targets[0].id, _unparse(item.value)))
    return values


def _signature(identifier: str, parameters: list[Parameter], kind: str, is_async: bool = False) -> str:
    rendered = []
    for parameter in parameters:
        default = "" if parameter.default == "obrigatório" else f" = {parameter.default}"
        rendered.append(f"{parameter.name}: {parameter.annotation}{default}")
    prefix = "async def" if is_async else kind
    return f"{prefix} {identifier}({', '.join(rendered)})"


def _write_parameter_table(stream, parameters: list[Parameter]) -> None:
    if not parameters:
        return
    stream.write("\n## Parâmetros\n\n")
    stream.write("| Nome | Tipo | Padrão | Descrição |\n")
    stream.write("|---|---|---|---|\n")
    for parameter in parameters:
        stream.write(
            f"| `{_escape_table(parameter.name)}` | `{_escape_table(parameter.annotation)}` | "
            f"`{_escape_table(parameter.default)}` | {_escape_table(parameter.description)} |\n"
        )


def _write_object_page(
    full_path: Path,
    identifier: str,
    node: ast.ClassDef | ast.FunctionDef | ast.AsyncFunctionDef,
) -> None:
    parameters = _class_parameters(node) if isinstance(node, ast.ClassDef) else _function_parameters(node)
    kind = "class" if isinstance(node, ast.ClassDef) else "def"
    signature = _signature(identifier, parameters, kind, isinstance(node, ast.AsyncFunctionDef))
    fallback = "Classe pública do Remora-Fin." if isinstance(node, ast.ClassDef) else "Função pública do Remora-Fin."

    with _open_generated(full_path) as stream:
        stream.write(f"---\ntitle: {node.name}\n---\n\n# {node.name}\n\n")
        stream.write(f"`{identifier}`\n\n")
        stream.write(f"{_summary(ast.get_docstring(node), fallback)}\n\n")
        stream.write('<div class="api-signature">\n\n```python\n')
        stream.write(f"{signature}\n")
        stream.write("```\n\n</div>\n")
        _write_parameter_table(stream, parameters)

        if isinstance(node, ast.ClassDef):
            enum_values = _enum_values(node)
            if enum_values:
                stream.write("\n## Valores\n\n| Nome | Valor |\n|---|---|\n")
                for name, value in enum_values:
                    stream.write(f"| `{name}` | `{_escape_table(value)}` |\n")
            stream.write("\n## Métodos, atributos e detalhes\n\n")
        else:
            stream.write("\n## Retorno, exceções e detalhes\n\n")

        stream.write(f"::: {identifier}\n")
        stream.write("    options:\n")
        stream.write("      show_root_heading: false\n")
        stream.write("      show_root_toc_entry: false\n")
        stream.write("      show_signature: true\n")
        stream.write("      heading_level: 3\n")
        stream.write("      filters:\n")
        stream.write('        - "!^_"\n')


def _write_module_index(
    full_path: Path,
    identifier: str,
    tree: ast.Module,
    symbols: list[ast.ClassDef | ast.FunctionDef | ast.AsyncFunctionDef],
) -> None:
    with _open_generated(full_path) as stream:
        stream.write(f"---\ntitle: {identifier}\n---\n\n# `{identifier}`\n\n")
        stream.write(f"{_summary(ast.get_docstring(tree), 'Módulo Python do Remora-Fin.')}\n")
        classes = [item for item in symbols if isinstance(item, ast.ClassDef)]
        functions = [item for item in symbols if not isinstance(item, ast.ClassDef)]
        for title, items in (("Classes", classes), ("Funções", functions)):
            if not items:
                continue
            stream.write(f"\n## {title}\n\n")
            for item in items:
                summary = _summary(ast.get_docstring(item), "Sem descrição adicional.")
                stream.write(f"- [`{item.name}`]({item.name}.md) — {summary}\n")


def generate() -> None:
    """Generate module indexes, object pages, and literate navigation."""
    nav: dict[tuple[str, ...], str] = {}

    for source_path in sorted(PACKAGE_ROOT.rglob("*.py")):
        if source_path.name == "__main__.py":
            continue
        source_text = source_path.read_text(encoding="utf-8")
        tree = ast.parse(source_text, filename=str(source_path))
        relative_module = source_path.relative_to(SOURCE_ROOT).with_suffix("")
        module_parts = relative_module.parts
        if module_parts[-1] == "__init__":
            module_parts = module_parts[:-1]
        identifier = ".".join(module_parts)
        module_dir = Path(*module_parts)
        index_path = module_dir / "index.md"
        full_index_path = REFERENCE_ROOT / index_path

        symbols = sorted(
            (
                item
                for item in tree.body
                if isinstance(item, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))
                and not item.name.startswith("_")
            ),
            key=lambda item: item.name.lower(),
        )

        nav[module_parts] = index_path.as_posix()
        _write_module_index(full_index_path, identifier, tree, symbols)

        for node in symbols:
            object_path = module_dir / f"{node.name}.md"
            nav[(*module_parts, node.name)] = object_path.as_posix()
            _write_object_page(REFERENCE_ROOT / object_path, f"{identifier}.{node.name}", node)

    summary_path = REFERENCE_ROOT / "SUMMARY.md"
    with _open_generated(summary_path) as stream:
        stream.write("* [Visão geral](index.md)\n")
        for parts, path in nav.items():
            indent = "    " * (len(parts) - 1)
            stream.write(f"{indent}* [{parts[-1]}]({path})\n")

    if GENERATED_ROOT.exists():
        for stale_path in GENERATED_ROOT.rglob("*.md"):
            if stale_path.resolve() not in GENERATED_FILES:
                stale_path.unlink()


generate()
