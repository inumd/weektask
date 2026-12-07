import typer

import l1
from printer import Printer

app = typer.Typer()


@app.callback()
def main():
    """TaskHub (typer)"""


@app.command("print")
def print_command(output: str = typer.Option(None, "--output", "-o", help="назва PDF-файлу")):
    """Створити PDF зі списком завдань."""
    try:
        path = Printer().save(l1.load_tasks(), output)
    except (ValueError, OSError) as error:
        typer.echo(f"Помилка: {error}")
        raise typer.Exit(1)
    typer.echo(f"PDF збережено: {path}")


if __name__ == "__main__":
    app()
