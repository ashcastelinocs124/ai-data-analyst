import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import pytest
import pandas as pd
from sessions.manager import SessionManager


@pytest.fixture
def manager(tmp_path):
    return SessionManager(base_dir=str(tmp_path))


def test_create_session(manager):
    session_id = manager.create_session()
    assert session_id is not None
    state = manager.get_session(session_id)
    assert state.session_id == session_id


def test_get_nonexistent_session(manager):
    assert manager.get_session("nonexistent") is None


def test_store_dataframe(manager):
    session_id = manager.create_session()
    df = pd.DataFrame({"x": [1, 2, 3]})
    path = manager.store_dataframe(session_id, "test_df", df)
    assert os.path.exists(path)
    loaded = pd.read_pickle(path)
    assert len(loaded) == 3


def test_add_message(manager):
    session_id = manager.create_session()
    manager.add_message(session_id, "user", "Hello")
    state = manager.get_session(session_id)
    assert len(state.messages) == 1
    assert state.messages[0].content == "Hello"


def test_session_data_files(manager):
    session_id = manager.create_session()
    df = pd.DataFrame({"x": [1]})
    manager.store_dataframe(session_id, "my_data", df)
    files = manager.get_data_files(session_id)
    assert "my_data" in files
