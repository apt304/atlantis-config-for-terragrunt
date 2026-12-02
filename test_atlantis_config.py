#!/usr/bin/env -S uv run --script
#
# /// script
# requires-python = ">=3.14"
# dependencies = []
# ///

"""Self-check for template hash matching in get_when_modified. Run: ./test_atlantis_config.py"""

import importlib.util
import os
import pathlib
import tempfile

spec = importlib.util.spec_from_file_location(
    "act", "atlantis-config-for-terragrunt.py"
)
act = importlib.util.module_from_spec(spec)
spec.loader.exec_module(act)


def test_template_hash_matching() -> None:
    with tempfile.TemporaryDirectory() as td:
        os.chdir(td)

        foo = pathlib.Path(td, "terragrunt-units/foo")
        foo.mkdir(parents=True)

        bar = pathlib.Path(td, "terragrunt-units/bar")
        bar.mkdir(parents=True)

        unit_dir = pathlib.Path(td, ".terragrunt-stack/s/units/foo")
        unit_dir.mkdir(parents=True)

        (foo / "main.tf").write_text("module foo\n")
        (unit_dir / "main.tf").write_text("module foo\n")

        (bar / "main.tf").write_text("module bar\n")

        unit = act.Unit.from_dict(
            {
                "type": "unit",
                "path": str(unit_dir.relative_to(td)),
                "include": {},
                "dependencies": [],
                "reading": [],
            }
        )
        wm = unit.get_when_modified()

        assert any(
            p.endswith("terragrunt-units/foo/main.tf") for p in wm
        ), f"matching template missing from {wm}"
        assert not any(
            "terragrunt-units/bar" in p for p in wm
        ), f"non-matching template leaked into {wm}"
    print("PASS template hash matching")


if __name__ == "__main__":
    test_template_hash_matching()
