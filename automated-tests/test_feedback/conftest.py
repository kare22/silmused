"""
Pytest configuration and fixtures for feedback tests.
"""
import os
from contextlib import closing
from unittest.mock import MagicMock, Mock

import psycopg2
import pytest

from silmused.Runner import Runner
from silmused.Translator import Translator


@pytest.fixture
def postgres_cursor():
    """Provide an isolated PostgreSQL session for one feedback test."""
    dsn = os.getenv("SILMUSED_TEST_POSTGRES_DSN")
    if dsn:
        connection = psycopg2.connect(dsn)
    else:
        try:
            connection = psycopg2.connect(
                host="localhost", port=5432, dbname="postgres",
                user="postgres", password="postgres", connect_timeout=3,
            )
        except psycopg2.OperationalError:
            pytest.skip("Local PostgreSQL unavailable with project defaults. Set SILMUSED_TEST_POSTGRES_DSN.")
    with closing(connection), connection.cursor() as cursor:
        yield cursor


@pytest.fixture
def ct_players(postgres_cursor):
    """Return the cursor with the temporary players table available."""
    postgres_cursor.execute("""
        CREATE TEMP TABLE ct_players (
            id integer PRIMARY KEY,
            rating integer CONSTRAINT ct_score_range CHECK (rating >= 0)
        )
    """)
    return postgres_cursor


@pytest.fixture
def ct_games(ct_players):
    """Return the cursor with the temporary games table and its referenced players."""
    ct_players.execute("""
        CREATE TEMP TABLE ct_games (
            id integer PRIMARY KEY,
            white_player integer REFERENCES ct_players,
            black_player integer REFERENCES ct_players,
            home_score integer,
            away_score integer,
            note text,
            minimum_score integer,
            CONSTRAINT ct_score_range CHECK (home_score >= minimum_score),
            CONSTRAINT ct_score_pair UNIQUE (home_score, away_score)
        )
    """)
    return ct_players


@pytest.fixture
def mock_cursor():
    """Fixture providing a mock database cursor."""
    cursor = MagicMock()
    return cursor


@pytest.fixture
def mock_connection(mock_cursor):
    """Fixture providing a mock database connection."""
    connection = MagicMock()
    connection.cursor.return_value = mock_cursor
    return connection


@pytest.fixture
def sample_table_result():
    """Sample result for information_schema.columns query (table structure)."""
    return [
        ('users', 'id', 'integer', None, None, None, None, 'integer', None),
        ('users', 'name', 'character varying', 255, None, None, None, 'varchar', 255),
    ]


@pytest.fixture
def sample_constraint_result():
    """Sample result for constraint queries."""
    return [
        ('users', 'id', 'pk_users', 'PRIMARY KEY'),
        ('users', 'email', 'uq_users_email', 'UNIQUE'),
    ]


@pytest.fixture
def sample_function_result():
    """Sample result for function queries."""
    return [
        ('calculate_total', 'FUNCTION', 2),
    ]


@pytest.fixture
def sample_view_result():
    """Sample result for view queries."""
    return [
        ('user_view', 'VIEW'),
    ]


@pytest.fixture
def sample_index_result():
    """Sample result for index queries."""
    return [
        ('idx_users_email',),
    ]


@pytest.fixture
def sample_trigger_result():
    """Sample result for trigger queries."""
    return [
        ('trg_users_updated', 'BEFORE UPDATE'),
    ]

def assert_feedback_translates_in_all_locales(result):
    translator = Translator()

    for locale in translator.data.keys():
        translator.set_locale(locale)

        feedback = translator.translate(
            result['message']['test_type'],
            result['message']['test_key'],
            **result['message']['params']
        )

        assert "not supported" not in feedback.lower()
        assert "$" not in feedback, (
            f"Unresolved parameter in locale '{locale}': {feedback}"
        )
@pytest.fixture
def assert_translates():
    return assert_feedback_translates_in_all_locales


@pytest.fixture
def assert_rendered_feedback_translates():
    """Render list parameters and custom feedback through the grader in each locale."""
    runner = Runner.__new__(Runner)
    runner.translator = Translator()

    def check(result):
        assert runner.translator.data
        for locale in runner.translator.data:
            runner.translator.set_locale(locale)
            feedback = runner._message_to_feedback(result["message"])
            assert feedback.strip(), locale
            assert "not supported" not in feedback.lower(), (locale, feedback)
            assert "$" not in feedback, (locale, feedback)

    return check
