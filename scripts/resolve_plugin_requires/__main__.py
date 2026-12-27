# ruff: noqa: T201
import argparse
import json

from . import resolve_plugin_requires
from .models import SRC


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--check", action="store_true", help="Fail if the dependency map is stale."
    )
    args = parser.parse_args()

    plugin_requires = resolve_plugin_requires()
    deps_json = json.dumps(plugin_requires, ensure_ascii=False, separators=(",", ":"))
    deps_json_file = SRC / "bootstrap" / "patches" / "plugin_requires.json"

    if (
        not deps_json_file.exists()
        or deps_json_file.read_text(encoding="utf-8") != deps_json
    ):
        if args.check:
            raise SystemExit(
                "Stale plugin dependency map. "
                "Run uv run python -m scripts.resolve_plugin_requires"
            )
        deps_json_file.write_text(deps_json, encoding="utf-8")
        print("Plugin dependencies updated.")
    else:
        print("Plugin dependencies are up to date.")


if __name__ == "__main__":
    main()
