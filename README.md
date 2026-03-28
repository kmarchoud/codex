# AI Exploration

This repo is now structured as a lightweight sandbox for trying AI tools, SDKs, and open source packages without letting experiments bleed into each other.

## Current state

The existing `build_merlin_2pager.py` script is kept at the repo root as a standalone artifact generator. Its generated PDFs and PNGs are treated as outputs, not source.

## Suggested workflow

1. Add a new file under `experiments/` for each package, API, or idea you want to test.
2. Keep sample inputs in `data/input/`.
3. Write generated files to `data/generated/`.
4. Promote anything worth keeping into a better-named module later instead of building directly in the repo root.

## Layout

```text
.
├── build_merlin_2pager.py
├── data/
│   ├── generated/
│   └── input/
├── experiments/
│   ├── README.md
│   └── template_experiment.py
├── pyproject.toml
└── .gitignore
```

## Environment

This repo uses `pyproject.toml` so you can manage packages with modern Python tooling such as `uv` or `pip`.

Examples:

```bash
uv venv
source .venv/bin/activate
uv sync
python experiments/template_experiment.py
python build_merlin_2pager.py
```

If you want isolated dependency sets per experiment later, the clean next step is either:

- one subdirectory per experiment with its own `pyproject.toml`
- or a shared root environment plus optional dependency groups

## Next useful additions

- add `ruff` and `pytest`
- add a `notebooks/` folder if you plan to compare models interactively
- split provider-specific experiments into files like `experiments/openai_basics.py` or `experiments/llama_cpp_smoke_test.py`
