import click

import l1
from printer import Printer


@click.group()
def cli():
    """TaskHub (click)"""


@cli.command("print")
@click.option("--output", "-o", help="назва PDF-файлу")
def print_command(output):
    """Створити PDF зі списком завдань."""
    try:
        path = Printer().save(l1.load_tasks(), output)
    except (ValueError, OSError) as error:
        raise click.ClickException(str(error))
    click.echo(f"PDF збережено: {path}")


if __name__ == "__main__":
    cli()
