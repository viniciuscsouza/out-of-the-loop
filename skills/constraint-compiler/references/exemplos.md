# Exemplos de check duro

Três exemplos para copiar. Todos seguem a mesma regra: falham sozinhos, com valor de saída diferente de zero.

## 1. Banir `useEffect` num projeto React (ESLint)

`eslint.config.js`:

```js
export default [
  {
    rules: {
      "no-restricted-syntax": [
        "error",
        {
          selector: "CallExpression[callee.name='useEffect']",
          message: "useEffect e banido neste projeto. Use derive ou efeito no lugar certo.",
        },
      ],
    },
  },
];
```

Caso negativo (deve falhar): um arquivo com `useEffect(() => {}, []);`.

## 2. Barrar import entre camadas (teste de arquitetura em Python)

`tests/test_layers.py`:

```python
from pathlib import Path

MAIN_DIR = Path("src/electron-main")
RENDERER_DIR = Path("src/electron-renderer")


def imported_modules(path: Path) -> set[str]:
    text = path.read_text(encoding="utf-8")
    return {line.split(" from ")[-1].strip(" '\";") for line in text.splitlines() if " from " in line}


def test_renderer_never_imports_main():
    for file in RENDERER_DIR.rglob("*.ts"):
        mods = imported_modules(file)
        bad = [m for m in mods if "electron-main" in m]
        assert not bad, f"{file} importa {bad}"
```

Caso negativo: um arquivo em `electron-renderer` com `import x from "../electron-main/x";`.

## 3. Roda no CI (GitHub Actions)

```yaml
name: gates
on: [pull_request]
jobs:
  gates:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: npm ci
      - run: npx eslint .
      - run: pytest -q tests/test_layers.py
```

E no repositório: branch protegida com `gates` como required check.

## 4. Comentário em código novo (hook de diff)

Sem regra de ESLint pronta, um grep no diff resolve:

```bash
git diff --cached -U0 -- '*.ts' '*.tsx' '*.js' \
  | grep -E '^\+.*(^|[^:])//' \
  && { echo "comentario narrativo em codigo novo"; exit 1; } || true
```

Evite falso positivo em URL (`https://`): a regex acima já exige que o `//` não venha depois de `:`.

## 5. Antes de virar regra

O check precisa de um caso que falha. Sem caso negativo, você não sabe se ele funciona; só sabe se ele passa.
