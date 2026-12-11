"""Feedback examples use a mock cursor. Matching examples use temporary PostgreSQL tables."""
import pytest

from silmused.tests.ConstraintTest import ConstraintTest

pytestmark = pytest.mark.ci


def mock_column_lookup(mock_cursor, constraint_rows):
    """The first lookup finds column id. The second returns the matching constraints."""
    id_column = (None, None, None, None, None, None, "id")
    mock_cursor.fetchall.side_effect = [[id_column], constraint_rows]


def test_required_table_constraint_found(mock_cursor):
    mock_cursor.fetchall.return_value = [("users", "pk_users", "PRIMARY KEY")]
    test = ConstraintTest(name="users")

    result = test.run(mock_cursor)

    assert result["is_success"] is True
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_constraint_should_exist_positive_feedback",
        "params": ["users"],
    }


def test_required_table_constraint_missing(mock_cursor):
    mock_cursor.fetchall.return_value = []
    test = ConstraintTest(name="users")

    result = test.run(mock_cursor)

    assert result["is_success"] is False
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_constraint_should_exist_negative_feedback",
        "params": ["users"],
    }


def test_forbidden_table_constraint_found(mock_cursor):
    mock_cursor.fetchall.return_value = [("users", "pk_users", "PRIMARY KEY")]
    test = ConstraintTest(name="users", should_exist=False)

    result = test.run(mock_cursor)

    assert result["is_success"] is False
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_constraint_should_not_exist_negative_feedback",
        "params": ["users"],
    }


def test_forbidden_table_constraint_missing(mock_cursor):
    mock_cursor.fetchall.return_value = []
    test = ConstraintTest(name="users", should_exist=False)

    result = test.run(mock_cursor)

    assert result["is_success"] is True
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_constraint_should_not_exist_positive_feedback",
        "params": ["users"],
    }


def test_required_table_constraint_name_found(mock_cursor):
    mock_cursor.fetchall.return_value = [("users", "pk_users", "PRIMARY KEY")]
    test = ConstraintTest(name="users", constraint_name="pk_users")

    result = test.run(mock_cursor)

    assert result["is_success"] is True
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_constraint_name_should_exist_positive_feedback",
        "params": ["pk_users", "users"],
    }


def test_required_table_constraint_name_missing(mock_cursor):
    mock_cursor.fetchall.return_value = []
    test = ConstraintTest(name="users", constraint_name="pk_users")

    result = test.run(mock_cursor)

    assert result["is_success"] is False
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_constraint_name_should_exist_negative_feedback",
        "params": ["pk_users", "users"],
    }


def test_forbidden_table_constraint_name_found(mock_cursor):
    mock_cursor.fetchall.return_value = [("users", "pk_users", "PRIMARY KEY")]
    test = ConstraintTest(name="users", constraint_name="pk_users", should_exist=False)

    result = test.run(mock_cursor)

    assert result["is_success"] is False
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_constraint_name_should_not_exist_negative_feedback",
        "params": ["pk_users", "users"],
    }


def test_forbidden_table_constraint_name_missing(mock_cursor):
    mock_cursor.fetchall.return_value = []
    test = ConstraintTest(name="users", constraint_name="pk_users", should_exist=False)

    result = test.run(mock_cursor)

    assert result["is_success"] is True
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_constraint_name_should_not_exist_positive_feedback",
        "params": ["pk_users", "users"],
    }


def test_required_table_constraint_type_found(mock_cursor):
    mock_cursor.fetchall.return_value = [("users", "pk_users", "PRIMARY KEY")]
    test = ConstraintTest(name="users", constraint_type="PRIMARY KEY")

    result = test.run(mock_cursor)

    assert result["is_success"] is True
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_constraint_type_should_exist_positive_feedback",
        "params": ["PRIMARY KEY", "users"],
    }


def test_required_table_constraint_type_missing(mock_cursor):
    mock_cursor.fetchall.return_value = []
    test = ConstraintTest(name="users", constraint_type="PRIMARY KEY")

    result = test.run(mock_cursor)

    assert result["is_success"] is False
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_constraint_type_should_exist_negative_feedback",
        "params": ["PRIMARY KEY", "users"],
    }


def test_forbidden_table_constraint_type_found(mock_cursor):
    mock_cursor.fetchall.return_value = [("users", "pk_users", "PRIMARY KEY")]
    test = ConstraintTest(name="users", constraint_type="PRIMARY KEY", should_exist=False)

    result = test.run(mock_cursor)

    assert result["is_success"] is False
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_constraint_type_should_not_exist_negative_feedback",
        "params": ["PRIMARY KEY", "users"],
    }


def test_forbidden_table_constraint_type_missing(mock_cursor):
    mock_cursor.fetchall.return_value = []
    test = ConstraintTest(name="users", constraint_type="PRIMARY KEY", should_exist=False)

    result = test.run(mock_cursor)

    assert result["is_success"] is True
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_constraint_type_should_not_exist_positive_feedback",
        "params": ["PRIMARY KEY", "users"],
    }


def test_required_table_constraint_name_and_type_found(mock_cursor):
    mock_cursor.fetchall.return_value = [("users", "pk_users", "PRIMARY KEY")]
    test = ConstraintTest(name="users", constraint_name="pk_users", constraint_type="PRIMARY KEY")

    result = test.run(mock_cursor)

    assert result["is_success"] is True
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_constraint_name_and_type_should_exist_positive_feedback",
        "params": ["pk_users", "PRIMARY KEY", "users"],
    }


def test_required_table_constraint_name_and_type_missing(mock_cursor):
    mock_cursor.fetchall.return_value = []
    test = ConstraintTest(name="users", constraint_name="pk_users", constraint_type="PRIMARY KEY")

    result = test.run(mock_cursor)

    assert result["is_success"] is False
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_constraint_name_and_type_should_exist_negative_feedback",
        "params": ["pk_users", "PRIMARY KEY", "users"],
    }


def test_forbidden_table_constraint_name_and_type_found(mock_cursor):
    mock_cursor.fetchall.return_value = [("users", "pk_users", "PRIMARY KEY")]
    test = ConstraintTest(
        name="users",
        constraint_name="pk_users",
        constraint_type="PRIMARY KEY",
        should_exist=False,
    )

    result = test.run(mock_cursor)

    assert result["is_success"] is False
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_constraint_name_and_type_should_not_exist_negative_feedback",
        "params": ["pk_users", "PRIMARY KEY", "users"],
    }


def test_forbidden_table_constraint_name_and_type_missing(mock_cursor):
    mock_cursor.fetchall.return_value = []
    test = ConstraintTest(
        name="users",
        constraint_name="pk_users",
        constraint_type="PRIMARY KEY",
        should_exist=False,
    )

    result = test.run(mock_cursor)

    assert result["is_success"] is True
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_constraint_name_and_type_should_not_exist_positive_feedback",
        "params": ["pk_users", "PRIMARY KEY", "users"],
    }


def test_required_table_column_constraint_found(mock_cursor):
    mock_column_lookup(mock_cursor, constraint_rows=[("users", "pk_users", "PRIMARY KEY")])
    test = ConstraintTest(name="users", column_name="id")

    result = test.run(mock_cursor)

    assert result["is_success"] is True
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_column_constraint_should_exist_positive_feedback",
        "params": ["users", "id"],
    }


def test_required_table_column_constraint_missing(mock_cursor):
    mock_column_lookup(mock_cursor, constraint_rows=[])
    test = ConstraintTest(name="users", column_name="id")

    result = test.run(mock_cursor)

    assert result["is_success"] is False
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_column_constraint_should_exist_negative_feedback",
        "params": ["users", "id"],
    }


def test_forbidden_table_column_constraint_found(mock_cursor):
    mock_column_lookup(mock_cursor, constraint_rows=[("users", "pk_users", "PRIMARY KEY")])
    test = ConstraintTest(name="users", column_name="id", should_exist=False)

    result = test.run(mock_cursor)

    assert result["is_success"] is False
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_column_constraint_should_not_exist_negative_feedback",
        "params": ["users", "id"],
    }


def test_forbidden_table_column_constraint_missing(mock_cursor):
    mock_column_lookup(mock_cursor, constraint_rows=[])
    test = ConstraintTest(name="users", column_name="id", should_exist=False)

    result = test.run(mock_cursor)

    assert result["is_success"] is True
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_column_constraint_should_not_exist_positive_feedback",
        "params": ["users", "id"],
    }


def test_required_table_column_constraint_name_found(mock_cursor):
    mock_column_lookup(mock_cursor, constraint_rows=[("users", "pk_users", "PRIMARY KEY")])
    test = ConstraintTest(name="users", column_name="id", constraint_name="pk_users")

    result = test.run(mock_cursor)

    assert result["is_success"] is True
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_column_constraint_name_should_exist_positive_feedback",
        "params": ["users", "id", "pk_users"],
    }


def test_required_table_column_constraint_name_missing(mock_cursor):
    mock_column_lookup(mock_cursor, constraint_rows=[])
    test = ConstraintTest(name="users", column_name="id", constraint_name="pk_users")

    result = test.run(mock_cursor)

    assert result["is_success"] is False
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_column_constraint_name_should_exist_negative_feedback",
        "params": ["users", "id", "pk_users"],
    }


def test_forbidden_table_column_constraint_name_found(mock_cursor):
    mock_column_lookup(mock_cursor, constraint_rows=[("users", "pk_users", "PRIMARY KEY")])
    test = ConstraintTest(name="users", column_name="id", constraint_name="pk_users", should_exist=False)

    result = test.run(mock_cursor)

    assert result["is_success"] is False
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_column_constraint_name_should_not_exist_negative_feedback",
        "params": ["users", "id", "pk_users"],
    }


def test_forbidden_table_column_constraint_name_missing(mock_cursor):
    mock_column_lookup(mock_cursor, constraint_rows=[])
    test = ConstraintTest(name="users", column_name="id", constraint_name="pk_users", should_exist=False)

    result = test.run(mock_cursor)

    assert result["is_success"] is True
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_column_constraint_name_should_not_exist_positive_feedback",
        "params": ["users", "id", "pk_users"],
    }


def test_required_table_column_constraint_type_found(mock_cursor):
    mock_column_lookup(mock_cursor, constraint_rows=[("users", "pk_users", "PRIMARY KEY")])
    test = ConstraintTest(name="users", column_name="id", constraint_type="PRIMARY KEY")

    result = test.run(mock_cursor)

    assert result["is_success"] is True
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_column_constraint_type_should_exist_positive_feedback",
        "params": ["users", "id", "PRIMARY KEY"],
    }


def test_required_table_column_constraint_type_missing(mock_cursor):
    mock_column_lookup(mock_cursor, constraint_rows=[])
    test = ConstraintTest(name="users", column_name="id", constraint_type="PRIMARY KEY")

    result = test.run(mock_cursor)

    assert result["is_success"] is False
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_column_constraint_type_should_exist_negative_feedback",
        "params": ["users", "id", "PRIMARY KEY"],
    }


def test_forbidden_table_column_constraint_type_found(mock_cursor):
    mock_column_lookup(mock_cursor, constraint_rows=[("users", "pk_users", "PRIMARY KEY")])
    test = ConstraintTest(
        name="users",
        column_name="id",
        constraint_type="PRIMARY KEY",
        should_exist=False,
    )

    result = test.run(mock_cursor)

    assert result["is_success"] is False
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_column_constraint_type_should_not_exist_negative_feedback",
        "params": ["users", "id", "PRIMARY KEY"],
    }


def test_forbidden_table_column_constraint_type_missing(mock_cursor):
    mock_column_lookup(mock_cursor, constraint_rows=[])
    test = ConstraintTest(
        name="users",
        column_name="id",
        constraint_type="PRIMARY KEY",
        should_exist=False,
    )

    result = test.run(mock_cursor)

    assert result["is_success"] is True
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_column_constraint_type_should_not_exist_positive_feedback",
        "params": ["users", "id", "PRIMARY KEY"],
    }


def test_required_table_column_constraint_name_and_type_found(mock_cursor):
    mock_column_lookup(mock_cursor, constraint_rows=[("users", "pk_users", "PRIMARY KEY")])
    test = ConstraintTest(
        name="users",
        column_name="id",
        constraint_name="pk_users",
        constraint_type="PRIMARY KEY",
    )

    result = test.run(mock_cursor)

    assert result["is_success"] is True
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_column_constraint_name_and_type_should_exist_positive_feedback",
        "params": ["users", "id", "pk_users", "PRIMARY KEY"],
    }


def test_required_table_column_constraint_name_and_type_missing(mock_cursor):
    mock_column_lookup(mock_cursor, constraint_rows=[])
    test = ConstraintTest(
        name="users",
        column_name="id",
        constraint_name="pk_users",
        constraint_type="PRIMARY KEY",
    )

    result = test.run(mock_cursor)

    assert result["is_success"] is False
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_column_constraint_name_and_type_should_exist_negative_feedback",
        "params": ["users", "id", "pk_users", "PRIMARY KEY"],
    }


def test_forbidden_table_column_constraint_name_and_type_found(mock_cursor):
    mock_column_lookup(mock_cursor, constraint_rows=[("users", "pk_users", "PRIMARY KEY")])
    test = ConstraintTest(
        name="users",
        column_name="id",
        constraint_name="pk_users",
        constraint_type="PRIMARY KEY",
        should_exist=False,
    )

    result = test.run(mock_cursor)

    assert result["is_success"] is False
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_column_constraint_name_and_type_should_not_exist_negative_feedback",
        "params": ["users", "id", "pk_users", "PRIMARY KEY"],
    }


def test_forbidden_table_column_constraint_name_and_type_missing(mock_cursor):
    mock_column_lookup(mock_cursor, constraint_rows=[])
    test = ConstraintTest(
        name="users",
        column_name="id",
        constraint_name="pk_users",
        constraint_type="PRIMARY KEY",
        should_exist=False,
    )

    result = test.run(mock_cursor)

    assert result["is_success"] is True
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_column_constraint_name_and_type_should_not_exist_positive_feedback",
        "params": ["users", "id", "pk_users", "PRIMARY KEY"],
    }


def test_custom_feedback_on_success(mock_cursor):
    mock_cursor.fetchall.return_value = [("users", "pk_users", "PRIMARY KEY")]
    test = ConstraintTest(name="users", custom_feedback="Custom constraint test message")

    result = test.run(mock_cursor)

    assert result["is_success"] is True
    assert result["message"] == {
        "test_type": "custom",
        "test_key": "custom_feedback",
        "params": ["Custom constraint test message"],
    }


def test_custom_feedback_on_failure(mock_cursor):
    mock_cursor.fetchall.return_value = []
    test = ConstraintTest(name="users", custom_feedback="Custom constraint test message")

    result = test.run(mock_cursor)

    assert result["is_success"] is False
    assert result["message"] == {
        "test_type": "custom",
        "test_key": "custom_feedback",
        "params": ["Custom constraint test message"],
    }


def test_requiring_nonexistent_constraint_name_fails(ct_games):
    test = ConstraintTest(
        name="ct_games",
        constraint_name="ct_missing",
        should_exist=True,
    )

    result = test.run(ct_games)

    assert result["message"]["test_type"] == "constraint_test"
    assert result["is_success"] is False


def test_forbidding_nonexistent_constraint_name_passes(ct_games):
    test = ConstraintTest(
        name="ct_games",
        constraint_name="ct_missing",
        should_exist=False,
    )

    result = test.run(ct_games)

    assert result["message"]["test_type"] == "constraint_test"
    assert result["is_success"] is True


def test_requiring_unique_constraint_on_primary_key_column_fails(ct_games):
    test = ConstraintTest(
        name="ct_games",
        column_name="id",
        constraint_type="UNIQUE",
        should_exist=True,
    )

    result = test.run(ct_games)

    assert result["message"]["test_type"] == "constraint_test"
    assert result["is_success"] is False


def test_forbidding_unique_constraint_on_primary_key_column_passes(ct_games):
    test = ConstraintTest(
        name="ct_games",
        column_name="id",
        constraint_type="UNIQUE",
        should_exist=False,
    )

    result = test.run(ct_games)

    assert result["message"]["test_type"] == "constraint_test"
    assert result["is_success"] is True


def test_requiring_foreign_key_on_white_player_passes(ct_games):
    test = ConstraintTest(
        name="ct_games",
        column_name="white_player",
        constraint_type="FOREIGN KEY",
        should_exist=True,
    )

    result = test.run(ct_games)

    assert result["message"]["test_type"] == "constraint_test"
    assert result["is_success"] is True


def test_forbidding_foreign_key_on_white_player_fails(ct_games):
    test = ConstraintTest(
        name="ct_games",
        column_name="white_player",
        constraint_type="FOREIGN KEY",
        should_exist=False,
    )

    result = test.run(ct_games)

    assert result["message"]["test_type"] == "constraint_test"
    assert result["is_success"] is False


def test_requiring_foreign_key_on_black_player_passes(ct_games):
    test = ConstraintTest(
        name="ct_games",
        column_name="black_player",
        constraint_type="FOREIGN KEY",
        should_exist=True,
    )

    result = test.run(ct_games)

    assert result["message"]["test_type"] == "constraint_test"
    assert result["is_success"] is True


def test_forbidding_foreign_key_on_black_player_fails(ct_games):
    test = ConstraintTest(
        name="ct_games",
        column_name="black_player",
        constraint_type="FOREIGN KEY",
        should_exist=False,
    )

    result = test.run(ct_games)

    assert result["message"]["test_type"] == "constraint_test"
    assert result["is_success"] is False


def test_requiring_foreign_key_on_id_fails(ct_games):
    test = ConstraintTest(
        name="ct_games",
        column_name="id",
        constraint_type="FOREIGN KEY",
        should_exist=True,
    )

    result = test.run(ct_games)

    assert result["message"]["test_type"] == "constraint_test"
    assert result["is_success"] is False


def test_forbidding_foreign_key_on_id_passes(ct_games):
    test = ConstraintTest(
        name="ct_games",
        column_name="id",
        constraint_type="FOREIGN KEY",
        should_exist=False,
    )

    result = test.run(ct_games)

    assert result["message"]["test_type"] == "constraint_test"
    assert result["is_success"] is True


def test_requiring_foreign_key_on_unconstrained_note_fails(ct_games):
    test = ConstraintTest(
        name="ct_games",
        column_name="note",
        constraint_type="FOREIGN KEY",
        should_exist=True,
    )

    result = test.run(ct_games)

    assert result["message"]["test_type"] == "constraint_test"
    assert result["is_success"] is False


def test_forbidding_foreign_key_on_unconstrained_note_passes(ct_games):
    test = ConstraintTest(
        name="ct_games",
        column_name="note",
        constraint_type="FOREIGN KEY",
        should_exist=False,
    )

    result = test.run(ct_games)

    assert result["message"]["test_type"] == "constraint_test"
    assert result["is_success"] is True


def test_requiring_check_on_minimum_score_passes(ct_games):
    test = ConstraintTest(
        name="ct_games",
        column_name="minimum_score",
        constraint_type="CHECK",
        should_exist=True,
    )

    result = test.run(ct_games)

    assert result["message"]["test_type"] == "constraint_test"
    assert result["is_success"] is True


def test_forbidding_check_on_minimum_score_fails(ct_games):
    test = ConstraintTest(
        name="ct_games",
        column_name="minimum_score",
        constraint_type="CHECK",
        should_exist=False,
    )

    result = test.run(ct_games)

    assert result["message"]["test_type"] == "constraint_test"
    assert result["is_success"] is False


def test_requiring_check_on_unrelated_white_player_fails(ct_games):
    test = ConstraintTest(
        name="ct_games",
        column_name="white_player",
        constraint_type="CHECK",
        should_exist=True,
    )

    result = test.run(ct_games)

    assert result["message"]["test_type"] == "constraint_test"
    assert result["is_success"] is False


def test_forbidding_check_on_unrelated_white_player_passes(ct_games):
    test = ConstraintTest(
        name="ct_games",
        column_name="white_player",
        constraint_type="CHECK",
        should_exist=False,
    )

    result = test.run(ct_games)

    assert result["message"]["test_type"] == "constraint_test"
    assert result["is_success"] is True


def test_requiring_same_named_check_on_another_table_fails(ct_games):
    test = ConstraintTest(
        name="ct_games",
        column_name="rating",
        constraint_name="ct_score_range",
        constraint_type="CHECK",
        should_exist=True,
    )

    result = test.run(ct_games)

    assert result["message"]["test_type"] == "constraint_test"
    assert result["is_success"] is False


def test_forbidding_same_named_check_on_another_table_passes(ct_games):
    test = ConstraintTest(
        name="ct_games",
        column_name="rating",
        constraint_name="ct_score_range",
        constraint_type="CHECK",
        should_exist=False,
    )

    result = test.run(ct_games)

    assert result["message"]["test_type"] == "constraint_test"
    assert result["is_success"] is True


def test_requiring_composite_unique_on_both_scores_passes(ct_games):
    test = ConstraintTest(
        name="ct_games",
        column_name=["home_score", "away_score"],
        constraint_type="UNIQUE",
        should_exist=True,
    )

    result = test.run(ct_games)

    assert result["message"]["test_type"] == "constraint_test"
    assert result["is_success"] is True


def test_forbidding_composite_unique_on_both_scores_fails(ct_games):
    test = ConstraintTest(
        name="ct_games",
        column_name=["home_score", "away_score"],
        constraint_type="UNIQUE",
        should_exist=False,
    )

    result = test.run(ct_games)

    assert result["message"]["test_type"] == "constraint_test"
    assert result["is_success"] is False


def test_requiring_single_foreign_key_covering_both_players_fails(ct_games):
    test = ConstraintTest(
        name="ct_games",
        column_name=["white_player", "black_player"],
        constraint_type="FOREIGN KEY",
        should_exist=True,
    )

    result = test.run(ct_games)

    assert result["message"]["test_type"] == "constraint_test"
    assert result["is_success"] is False


def test_forbidding_single_foreign_key_covering_both_players_passes(ct_games):
    test = ConstraintTest(
        name="ct_games",
        column_name=["white_player", "black_player"],
        constraint_type="FOREIGN KEY",
        should_exist=False,
    )

    result = test.run(ct_games)

    assert result["message"]["test_type"] == "constraint_test"
    assert result["is_success"] is True


def test_rerun_checks_every_requested_column(ct_games):
    test = ConstraintTest(name="ct_games", column_name=["home_score", "missing"], constraint_type="UNIQUE")
    first = test.run(ct_games)
    second = test.run(ct_games)
    assert test.column_name == ["home_score", "missing"]
    for result in (first, second):
        assert result["message"]["test_type"] == "constraint_test"
        assert result["is_success"] is False

