> pip install "fastapi[standard]"


▶️ Run FastAPI Server
> fastapi dev
OR
> fastapi dev app/main.py


> pip install "fastapi[standard]" "sqlalchemy[asyncio]" alembic python-decouple aiomysql python-jose[cryptography] passlib[bcrypt] cryptography

⚙️ Alembic Setup (Async)

Initialize Alembic with async template:
> alembic init -t async alembic

MySQL (XAMPP) Setup
Start MySQL from XAMPP Control Panel
Default MySQL port in XAMPP: 3307
Create database:
CREATE DATABASE fastdb;


# Run below two commands when changes in models need change in database
🔄 Database Migrations
Whenever you change models, run:
> alembic revision --autogenerate -m "create table"

Apply migration
> alembic upgrade head


# Project Structure
FastAPI/
├── alembic/          # Database migrations
│   ├── versions/     # Migration history
│   └── env.py        # Migration configuration
├── app/              # Main application
│   ├── db/           # Database config
│   │   └── config.py
│   ├── product/      # Product module
│   │   └── models.py # Database models
│   └── main.py       # FastAPI application
├── .env              # Environment variables
├── alembic.ini       # Alembic configuration
├── requirements.txt  # Python dependencies
└── README.md         # This file