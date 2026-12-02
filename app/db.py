"""Database helpers that every page imports."""
import os

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import URL, create_engine, text
from sqlalchemy.exc import OperationalError

load_dotenv()  # reads .env into os.environ

SETTINGS = ["PGHOST", "PGPORT", "PGDATABASE", "PGUSER", "PGPASSWORD"]


@st.cache_resource  # one engine, shared by every rerun and every user
def get_engine():
    """A SQLAlchemy engine for the database named in .env."""
    missing = [name for name in SETTINGS if not os.environ.get(name)]
    if missing:
        st.error(f"Missing from .env: {', '.join(missing)}. Is .env in the same folder as app.py?")
        st.stop()
    return create_engine(URL.create(
        "postgresql+psycopg",
        username=os.environ["PGUSER"],
        password=os.environ["PGPASSWORD"],
        host=os.environ["PGHOST"],
        port=int(os.environ["PGPORT"]),
        database=os.environ["PGDATABASE"],
    ))


@st.cache_data(ttl=600)  # keep each result for 10 minutes
def run_query(sql, params=None):
    """Run one SELECT. Values travel in params, never inside the SQL string."""
    try:
        return pd.read_sql(text(sql), get_engine(), params=params)
    except OperationalError:
        st.error("Can't reach the database. Check the values in .env and your network connection.")
        st.stop()
