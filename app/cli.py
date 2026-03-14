from __future__ import annotations

import json

import click

from .services.data_lake import export_to_lake


def register_cli(app):
    @app.cli.command("export-lake")
    @click.option("--quiet", is_flag=True, help="Suprime saída detalhada.")
    def export_lake_command(quiet: bool):
        """Exporta produtos + histórico para o data lake (Parquet)."""
        with app.app_context():
            result = export_to_lake()
        if quiet:
            click.echo("Exportação concluída.")
        else:
            click.echo(json.dumps(result, indent=2, ensure_ascii=False))

