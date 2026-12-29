from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).parents[1]


def _pre_commit_config(path: Path) -> dict[str, Any]:
    loaded = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(loaded, dict)
    return loaded


def test_pre_commit_configs_use_locked_tools_and_pinned_formatters() -> None:
    for relative in (".pre-commit-config.yaml", "template/.pre-commit-config.yaml"):
        config = _pre_commit_config(ROOT / relative)
        biome, tombi, *local = config["repos"]
        assert (biome["repo"], biome["rev"]) == (
            "https://github.com/biomejs/pre-commit",
            "v2.6.12",
        )
        assert [hook["id"] for hook in biome["hooks"]] == ["biome-format"]
        assert (tombi["repo"], tombi["rev"]) == (
            "https://github.com/tombi-toml/tombi-pre-commit",
            "v1.12.10",
        )
        assert tombi["hooks"] == [{"id": "tombi-format", "exclude": r"^uv\.lock$"}]
        assert local == [
            {
                "repo": "local",
                "hooks": [
                    {
                        "id": "ruff-check",
                        "name": "ruff check",
                        "entry": "ruff check --fix",
                        "language": "system",
                        "types": ["python"],
                    },
                    {
                        "id": "ruff-format",
                        "name": "ruff format",
                        "entry": "ruff format",
                        "language": "system",
                        "types": ["python"],
                    },
                    {
                        "id": "ty",
                        "name": "ty",
                        "entry": "ty check",
                        "language": "system",
                        "pass_filenames": False,
                        "types": ["python"],
                    },
                ],
            }
        ]


def test_smoke_provisions_locked_dependencies_before_offline_validation() -> None:
    smoke = (ROOT / "scripts/smoke-test.sh").read_text(encoding="utf-8")
    smoke_test = (ROOT / "tests/test_copier_smoke.py").read_text(encoding="utf-8")
    update = (ROOT / "template/.github/scripts/template-update.sh").read_text(
        encoding="utf-8"
    )

    assert "uv sync --locked" in smoke
    assert "UV_OFFLINE=1 uv sync" not in smoke
    assert '["uv", "sync", "--locked", "--extra", "dev"]' in smoke_test
    assert '["uv", "run", "pre-commit", "install-hooks"]' in smoke_test
    assert 'offline_environment["UV_OFFLINE"] = "1"' in smoke_test
    assert update.index("uv sync --locked --extra dev") < update.index(
        "export UV_OFFLINE=1"
    )
