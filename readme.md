> pip install "fastapi[standard]"

> fastapi dev
OR
> fastapi dev app/main.py


> pip install "fastapi[standard]" "sqlalchemy[asyncio]" alembic python-decouple aiomysql


alembic init -t async alembic

# run below two commands when changes in models need change in database
alembic revision --autogenerate -m "create table"
alembic upgrade head