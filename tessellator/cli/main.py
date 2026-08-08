"""`tessellator` — command line entry point.

Every string printed here is translatable. Identifiers, hashes, and paths are
interpolated, never concatenated into the msgid.
"""

from __future__ import annotations

from pathlib import Path

import typer

from tessellator import __version__
from tessellator.config import settings
from tessellator.i18n import _

app = typer.Typer(help=_("Enterprise Synthetic Environment Orchestrator."), no_args_is_help=True)

adapters_app = typer.Typer(help=_("Inspect and check generator adapters."), no_args_is_help=True)
app.add_typer(adapters_app, name="adapters")


@app.callback(invoke_without_command=True)
def main(
    ctx: typer.Context,
    version: bool = typer.Option(False, "--version", help=_("Show the version and exit.")),
) -> None:
    if version:
        typer.echo(_("tessellator version {version}").format(version=__version__))
        raise typer.Exit()
    if ctx.invoked_subcommand is None:
        typer.echo(ctx.get_help())
        raise typer.Exit()


@adapters_app.command("list")
def adapters_list() -> None:
    """List enabled adapters with version and coverage."""
    raise NotImplementedError


@adapters_app.command("check")
def adapters_check() -> None:
    """Verify generator dependencies before first run."""
    raise NotImplementedError


@adapters_app.command("determinism")
def adapters_determinism() -> None:
    """Per-adapter determinism report."""
    raise NotImplementedError


@app.command()
def build(
    seed: int = typer.Option(..., help=_("Seed for all deterministic stages.")),
    size: str = typer.Option("medium", help=_("Organization size.")),
    vertical: str = typer.Option("healthcare", help=_("Organization vertical.")),
    from_ir: Path | None = typer.Option(
        None, "--from-ir", help=_("Materialize a synthesized ESE-IR from Larawan (this is G3).")
    ),
    mode: str = typer.Option(
        settings.materialize_mode, help=_("Materialization mode: plan or deploy.")
    ),
) -> None:
    """Build an ESE through the nine stages."""
    raise NotImplementedError


@app.command()
def batch(
    count: int = typer.Option(..., help=_("Number of runs in the batch.")),
    seed_base: int = typer.Option(..., "--seed-base", help=_("First seed; incremented per run.")),
    config: Path = typer.Option(..., help=_("Study configuration file.")),
) -> None:
    """Build a study batch."""
    raise NotImplementedError


@app.command()
def verify(run_id: str = typer.Option(..., "--run-id")) -> None:
    """Regenerate a run and diff the resulting ESE-IR."""
    raise NotImplementedError


@app.command()
def validate(run_id: str = typer.Option(..., "--run-id")) -> None:
    """Schema-validate all artifacts of a run."""
    raise NotImplementedError


@app.command()
def diff(
    a: str = typer.Option(..., "--a", help=_("First run identifier.")),
    b: str = typer.Option(..., "--b", help=_("Second run identifier.")),
) -> None:
    """Structural diff between two runs."""
    raise NotImplementedError


@app.command()
def export(
    run_id: str = typer.Option(..., "--run-id"),
    format: str = typer.Option("ese-ir", help=_("Export format.")),
) -> None:
    """Export a run's ESE-IR bundle."""
    raise NotImplementedError


if __name__ == "__main__":
    app()
