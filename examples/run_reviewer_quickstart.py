#!/usr/bin/env python3
"""Run the CIKM quickstart with its original output directory."""

if __package__:
    from .run_quickstart import ROOT, main as run_quickstart
else:
    from run_quickstart import ROOT, main as run_quickstart


def main() -> None:
    run_quickstart(ROOT / "examples" / "reviewer_quickstart_output")


if __name__ == "__main__":
    main()
