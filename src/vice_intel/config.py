from pathlib import Path

import yaml


def load_source_registry(file_path: str | Path) -> dict:
    """Load the YAML data source registry."""

    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError(f"Data source registry not found: {path}")

    with path.open("r", encoding="utf-8") as file:
        registry = yaml.safe_load(file)

    if not isinstance(registry, dict):
        raise TypeError("Data source registry must be a YAML mapping.")

    if "sources" not in registry:
        raise ValueError("Data source registry is missing 'sources'.")

    if not isinstance(registry["sources"], dict):
        raise TypeError("'sources' must be a YAML mapping.")

    return registry
