"""Feedback examples use a mock cursor. Matching examples use temporary PostgreSQL tables."""
import pytest

from silmused.Translator import Translator
from silmused.tests.ConstraintTest import ConstraintTest

pytestmark = pytest.mark.ci


def test_all_locales_have_the_same_constraint_feedback_keys():
    locales = Translator().data
    expected = locales["en"]["constraint_test"].keys()
    for locale, messages in locales.items():
        assert messages["constraint_test"].keys() == expected, locale


def mock_column_lookup(mock_cursor, constraint_rows):
    """Return the constraints that match all requested criteria."""
    mock_cursor.fetchall.return_value = constraint_rows


def test_required_table_constraint_found(mock_cursor, assert_rendered_feedback_translates):
    mock_cursor.fetchall.return_value = [("users", "pk_users", "PRIMARY KEY")]
    test = ConstraintTest(name="users")

    result = test.run(mock_cursor)

    assert result["is_success"] is True
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_constraint_should_exist_positive_feedback",
        "params": {"table_name": "users"},
    }
    assert_rendered_feedback_translates(result)


def test_required_table_constraint_missing(mock_cursor, assert_rendered_feedback_translates):
    mock_cursor.fetchall.return_value = []
    test = ConstraintTest(name="users")

    result = test.run(mock_cursor)

    assert result["is_success"] is False
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_constraint_should_exist_negative_feedback",
        "params": {"table_name": "users"},
    }
    assert_rendered_feedback_translates(result)


def test_forbidden_table_constraint_found(mock_cursor, assert_rendered_feedback_translates):
    mock_cursor.fetchall.return_value = [("users", "pk_users", "PRIMARY KEY")]
    test = ConstraintTest(name="users", should_exist=False)

    result = test.run(mock_cursor)

    assert result["is_success"] is False
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_constraint_should_not_exist_negative_feedback",
        "params": {"table_name": "users"},
    }
    assert_rendered_feedback_translates(result)


def test_forbidden_table_constraint_missing(mock_cursor, assert_rendered_feedback_translates):
    mock_cursor.fetchall.return_value = []
    test = ConstraintTest(name="users", should_exist=False)

    result = test.run(mock_cursor)

    assert result["is_success"] is True
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_constraint_should_not_exist_positive_feedback",
        "params": {"table_name": "users"},
    }
    assert_rendered_feedback_translates(result)


def test_required_table_constraint_name_found(mock_cursor, assert_rendered_feedback_translates):
    mock_cursor.fetchall.return_value = [("users", "pk_users", "PRIMARY KEY")]
    test = ConstraintTest(name="users", constraint_name="pk_users")

    result = test.run(mock_cursor)

    assert result["is_success"] is True
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_constraint_name_should_exist_positive_feedback",
        "params": {"constraint_name": "pk_users", "table_name": "users"},
    }
    assert_rendered_feedback_translates(result)


def test_required_table_constraint_name_missing(mock_cursor, assert_rendered_feedback_translates):
    mock_cursor.fetchall.return_value = []
    test = ConstraintTest(name="users", constraint_name="pk_users")

    result = test.run(mock_cursor)

    assert result["is_success"] is False
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_constraint_name_should_exist_negative_feedback",
        "params": {"constraint_name": "pk_users", "table_name": "users"},
    }
    assert_rendered_feedback_translates(result)


def test_forbidden_table_constraint_name_found(mock_cursor, assert_rendered_feedback_translates):
    mock_cursor.fetchall.return_value = [("users", "pk_users", "PRIMARY KEY")]
    test = ConstraintTest(name="users", constraint_name="pk_users", should_exist=False)

    result = test.run(mock_cursor)

    assert result["is_success"] is False
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_constraint_name_should_not_exist_negative_feedback",
        "params": {"constraint_name": "pk_users", "table_name": "users"},
    }
    assert_rendered_feedback_translates(result)


def test_forbidden_table_constraint_name_missing(mock_cursor, assert_rendered_feedback_translates):
    mock_cursor.fetchall.return_value = []
    test = ConstraintTest(name="users", constraint_name="pk_users", should_exist=False)

    result = test.run(mock_cursor)

    assert result["is_success"] is True
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_constraint_name_should_not_exist_positive_feedback",
        "params": {"constraint_name": "pk_users", "table_name": "users"},
    }
    assert_rendered_feedback_translates(result)


def test_required_table_constraint_type_found(mock_cursor, assert_rendered_feedback_translates):
    mock_cursor.fetchall.return_value = [("users", "pk_users", "PRIMARY KEY")]
    test = ConstraintTest(name="users", constraint_type="PRIMARY KEY")

    result = test.run(mock_cursor)

    assert result["is_success"] is True
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_constraint_type_should_exist_positive_feedback",
        "params": {"constraint_type": "PRIMARY KEY", "table_name": "users"},
    }
    assert_rendered_feedback_translates(result)


def test_required_table_constraint_type_missing(mock_cursor, assert_rendered_feedback_translates):
    mock_cursor.fetchall.return_value = []
    test = ConstraintTest(name="users", constraint_type="PRIMARY KEY")

    result = test.run(mock_cursor)

    assert result["is_success"] is False
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_constraint_type_should_exist_negative_feedback",
        "params": {"constraint_type": "PRIMARY KEY", "table_name": "users"},
    }
    assert_rendered_feedback_translates(result)


def test_forbidden_table_constraint_type_found(mock_cursor, assert_rendered_feedback_translates):
    mock_cursor.fetchall.return_value = [("users", "pk_users", "PRIMARY KEY")]
    test = ConstraintTest(name="users", constraint_type="PRIMARY KEY", should_exist=False)

    result = test.run(mock_cursor)

    assert result["is_success"] is False
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_constraint_type_should_not_exist_negative_feedback",
        "params": {"constraint_type": "PRIMARY KEY", "table_name": "users"},
    }
    assert_rendered_feedback_translates(result)


def test_forbidden_table_constraint_type_missing(mock_cursor, assert_rendered_feedback_translates):
    mock_cursor.fetchall.return_value = []
    test = ConstraintTest(name="users", constraint_type="PRIMARY KEY", should_exist=False)

    result = test.run(mock_cursor)

    assert result["is_success"] is True
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_constraint_type_should_not_exist_positive_feedback",
        "params": {"constraint_type": "PRIMARY KEY", "table_name": "users"},
    }
    assert_rendered_feedback_translates(result)


def test_required_table_constraint_name_and_type_found(mock_cursor, assert_rendered_feedback_translates):
    mock_cursor.fetchall.return_value = [("users", "pk_users", "PRIMARY KEY")]
    test = ConstraintTest(name="users", constraint_name="pk_users", constraint_type="PRIMARY KEY")

    result = test.run(mock_cursor)

    assert result["is_success"] is True
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_constraint_name_and_type_should_exist_positive_feedback",
        "params": {"constraint_name": "pk_users", "constraint_type": "PRIMARY KEY", "table_name": "users"},
    }
    assert_rendered_feedback_translates(result)


def test_required_table_constraint_name_and_type_missing(mock_cursor, assert_rendered_feedback_translates):
    mock_cursor.fetchall.return_value = []
    test = ConstraintTest(name="users", constraint_name="pk_users", constraint_type="PRIMARY KEY")

    result = test.run(mock_cursor)

    assert result["is_success"] is False
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_constraint_name_and_type_should_exist_negative_feedback",
        "params": {"constraint_name": "pk_users", "constraint_type": "PRIMARY KEY", "table_name": "users"},
    }
    assert_rendered_feedback_translates(result)


def test_forbidden_table_constraint_name_and_type_found(mock_cursor, assert_rendered_feedback_translates):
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
        "params": {"constraint_name": "pk_users", "constraint_type": "PRIMARY KEY", "table_name": "users"},
    }
    assert_rendered_feedback_translates(result)


def test_forbidden_table_constraint_name_and_type_missing(mock_cursor, assert_rendered_feedback_translates):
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
        "params": {"constraint_name": "pk_users", "constraint_type": "PRIMARY KEY", "table_name": "users"},
    }
    assert_rendered_feedback_translates(result)


def test_required_table_column_constraint_found(mock_cursor, assert_rendered_feedback_translates):
    mock_column_lookup(mock_cursor, constraint_rows=[("users", "pk_users", "PRIMARY KEY")])
    test = ConstraintTest(name="users", column_name="id")

    result = test.run(mock_cursor)

    assert result["is_success"] is True
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_column_constraint_should_exist_positive_feedback",
        "params": {"table_name": "users", "column_name": "id"},
    }
    assert_rendered_feedback_translates(result)


def test_required_table_column_constraint_missing(mock_cursor, assert_rendered_feedback_translates):
    mock_column_lookup(mock_cursor, constraint_rows=[])
    test = ConstraintTest(name="users", column_name="id")

    result = test.run(mock_cursor)

    assert result["is_success"] is False
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_column_constraint_should_exist_negative_feedback",
        "params": {"table_name": "users", "column_name": "id"},
    }
    assert_rendered_feedback_translates(result)


def test_forbidden_table_column_constraint_found(mock_cursor, assert_rendered_feedback_translates):
    mock_column_lookup(mock_cursor, constraint_rows=[("users", "pk_users", "PRIMARY KEY")])
    test = ConstraintTest(name="users", column_name="id", should_exist=False)

    result = test.run(mock_cursor)

    assert result["is_success"] is False
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_column_constraint_should_not_exist_negative_feedback",
        "params": {"table_name": "users", "column_name": "id"},
    }
    assert_rendered_feedback_translates(result)


def test_forbidden_table_column_constraint_missing(mock_cursor, assert_rendered_feedback_translates):
    mock_column_lookup(mock_cursor, constraint_rows=[])
    test = ConstraintTest(name="users", column_name="id", should_exist=False)

    result = test.run(mock_cursor)

    assert result["is_success"] is True
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_column_constraint_should_not_exist_positive_feedback",
        "params": {"table_name": "users", "column_name": "id"},
    }
    assert_rendered_feedback_translates(result)


def test_required_table_column_constraint_name_found(mock_cursor, assert_rendered_feedback_translates):
    mock_column_lookup(mock_cursor, constraint_rows=[("users", "pk_users", "PRIMARY KEY")])
    test = ConstraintTest(name="users", column_name="id", constraint_name="pk_users")

    result = test.run(mock_cursor)

    assert result["is_success"] is True
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_column_constraint_name_should_exist_positive_feedback",
        "params": {"table_name": "users", "column_name": "id", "constraint_name": "pk_users"},
    }
    assert_rendered_feedback_translates(result)


def test_required_table_column_constraint_name_missing(mock_cursor, assert_rendered_feedback_translates):
    mock_column_lookup(mock_cursor, constraint_rows=[])
    test = ConstraintTest(name="users", column_name="id", constraint_name="pk_users")

    result = test.run(mock_cursor)

    assert result["is_success"] is False
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_column_constraint_name_should_exist_negative_feedback",
        "params": {"table_name": "users", "column_name": "id", "constraint_name": "pk_users"},
    }
    assert_rendered_feedback_translates(result)


def test_forbidden_table_column_constraint_name_found(mock_cursor, assert_rendered_feedback_translates):
    mock_column_lookup(mock_cursor, constraint_rows=[("users", "pk_users", "PRIMARY KEY")])
    test = ConstraintTest(name="users", column_name="id", constraint_name="pk_users", should_exist=False)

    result = test.run(mock_cursor)

    assert result["is_success"] is False
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_column_constraint_name_should_not_exist_negative_feedback",
        "params": {"table_name": "users", "column_name": "id", "constraint_name": "pk_users"},
    }
    assert_rendered_feedback_translates(result)


def test_forbidden_table_column_constraint_name_missing(mock_cursor, assert_rendered_feedback_translates):
    mock_column_lookup(mock_cursor, constraint_rows=[])
    test = ConstraintTest(name="users", column_name="id", constraint_name="pk_users", should_exist=False)

    result = test.run(mock_cursor)

    assert result["is_success"] is True
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_column_constraint_name_should_not_exist_positive_feedback",
        "params": {"table_name": "users", "column_name": "id", "constraint_name": "pk_users"},
    }
    assert_rendered_feedback_translates(result)


def test_required_table_column_constraint_type_found(mock_cursor, assert_rendered_feedback_translates):
    mock_column_lookup(mock_cursor, constraint_rows=[("users", "pk_users", "PRIMARY KEY")])
    test = ConstraintTest(name="users", column_name="id", constraint_type="PRIMARY KEY")

    result = test.run(mock_cursor)

    assert result["is_success"] is True
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_column_constraint_type_should_exist_positive_feedback",
        "params": {"table_name": "users", "column_name": "id", "constraint_type": "PRIMARY KEY"},
    }
    assert_rendered_feedback_translates(result)


def test_required_table_column_constraint_type_missing(mock_cursor, assert_rendered_feedback_translates):
    mock_column_lookup(mock_cursor, constraint_rows=[])
    test = ConstraintTest(name="users", column_name="id", constraint_type="PRIMARY KEY")

    result = test.run(mock_cursor)

    assert result["is_success"] is False
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "table_column_constraint_type_should_exist_negative_feedback",
        "params": {"table_name": "users", "column_name": "id", "constraint_type": "PRIMARY KEY"},
    }
    assert_rendered_feedback_translates(result)


def test_forbidden_table_column_constraint_type_found(mock_cursor, assert_rendered_feedback_translates):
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
        "params": {"table_name": "users", "column_name": "id", "constraint_type": "PRIMARY KEY"},
    }
    assert_rendered_feedback_translates(result)


def test_forbidden_table_column_constraint_type_missing(mock_cursor, assert_rendered_feedback_translates):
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
        "params": {"table_name": "users", "column_name": "id", "constraint_type": "PRIMARY KEY"},
    }
    assert_rendered_feedback_translates(result)


def test_required_table_column_constraint_name_and_type_found(mock_cursor, assert_rendered_feedback_translates):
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
        "params": {"table_name": "users", "column_name": "id", "constraint_name": "pk_users", "constraint_type": "PRIMARY KEY"},
    }
    assert_rendered_feedback_translates(result)


def test_required_table_column_constraint_name_and_type_missing(mock_cursor, assert_rendered_feedback_translates):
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
        "params": {"table_name": "users", "column_name": "id", "constraint_name": "pk_users", "constraint_type": "PRIMARY KEY"},
    }
    assert_rendered_feedback_translates(result)


def test_forbidden_table_column_constraint_name_and_type_found(mock_cursor, assert_rendered_feedback_translates):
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
        "params": {"table_name": "users", "column_name": "id", "constraint_name": "pk_users", "constraint_type": "PRIMARY KEY"},
    }
    assert_rendered_feedback_translates(result)


def test_forbidden_table_column_constraint_name_and_type_missing(mock_cursor, assert_rendered_feedback_translates):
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
        "params": {"table_name": "users", "column_name": "id", "constraint_name": "pk_users", "constraint_type": "PRIMARY KEY"},
    }
    assert_rendered_feedback_translates(result)


def test_custom_feedback_on_success(mock_cursor, assert_rendered_feedback_translates):
    mock_cursor.fetchall.return_value = [("users", "pk_users", "PRIMARY KEY")]
    test = ConstraintTest(name="users", custom_feedback="Custom constraint test message")

    result = test.run(mock_cursor)

    assert result["is_success"] is True
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "custom_feedback",
        "params": {"message": "Custom constraint test message"},
    }
    assert_rendered_feedback_translates(result)


def test_custom_feedback_on_failure(mock_cursor, assert_rendered_feedback_translates):
    mock_cursor.fetchall.return_value = []
    test = ConstraintTest(name="users", custom_feedback="Custom constraint test message")

    result = test.run(mock_cursor)

    assert result["is_success"] is False
    assert result["message"] == {
        "test_type": "constraint_test",
        "test_key": "custom_feedback",
        "params": {"message": "Custom constraint test message"},
    }
    assert_rendered_feedback_translates(result)


def test_partial_column_match(mock_cursor, assert_rendered_feedback_translates):
    mock_cursor.fetchall.side_effect = [[], [("id",)]]
    test = ConstraintTest(name="users", column_name=["id", "email"])

    result = test.run(mock_cursor)

    assert result["is_success"] is False
    assert result["message"]["test_key"] == "multi_column_name_negative_feedback"
    assert result["message"]["params"] == {
        "table_name": "users",
        "column_name": ["id", "email"],
        "found_columns": ["id"],
    }
    assert_rendered_feedback_translates(result)


def test_named_constraint_on_other_columns(mock_cursor, assert_rendered_feedback_translates):
    mock_cursor.fetchall.side_effect = [[], [("id",)]]
    test = ConstraintTest(name="users", column_name=["id", "email"], constraint_name="user_key")

    result = test.run(mock_cursor)

    assert result["is_success"] is False
    assert result["message"]["test_key"] == "multi_column_constraint_name_negative_feedback"
    assert result["message"]["params"] == {
        "table_name": "users",
        "column_name": ["id", "email"],
        "constraint_name": "user_key",
        "found_columns": ["id"],
    }
    assert_rendered_feedback_translates(result)


def test_missing_named_constraint_for_columns(mock_cursor, assert_rendered_feedback_translates):
    mock_cursor.fetchall.side_effect = [[], []]
    test = ConstraintTest(name="users", column_name=["id", "email"], constraint_name="user_key")

    result = test.run(mock_cursor)

    assert result["is_success"] is False
    assert result["message"]["test_key"] == "multi_column_constraint_name_column_not_found_negative_feedback"
    assert result["message"]["params"] == {
        "table_name": "users",
        "column_name": ["id", "email"],
        "constraint_name": "user_key",
    }
    assert_rendered_feedback_translates(result)


def test_not_null_does_not_satisfy_an_expression_check(ct_games):
    ct_games.execute("ALTER TABLE ct_games ALTER COLUMN note SET NOT NULL")
    test = ConstraintTest(name="ct_games", column_name="note", constraint_type="CHECK")

    result = test.run(ct_games)

    assert result["is_success"] is False
    assert result["message"]["test_key"] == "table_column_constraint_type_should_exist_negative_feedback"


def test_foreign_key_feedback_lists_only_foreign_key_columns(ct_games):
    test = ConstraintTest(name="ct_games", column_name=["white_player", "note"], constraint_type="FOREIGN KEY")

    result = test.run(ct_games)

    assert result["is_success"] is False
    assert result["message"]["test_key"] == "multi_column_name_negative_feedback"
    assert sorted(result["message"]["params"]["found_columns"]) == ["black_player", "white_player"]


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


def test_score_check_accepts_boundary_rejects_lower_score_and_rolls_back(ct_games, assert_rendered_feedback_translates):
    ct_games.execute("INSERT INTO ct_games (id) VALUES (10)")
    test = ConstraintTest(
        name="ct_games", constraint_type="CHECK", constraint_name="ct_score_range",
        valid_row={"id": 11, "home_score": 5, "minimum_score": 5},
        invalid_row={"id": 11, "home_score": 4, "minimum_score": 5},
    )

    result = test.run(ct_games)

    assert result["is_success"] is True
    assert result["message"]["test_key"] == "check_enforcement_positive_feedback"
    assert_rendered_feedback_translates(result)
    ct_games.execute("SELECT id FROM ct_games")
    assert ct_games.fetchall() == [(10,)]


def test_score_check_fails_if_invalid_row_is_accepted(ct_games, assert_rendered_feedback_translates):
    test = ConstraintTest(
        name="ct_games", constraint_type="CHECK", constraint_name="ct_score_range",
        valid_row={"id": 1, "home_score": 5, "minimum_score": 5},
        invalid_row={"id": 1, "home_score": 6, "minimum_score": 5},
    )

    result = test.run(ct_games)

    assert result["is_success"] is False
    assert result["message"]["test_key"] == "check_invalid_row_accepted"
    assert_rendered_feedback_translates(result)
    ct_games.execute("SELECT id FROM ct_games")
    assert ct_games.fetchall() == []


def test_score_check_fails_if_another_check_rejects_invalid_row(ct_games, assert_rendered_feedback_translates):
    ct_games.execute("ALTER TABLE ct_games ADD CONSTRAINT positive_score CHECK (home_score > 0)")
    test = ConstraintTest(
        name="ct_games", constraint_type="CHECK", constraint_name="ct_score_range",
        valid_row={"id": 1, "home_score": 1, "minimum_score": 0},
        invalid_row={"id": 1, "home_score": 0, "minimum_score": 0},
    )

    result = test.run(ct_games)

    assert result["is_success"] is False
    assert result["message"]["test_key"] == "check_invalid_row_wrong_error"
    assert_rendered_feedback_translates(result)
    ct_games.execute("SELECT id FROM ct_games")
    assert ct_games.fetchall() == []


def test_score_check_fails_if_valid_row_is_rejected(ct_games, assert_rendered_feedback_translates):
    test = ConstraintTest(
        name="ct_games", constraint_type="CHECK", constraint_name="ct_score_range",
        valid_row={"id": 1, "home_score": 1, "minimum_score": 2},
        invalid_row={"id": 1, "home_score": 0, "minimum_score": 2},
    )

    result = test.run(ct_games)

    assert result["is_success"] is False
    assert result["message"]["test_key"] == "check_valid_row_rejected"
    assert_rendered_feedback_translates(result)
    ct_games.execute("SELECT id FROM ct_games")
    assert ct_games.fetchall() == []

