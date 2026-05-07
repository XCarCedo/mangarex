# Comic translation e-commerce webapi
Manga/comic/manhwa/manhua multi language translation and selling website

## Features
- Opaque token authentication
- Refresh tokens
- Multi langauge support
- Static files handling (chapter zip files/cover images)
- Allows chapter selling and avoids selling same file multiple times
- Admin interface for creating/updating/deleting comics/translations/chapters
- Database migration (disabled since project is using sqlite and it has its own limitaiton on type changing etc... which requires the whole database to be restarted or manually changed to meet the specifications)

# Setup
```bash
git clone https://github.com/XCarCedo/mangarex.git
cd mangarex

pip install uv
# Skip if uv is already installed

uv sync
uv run fastapi dev
```

# Docs
Auto generated docs are available at localhost:8000/docs for Swagger UI and localhost:8000/redoc for Redoc UI