from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from types import ModuleType

import pytest

MIGRATION_PATH = (
    Path(__file__).resolve().parents[1]
    / "app"
    / "alembic"
    / "versions"
    / "002a45a2ab69_project_memory_tables.py"
)


def load_migration() -> ModuleType:
    spec = spec_from_file_location("reconstructed_project_memory_migration", MIGRATION_PATH)
    assert spec is not None
    assert spec.loader is not None
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class RecordingOp:
    def __init__(self) -> None:
        self.tables: list[str] = []
        self.indexes: list[tuple[str, str, tuple[str, ...], bool]] = []

    def create_table(self, name: str, *_args: object, **_kwargs: object) -> None:
        self.tables.append(name)

    def create_index(
        self,
        name: str,
        table_name: str,
        columns: list[str],
        *,
        unique: bool,
    ) -> None:
        self.indexes.append((name, table_name, tuple(columns), unique))


def test_reconstructed_revision_metadata_is_stable() -> None:
    migration = load_migration()

    assert migration.revision == "002a45a2ab69"
    assert migration.down_revision == "fe56fa70289e"
    assert "RECONSTRUCTED FROM SANITIZED LIVE PRODUCTION DDL" in migration.__doc__
    assert "THE ORIGINAL MIGRATION FILE WAS NOT RECOVERED" in migration.__doc__


def test_upgrade_declares_all_project_memory_tables(monkeypatch: pytest.MonkeyPatch) -> None:
    migration = load_migration()
    recorder = RecordingOp()
    monkeypatch.setattr(migration, "op", recorder)

    migration.upgrade()

    assert recorder.tables == [
        "project",
        "service",
        "decision",
        "issueorlimit",
        "handoff",
        "referencelink",
        "workcontext",
    ]
    assert recorder.indexes == [
        ("ix_project_code", "project", ("code",), False),
    ]


def test_reconstructed_revision_refuses_destructive_downgrade() -> None:
    migration = load_migration()

    with pytest.raises(NotImplementedError, match="intentionally unsupported"):
        migration.downgrade()
