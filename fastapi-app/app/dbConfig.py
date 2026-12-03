import os

DB_POSTGIS_CONFIG = {
    'host': os.getenv('POSTGRES_HOST', 'timescale'),
    'dbname': os.getenv('POSTGRES_DB', 'pamplona'),
    'user': os.getenv('POSTGRES_USER', 'fiware'),
    'password': os.getenv('POSTGRES_PASSWORD', 'changeme'),
    'port': int(os.getenv('POSTGRES_PORT', '5432')),
}

DB_MONGO_CONFIG = os.getenv('MONGO_URI', 'mongodb://mongo:27017/')
