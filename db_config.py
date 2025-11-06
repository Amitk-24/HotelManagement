# db_config.py
import psycopg2
from psycopg2 import pool

# 🔐 Fill from Supabase → Project Settings → Database → Connection Info
DB_CONFIG = {
    "host": "localhost",
    "database": "FinalProject",
    "user": "postgres",
    "password": "Admin123",
    "port": 5432,
}

connection_pool = None

def init_pool(minconn: int = 1, maxconn: int = 10):
    global connection_pool
    if connection_pool is None:
        connection_pool = psycopg2.pool.SimpleConnectionPool(
            minconn,
            maxconn,
            host=DB_CONFIG["host"],
            database=DB_CONFIG["database"],
            user=DB_CONFIG["user"],
            password=DB_CONFIG["password"],
            port=DB_CONFIG["port"],
            connect_timeout=10,
        )
    return connection_pool

def get_conn():
    if connection_pool is None:
        init_pool()
    return connection_pool.getconn()

def put_conn(conn):
    if connection_pool is not None and conn is not None:
        connection_pool.putconn(conn)