import os

from streamlit.errors import StreamlitSecretNotFoundError
from supabase import SupabaseException, create_client

import streamlit as st


def _connect():
    # Keep the pair together so a partially configured deployment fails closed.
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")
    if url is None and key is None:
        url = st.secrets["SUPABASE_URL"]
        key = st.secrets["SUPABASE_KEY"]
    if not url or not key:
        raise ValueError("Incomplete database configuration")
    return create_client(url, key)


try:
    supabase = _connect()
except (KeyError, ValueError, SupabaseException, StreamlitSecretNotFoundError):
    st.error("The database connection is not configured. Check the server’s Supabase settings.")
    st.stop()
