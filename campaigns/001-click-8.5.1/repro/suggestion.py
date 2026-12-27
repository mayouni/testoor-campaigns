"""click 8.5.1: a mistyped command gets a suggestion on a Group, and none on a CommandCollection
or on a Group that gives its commands by list_commands() and get_command().

    python suggestion.py
"""
import click
from click.testing import CliRunner


@click.group()
def tools():
    pass


@tools.command()
def deploy():
    click.echo("deployed")


class Lazy(click.Group):
    """The pattern of click's own documentation for commands loaded when they are needed."""

    def list_commands(self, ctx):
        return ["deploy"]

    def get_command(self, ctx, name):
        return deploy if name == "deploy" else None


runner = CliRunner()
cases = [
    ("Group", tools),
    ("CommandCollection", click.CommandCollection(sources=[tools])),
    ("Group with list_commands", Lazy()),
]
for name, cli in cases:
    message = runner.invoke(cli, ["deplyo"]).output.strip().splitlines()[-1]
    print(f"{name:26} {message}")
