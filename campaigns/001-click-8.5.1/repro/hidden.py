"""click 8.5.1: a hidden command and a hidden option are both named by "Did you mean".

    python hidden.py
"""
import click
from click.testing import CliRunner


@click.group()
def cli():
    pass


@cli.command(hidden=True)
def secret():
    pass


@cli.command()
@click.option("--internal", hidden=True)
def run(internal):
    pass


runner = CliRunner()
print(runner.invoke(cli, ["secrte"]).output.strip().splitlines()[-1])
print(runner.invoke(cli, ["run", "--internl", "x"]).output.strip().splitlines()[-1])
