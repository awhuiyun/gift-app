"""Settings, and loading `.env`.

Importing this module reads `.env` into `os.environ` (FastAPI does not do this
on its own). Modules that need an environment variable import this one first.
"""

from dotenv import load_dotenv

load_dotenv()

# The SQLite file, relative to the folder the server is started from.
DATABASE_URL = "sqlite:///gifts.db"
