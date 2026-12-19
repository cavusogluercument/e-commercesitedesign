# Django backend foundation

Local development only. From repository root:

```sh
python -m venv .venv
# Activate the virtual environment for your OS
pip install -r backend/requirements.txt
python backend/manage.py makemigrations store
python backend/manage.py migrate
python backend/manage.py import_catalog
python backend/manage.py runserver
```

GET `/api/health/` and `/api/products/` (optional `?category=TECH`). The catalog is stored in SQLite and seeded from the existing JSON file. Django admin is available after `python backend/manage.py createsuperuser`. This is not yet connected to the static frontend. SQLite is used for local development; do not deploy with the development secret. Accounts and orders are not implemented yet.
