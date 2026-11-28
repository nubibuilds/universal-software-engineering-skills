import os

DEBUG = os.environ.get("DEBUG", "true").lower() == "true"
SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-me")
DATABASE_URL = os.environ["DATABASE_URL"]
PAYMENT_API_URL = os.environ.get("PAYMENT_API_URL", "https://payments.example.invalid/v2")
PAYMENT_API_KEY = os.environ.get("PAYMENT_API_KEY", "")
