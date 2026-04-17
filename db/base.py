from sqlmodel import create_engine

sqlite_uri = "sqlite:///./.sqlite3"

engine = create_engine(sqlite_uri, connect_args={"check_same_thread": False})
