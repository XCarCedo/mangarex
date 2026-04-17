import typer
from sqlmodel import select, Session

from db import engine
from db import User
from core import create_hash

app = typer.Typer()


@app.command()
def createsuperuser(username: str, email: str, password: str):
    with Session(engine) as session:
        user = session.exec(select(User).filter(User.username == username)).first()

        if user:
            typer.echo("This username is already occupied.")
            return

        new_superuser = User(
            username=username,
            password=create_hash(password),
            email=email,
            superuser=True,
        )
        session.add(new_superuser)
        session.commit()

        typer.echo("Successfully added superuser.")


@app.command()
def setsuperuser(username: str):
    with Session(engine) as session:
        user = session.exec(select(User).filter(User.username == username)).first()

        if not user:
            typer.echo(f"Couldn't find a user with username of {username!r}")
            return

        user.superuser = True
        session.add(user)
        session.commit()

        typer.echo(f"Successfully made {username!r} a superuser")


if __name__ == "__main__":
    app()
