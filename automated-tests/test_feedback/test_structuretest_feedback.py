"""
Tests for StructureTest and its subclasses' feedback messages.

Shared tests run against every structure test class via the structure_test_class
fixture; element tests run against classes that support element checks.
"""

import pytest

from silmused.Translator import Translator
from silmused.tests.StructureTest import StructureTest
from silmused.tests.ViewStructureTest import ViewStructureTest
from silmused.tests.QueryStructureTest import QueryStructureTest

pytestmark = pytest.mark.ci


@pytest.fixture(params=[StructureTest, ViewStructureTest, QueryStructureTest])
def structure_test_class(request):
    return request.param


@pytest.fixture(params=[ViewStructureTest, QueryStructureTest])
def element_test_class(request):
    return request.param


class TestStructureTestFeedback:
    """Tests for StructureTest feedback generation."""

    def test_structure_should_exist_positive_feedback(
            self,
            mock_cursor,
            sample_table_result,
            structure_test_class,
            assert_translates
    ):
        """Test positive feedback when the table exists."""
        mock_cursor.fetchall.return_value = sample_table_result

        test = structure_test_class(
            name="users",
            title="structure_should_exist_positive_feedback",
            points=10,
        )

        result = test.run(mock_cursor)

        assert result["is_success"] is True
        assert result["message"]["test_type"] == structure_test_class.test_type
        assert result["message"]["test_key"] == "structure_should_exist_positive_feedback"
        assert result['message']['params'][structure_test_class.name_parameter] == 'users'

        assert_translates(result)

    def test_structure_should_exist_negative_feedback(
            self,
            mock_cursor,
            structure_test_class,
            assert_translates
    ):
        """Test negative feedback when the table does not exist."""
        mock_cursor.fetchall.return_value = []

        test = structure_test_class(
            name="nonexistent",
            title="structure_should_exist_negative_feedback",
            points=10,
        )

        result = test.run(mock_cursor)

        assert result["is_success"] is False
        assert result["message"]["test_type"] == structure_test_class.test_type
        assert (
                result["message"]["test_key"]
                == "structure_should_exist_negative_feedback"
        )
        assert result["message"]["params"] == {
            structure_test_class.name_parameter: "nonexistent",
        }

        assert_translates(result)

    def test_column_should_exist_positive_feedback(
            self,
            mock_cursor,
            sample_table_result,
            structure_test_class,
            assert_translates
    ):
        """Test positive feedback when the column exists."""
        mock_cursor.fetchall.return_value = [sample_table_result[0]]

        test = structure_test_class(
            name="users",
            column_name="id",
            title="column_should_exist_positive_feedback",
            points=10,
        )

        result = test.run(mock_cursor)

        assert result["is_success"] is True
        assert result["message"]["test_type"] == structure_test_class.test_type
        assert (
                result["message"]["test_key"]
                == "column_should_exist_positive_feedback"
        )
        assert result["message"]["params"] == {
            structure_test_class.name_parameter: "users",
            "column_name": "id",
        }

        assert_translates(result)

    def test_column_should_exist_negative_feedback(
            self,
            mock_cursor,
            structure_test_class,
            assert_translates
    ):
        """Test negative feedback when the column does not exist."""
        mock_cursor.fetchall.return_value = []

        test = structure_test_class(
            name="users",
            column_name="nonexistent",
            title="column_should_exist_negative_feedback",
            points=10,
        )

        result = test.run(mock_cursor)

        assert result["is_success"] is False
        assert result["message"]["test_type"] == structure_test_class.test_type
        assert (
                result["message"]["test_key"]
                == "column_should_exist_negative_feedback"
        )
        assert result["message"]["params"] == {
            structure_test_class.name_parameter: "users",
            "column_name": "nonexistent",
        }

        assert_translates(result)

    def test_structure_should_not_exist_positive_feedback(
            self,
            mock_cursor,
            structure_test_class,
            assert_translates
    ):
        """Test positive feedback when the table should not and does not exist."""
        mock_cursor.fetchall.return_value = []

        test = structure_test_class(
            name="deleted_table",
            should_exist=False,
            title="structure_should_not_exist_positive_feedback",
            points=10,
        )

        result = test.run(mock_cursor)

        assert result["is_success"] is True
        assert result["message"]["test_type"] == structure_test_class.test_type
        assert (
                result["message"]["test_key"]
                == "structure_should_not_exist_positive_feedback"
        )
        assert result["message"]["params"] == {
            structure_test_class.name_parameter: "deleted_table",
        }

        assert_translates(result)

    def test_structure_should_not_exist_negative_feedback(
            self,
            mock_cursor,
            sample_table_result,
            structure_test_class,
            assert_translates
    ):
        """Test negative feedback when the table exists but should not."""
        mock_cursor.fetchall.return_value = sample_table_result

        test = structure_test_class(
            name="users",
            should_exist=False,
            title="structure_should_not_exist_negative_feedback",
            points=10,
        )

        result = test.run(mock_cursor)

        assert result["is_success"] is False
        assert result["message"]["test_type"] == structure_test_class.test_type
        assert (
                result["message"]["test_key"]
                == "structure_should_not_exist_negative_feedback"
        )
        assert result["message"]["params"] == {
            structure_test_class.name_parameter: "users",
        }

        assert_translates(result)

    def test_column_should_not_exist_positive_feedback(
            self,
            mock_cursor,
            structure_test_class,
            assert_translates
    ):
        """Test positive feedback when the column should not and does not exist."""
        mock_cursor.fetchall.return_value = []

        test = structure_test_class(
            name="users",
            column_name="deleted_column",
            should_exist=False,
            title="column_should_not_exist_positive_feedback",
            points=10,
        )

        result = test.run(mock_cursor)

        assert result["is_success"] is True
        assert result["message"]["test_type"] == structure_test_class.test_type
        assert (
                result["message"]["test_key"]
                == "column_should_not_exist_positive_feedback"
        )
        assert result["message"]["params"] == {
            structure_test_class.name_parameter: "users",
            "column_name": "deleted_column",
        }

        assert_translates(result)

    def test_column_should_not_exist_negative_feedback(
            self,
            mock_cursor,
            sample_table_result,
            structure_test_class,
            assert_translates
    ):
        """Test negative feedback when the column exists but should not."""
        mock_cursor.fetchall.return_value = [sample_table_result[0]]

        test = structure_test_class(
            name="users",
            column_name="id",
            should_exist=False,
            title="column_should_not_exist_negative_feedback",
            points=10,
        )

        result = test.run(mock_cursor)

        assert result["is_success"] is False
        assert result["message"]["test_type"] == structure_test_class.test_type
        assert (
                result["message"]["test_key"]
                == "column_should_not_exist_negative_feedback"
        )
        assert result["message"]["params"] == {
            structure_test_class.name_parameter: "users",
            "column_name": "id",
        }

        assert_translates(result)

    def test_expected_type_check_positive_feedback(
            self,
            mock_cursor,
            structure_test_class,
            assert_translates
    ):
        """Test positive feedback when the column data type is correct."""
        mock_cursor.fetchall.return_value = [
            ("integer", None)
        ]

        test = structure_test_class(
            name="users",
            column_name="id",
            expected_type="integer",
            title="expected_type_check_positive_feedback",
            points=10,
        )

        result = test.run(mock_cursor)

        assert result["is_success"] is True
        assert result["message"]["test_type"] == structure_test_class.test_type
        assert (
                result["message"]["test_key"]
                == "expected_type_check_positive_feedback"
        )
        assert result["message"]["params"] == {
            structure_test_class.name_parameter: "users",
            "column_name": "id",
            "expected_type": "integer",
        }

        assert_translates(result)

    def test_expected_type_check_negative_feedback(
            self,
            mock_cursor,
            structure_test_class,
            assert_translates
    ):
        """Test negative feedback when the column data type is incorrect."""
        mock_cursor.fetchall.return_value = [
            ("character varying", None)
        ]

        test = structure_test_class(
            name="users",
            column_name="id",
            expected_type="integer",
            title="expected_type_check_negative_feedback",
            points=10,
        )

        result = test.run(mock_cursor)

        assert result["is_success"] is False
        assert result["message"]["test_type"] == structure_test_class.test_type
        assert (
                result["message"]["test_key"]
                == "expected_type_check_negative_feedback"
        )
        assert result["message"]["params"] == {
            structure_test_class.name_parameter: "users",
            "column_name": "id",
            "expected_type": "integer",
            "actual_type": "character varying",
        }

        assert_translates(result)

    @pytest.mark.parametrize(
        ("expected_type", "actual_type"),
        [
            ("float", "float"),
            ("float", "double precision"),
            ("float", "real"),
            ("float", "numeric"),
            ("integer", "smallint"),
            ("integer", "bigint"),
            ("integer", "integer"),
            ("text", "text"),
            ("boolean", "boolean"),
            ("varchar", "character varying"),
        ],
    )
    def test_equivalent_expected_types_positive_feedback(
            self,
            mock_cursor,
            expected_type,
            actual_type,
            structure_test_class,
            assert_translates
    ):
        """Test each supported expected-type mapping."""
        mock_cursor.fetchall.return_value = [
            (actual_type, None)
        ]

        test = structure_test_class(
            name="users",
            column_name="value",
            expected_type=expected_type,
            points=10,
        )

        result = test.run(mock_cursor)

        assert result["is_success"] is True
        assert (
                result["message"]["test_key"]
                == "expected_type_check_positive_feedback"
        )
        assert result["message"]["params"] == {
            structure_test_class.name_parameter: "users",
            "column_name": "value",
            "expected_type": expected_type,
        }

        assert_translates(result)

    @pytest.mark.parametrize(
        ("expected_type", "actual_type"),
        [
            ("float", "double"),
            ("float", "decimal"),
            ("integer", "tinyint"),
            ("integer", "mediumint"),
            ("integer", "int"),
        ],
    )
    def test_mysql_only_type_names_are_not_matched(
            self,
            mock_cursor,
            expected_type,
            actual_type,
            structure_test_class
    ):
        """Postgres never reports these names, so they are not in TYPE_MAPPING."""
        mock_cursor.fetchall.return_value = [(actual_type, None)]

        test = structure_test_class(
            name="users",
            column_name="value",
            expected_type=expected_type,
            points=10,
        )

        result = test.run(mock_cursor)

        assert result["is_success"] is False
        assert result["message"]["test_key"] == "expected_type_check_negative_feedback"
        assert result["message"]["params"]["actual_type"] == actual_type

    def test_expected_character_maximum_length_positive_feedback(
            self,
            mock_cursor,
            structure_test_class,
            assert_translates
    ):
        """Test positive feedback when the maximum character length is correct."""
        mock_cursor.fetchall.return_value = [
            ("character varying", 255)
        ]

        test = structure_test_class(
            name="users",
            column_name="name",
            expected_type="varchar",
            expected_character_maximum_length=255,
            title=(
                "expected_character_maximum_length_"
                "type_check_positive_feedback"
            ),
            points=10,
        )

        result = test.run(mock_cursor)

        assert result["is_success"] is True
        assert result["message"]["test_type"] == structure_test_class.test_type
        assert (
                result["message"]["test_key"]
                == "expected_character_maximum_length_type_check_positive_feedback"
        )
        assert result["message"]["params"] == {
            structure_test_class.name_parameter: "users",
            "column_name": "name",
            "expected_character_maximum_length": 255,
        }

        assert_translates(result)

    def test_expected_character_maximum_length_negative_feedback(
            self,
            mock_cursor,
            structure_test_class,
            assert_translates
    ):
        """Test negative feedback when the maximum character length is incorrect."""
        mock_cursor.fetchall.return_value = [
            ("character varying", 100)
        ]

        test = structure_test_class(
            name="users",
            column_name="name",
            expected_type="varchar",
            expected_character_maximum_length=255,
            title=(
                "expected_character_maximum_length_"
                "type_check_negative_feedback"
            ),
            points=10,
        )

        result = test.run(mock_cursor)

        assert result["is_success"] is False
        assert result["message"]["test_type"] == structure_test_class.test_type
        assert (
                result["message"]["test_key"]
                == "expected_character_maximum_length_type_check_negative_feedback"
        )
        assert result["message"]["params"] == {
            structure_test_class.name_parameter: "users",
            "column_name": "name",
            "expected_character_maximum_length": 255,
            "actual_character_maximum_length": 100,
        }

        assert_translates(result)

    def test_varchar_expected_but_actual_type_is_incorrect(
            self,
            mock_cursor,
            structure_test_class,
            assert_translates
    ):
        """Test varchar feedback when the actual data type is not varchar."""
        mock_cursor.fetchall.return_value = [
            ("text", None)
        ]

        test = structure_test_class(
            name="users",
            column_name="name",
            expected_type="varchar",
            expected_character_maximum_length=255,
            points=10,
        )

        result = test.run(mock_cursor)

        assert result["is_success"] is False
        assert (
                result["message"]["test_key"]
                == "expected_type_check_negative_feedback"
        )
        assert result["message"]["params"] == {
            structure_test_class.name_parameter: "users",
            "column_name": "name",
            "expected_type": "varchar",
            "actual_type": "text",
        }

        assert_translates(result)

    def test_expected_value_should_exist_positive_feedback(
            self,
            mock_cursor,
            structure_test_class,
            assert_translates
    ):
        """Test positive feedback when the expected value matches."""
        mock_cursor.fetchall.return_value = [(80,)]

        test = structure_test_class(
            name="users",
            arguments=["numeric_precision"],
            expected_value=80,
            title="expected_value_should_exist_positive_feedback",
            points=10,
        )

        result = test.run(mock_cursor)

        assert result["is_success"] is True
        assert result["message"]["test_type"] == structure_test_class.test_type
        assert (
                result["message"]["test_key"]
                == "expected_value_should_exist_positive_feedback"
        )
        assert result["message"]["params"] == {
            structure_test_class.name_parameter: "users",
            "property": "numeric_precision",
            "expected_value": 80,
            "actual_value": 80,
        }

        assert_translates(result)

    def test_expected_value_should_exist_negative_feedback(
            self,
            mock_cursor,
            structure_test_class,
            assert_translates
    ):
        """Test negative feedback when the expected value does not match."""
        mock_cursor.fetchall.return_value = [(100,)]

        test = structure_test_class(
            name="users",
            arguments=["numeric_precision"],
            expected_value=80,
            title="expected_value_should_exist_negative_feedback",
            points=10,
        )

        result = test.run(mock_cursor)

        assert result["is_success"] is False
        assert result["message"]["test_type"] == structure_test_class.test_type
        assert (
                result["message"]["test_key"]
                == "expected_value_should_exist_negative_feedback"
        )
        assert result["message"]["params"] == {
            structure_test_class.name_parameter: "users",
            "property": "numeric_precision",
            "expected_value": 80,
            "actual_value": 100,
        }

        assert_translates(result)

    def test_expected_value_should_exist_negative_feedback_no_rows(
            self,
            mock_cursor,
            structure_test_class,
            assert_translates
    ):
        """Test negative expected-value feedback when no rows are returned."""
        mock_cursor.fetchall.return_value = []

        test = structure_test_class(
            name="users",
            arguments=["numeric_precision"],
            expected_value=80,
            points=10,
        )

        result = test.run(mock_cursor)

        assert result["is_success"] is False
        assert (
                result["message"]["test_key"]
                == "expected_value_should_exist_negative_feedback"
        )
        assert result["message"]["params"] == {
            structure_test_class.name_parameter: "users",
            "property": "numeric_precision",
            "expected_value": 80,
            "actual_value": None,
        }

        assert_translates(result)

    def test_expected_value_should_not_exist_positive_feedback(
            self,
            mock_cursor,
            structure_test_class,
            assert_translates
    ):
        """Test positive feedback when the forbidden value is not returned."""
        mock_cursor.fetchall.return_value = [(100,)]

        test = structure_test_class(
            name="users",
            arguments=["numeric_precision"],
            expected_value=80,
            should_exist=False,
            title="expected_value_should_not_exist_positive_feedback",
            points=10,
        )

        result = test.run(mock_cursor)

        assert result["is_success"] is True
        assert result["message"]["test_type"] == structure_test_class.test_type
        assert (
                result["message"]["test_key"]
                == "expected_value_should_not_exist_positive_feedback"
        )
        assert result["message"]["params"] == {
            structure_test_class.name_parameter: "users",
            "property": "numeric_precision",
            "expected_value": 80,
            "actual_value": 100,
        }

        assert_translates(result)

    def test_expected_value_should_not_exist_positive_feedback_no_rows(
            self,
            mock_cursor,
            structure_test_class,
            assert_translates
    ):
        """Test positive feedback when no structural value is returned."""
        mock_cursor.fetchall.return_value = []

        test = structure_test_class(
            name="users",
            arguments=["numeric_precision"],
            expected_value=80,
            should_exist=False,
            points=10,
        )

        result = test.run(mock_cursor)

        assert result["is_success"] is True
        assert (
                result["message"]["test_key"]
                == "expected_value_should_not_exist_positive_feedback"
        )
        assert result["message"]["params"] == {
            structure_test_class.name_parameter: "users",
            "property": "numeric_precision",
            "expected_value": 80,
            "actual_value": None,
        }

        assert_translates(result)

    def test_expected_value_should_not_exist_negative_feedback(
            self,
            mock_cursor,
            structure_test_class,
            assert_translates
    ):
        """Test negative feedback when the forbidden value is returned."""
        mock_cursor.fetchall.return_value = [(80,)]

        test = structure_test_class(
            name="users",
            arguments=["numeric_precision"],
            expected_value=80,
            should_exist=False,
            title="expected_value_should_not_exist_negative_feedback",
            points=10,
        )

        result = test.run(mock_cursor)

        assert result["is_success"] is False
        assert result["message"]["test_type"] == structure_test_class.test_type
        assert (
                result["message"]["test_key"]
                == "expected_value_should_not_exist_negative_feedback"
        )
        assert result["message"]["params"] == {
            structure_test_class.name_parameter: "users",
            "property": "numeric_precision",
            "expected_value": 80,
            "actual_value": 80,
        }

        assert_translates(result)

    # Column-level expected values (column_name given) use the column_expected_value_* keys
    @pytest.mark.parametrize(
        ("should_exist", "actual_value", "is_success", "test_key"),
        [
            (True, "YES", True, "column_expected_value_should_exist_positive_feedback"),
            (True, "NO", False, "column_expected_value_should_exist_negative_feedback"),
            (False, "NO", True, "column_expected_value_should_not_exist_positive_feedback"),
            (False, "YES", False, "column_expected_value_should_not_exist_negative_feedback"),
        ],
    )
    def test_column_expected_value_feedback(
            self,
            mock_cursor,
            structure_test_class,
            assert_translates,
            should_exist,
            actual_value,
            is_success,
            test_key
    ):
        """A column property (here is_nullable) is compared and the column is named in the feedback."""
        mock_cursor.fetchall.return_value = [(actual_value,)]

        test = structure_test_class(
            name="users",
            column_name="email",
            arguments=["is_nullable"],
            expected_value="YES",
            should_exist=should_exist,
            points=10,
        )

        result = test.run(mock_cursor)

        assert result["is_success"] is is_success
        assert result["message"]["test_type"] == structure_test_class.test_type
        assert result["message"]["test_key"] == test_key
        assert result["message"]["params"] == {
            structure_test_class.name_parameter: "users",
            "column_name": "email",
            "property": "is_nullable",
            "expected_value": "YES",
            "actual_value": actual_value,
        }

        assert_translates(result)

    def test_column_expected_value_no_rows_reports_none(
            self,
            mock_cursor,
            structure_test_class,
            assert_translates
    ):
        """A missing column gives actual_value None in the column feedback."""
        mock_cursor.fetchall.return_value = []

        test = structure_test_class(
            name="users",
            column_name="email",
            arguments=["is_nullable"],
            expected_value="YES",
            points=10,
        )

        result = test.run(mock_cursor)

        assert result["is_success"] is False
        assert result["message"]["test_key"] == "column_expected_value_should_exist_negative_feedback"
        assert result["message"]["params"]["actual_value"] is None

        assert_translates(result)

    def test_custom_feedback(
            self,
            mock_cursor,
            sample_table_result,
            structure_test_class
    ):
        """Test that custom feedback overrides default feedback."""
        mock_cursor.fetchall.return_value = sample_table_result

        test = structure_test_class(
            name="users",
            custom_feedback="Custom structure test message",
            title="custom_feedback",
            points=10,
        )

        result = test.run(mock_cursor)

        assert result["is_success"] is True
        assert result["message"]["test_key"] == "custom_feedback"
        assert "Custom structure test message" in result["message"]["params"]

    def test_unsupported_expected_type_raises_value_error(self):
        """Test that an unsupported expected type raises a clear error."""
        with pytest.raises(
                ValueError,
                match="Unsupported expected type: date",
        ):
            StructureTest(
                name="users",
                column_name="created_at",
                expected_type="date",
                points=10,
            )

    def test_expected_type_returns_existence_feedback_when_column_is_missing(
            self,
            mock_cursor,
            structure_test_class,
            assert_translates
    ):
        """Test that a missing column is reported before its data type is assessed."""
        mock_cursor.fetchall.return_value = []

        test = structure_test_class(
            name="users",
            column_name="missing_column",
            expected_type="integer",
            points=10,
        )

        result = test.run(mock_cursor)

        assert result["is_success"] is False
        assert result["message"]["test_key"] == (
            "column_should_exist_negative_feedback"
        )
        assert result["message"]["params"] == {
            structure_test_class.name_parameter: "users",
            "column_name": "missing_column",
        }

        assert_translates(result)

    def test_varchar_without_expected_length_positive_feedback(
            self,
            mock_cursor,
            structure_test_class,
            assert_translates
    ):
        """Test varchar type checking when no maximum length is required."""
        mock_cursor.fetchall.return_value = [
            ("character varying", 255)
        ]

        test = structure_test_class(
            name="users",
            column_name="name",
            expected_type="varchar",
            points=10,
        )

        result = test.run(mock_cursor)

        assert result["is_success"] is True
        assert result["message"]["test_key"] == (
            "expected_type_check_positive_feedback"
        )
        assert result["message"]["params"] == {
            structure_test_class.name_parameter: "users",
            "column_name": "name",
            "expected_type": "varchar",
        }

        assert_translates(result)

    def test_varchar_wrong_type_reports_type_instead_of_length(
            self,
            mock_cursor,
            structure_test_class,
            assert_translates
    ):
        """Test that a wrong varchar type is reported before checking its length."""
        mock_cursor.fetchall.return_value = [
            ("text", 255)
        ]

        test = structure_test_class(
            name="users",
            column_name="name",
            expected_type="varchar",
            expected_character_maximum_length=255,
            points=10,
        )

        result = test.run(mock_cursor)

        assert result["is_success"] is False
        assert result["message"]["test_key"] == (
            "expected_type_check_negative_feedback"
        )
        assert result["message"]["params"] == {
            structure_test_class.name_parameter: "users",
            "column_name": "name",
            "expected_type": "varchar",
            "actual_type": "text",
        }

        assert_translates(result)

    def test_integer_expected_but_numeric_type_returned(
            self,
            mock_cursor,
            structure_test_class,
            assert_translates
    ):
        """Test negative feedback when a numeric type is not an integer type."""
        mock_cursor.fetchall.return_value = [
            ("numeric", None)
        ]

        test = structure_test_class(
            name="users",
            column_name="score",
            expected_type="integer",
            points=10,
        )

        result = test.run(mock_cursor)

        assert result["is_success"] is False
        assert result["message"]["test_key"] == (
            "expected_type_check_negative_feedback"
        )
        assert result["message"]["params"]["actual_type"] == "numeric"

        assert_translates(result)

    def test_expected_type_requires_column_name(self):
        """Test that a data type cannot be checked without a column name."""
        with pytest.raises(
                ValueError,
                match="column",
        ):
            StructureTest(
                name="users",
                expected_type="integer",
            )

    def test_expected_value_requires_arguments(self):
        """Without arguments, expected_value would be compared against table_catalog."""
        with pytest.raises(ValueError, match='"expected_value" requires "arguments"'):
            StructureTest(
                name="users",
                column_name="id",
                expected_value=80,
            )

    def test_expected_value_with_single_argument_is_allowed(self):
        """Arguments can select any field, e.g. is_nullable."""
        test = StructureTest(
            name="users",
            column_name="email",
            arguments=["is_nullable"],
            expected_value="YES",
        )

        assert test.query.startswith("SELECT is_nullable FROM information_schema.columns")

    def test_expected_type_selects_type_fields(self):
        """Type checks select exactly the fields they read."""
        test = StructureTest(
            name="users",
            column_name="name",
            expected_type="varchar",
        )

        assert test.query == (
            "SELECT data_type, character_maximum_length "
            "FROM information_schema.columns "
            "WHERE table_name = 'users' "
            "AND column_name = 'name'"
        )

    def test_expected_type_ignores_arguments(self):
        """Arguments don't change which fields a type check reads."""
        test = StructureTest(
            name="users",
            column_name="name",
            arguments=["is_nullable", "column_default"],
            expected_type="varchar",
        )

        assert test.query.startswith(
            "SELECT data_type, character_maximum_length FROM information_schema.columns"
        )

    def test_column_name_must_be_string_or_list(self):
        """Test validation of the column_name parameter."""
        with pytest.raises(
                TypeError,
                match=r"column_name.*list or string",
        ):
            StructureTest(
                name="users",
                column_name=123,
            )

    @pytest.mark.parametrize(
        "unsupported_type",
        [
            "date",
            "datetime",
            "number",
            "",
        ],
    )
    def test_unsupported_expected_types_raise_value_error(
            self,
            unsupported_type,
    ):
        """Test multiple unsupported expected-type values."""
        with pytest.raises(
                ValueError,
                match="Unsupported expected type",
        ):
            StructureTest(
                name="users",
                column_name="created_at",
                expected_type=unsupported_type,
            )

    def test_builds_table_structure_query(self):
        """Test query generation without a column restriction."""
        test = StructureTest(name="users")

        assert test.query == (
            "SELECT * "
            "FROM information_schema.columns "
            "WHERE table_name = 'users'"
        )

    def test_builds_single_column_structure_query(self):
        """Test query generation for one column."""
        test = StructureTest(
            name="users",
            column_name="id",
        )

        assert test.query == (
            "SELECT * "
            "FROM information_schema.columns "
            "WHERE table_name = 'users' "
            "AND column_name = 'id'"
        )


    def test_builds_query_with_selected_information_schema_fields(self):
        """Test query generation with explicitly selected structure attributes."""
        test = StructureTest(
            name="users",
            column_name="id",
            arguments=["column_name", "data_type"],
        )

        assert test.query == (
            "SELECT column_name, data_type "
            "FROM information_schema.columns "
            "WHERE table_name = 'users' "
            "AND column_name = 'id'"
        )

    @pytest.mark.parametrize(
        ("actual_value", "expected_value"),
        [
            (0, 0),
            (False, False),
            ("", ""),
            ("integer", "integer"),
        ],
    )
    def test_expected_value_supports_falsy_and_string_values(
            self,
            mock_cursor,
            actual_value,
            expected_value,
            structure_test_class,
            assert_translates
    ):
        """Test expected-value comparisons with falsy and string values."""
        mock_cursor.fetchall.return_value = [(actual_value,)]

        test = structure_test_class(
            name="users",
            arguments=["column_default"],
            expected_value=expected_value,
            points=10,
        )

        result = test.run(mock_cursor)

        assert result["is_success"] is True
        assert result["message"]["test_key"] == (
            "expected_value_should_exist_positive_feedback"
        )
        assert result["message"]["params"] == {
            structure_test_class.name_parameter: "users",
            "property": "column_default",
            "expected_value": expected_value,
            "actual_value": actual_value,
        }

        assert_translates(result)

    def test_expected_value_compares_types_strictly(
            self,
            mock_cursor,
            structure_test_class,
            assert_translates
    ):
        """Test that a numeric value does not equal its string representation."""
        mock_cursor.fetchall.return_value = [("80",)]

        test = structure_test_class(
            name="users",
            arguments=["numeric_precision"],
            expected_value=80,
            points=10,
        )

        result = test.run(mock_cursor)

        assert result["is_success"] is False
        assert result["message"]["params"] == {
            structure_test_class.name_parameter: "users",
            "property": "numeric_precision",
            "expected_value": 80,
            "actual_value": "80",
        }

        assert_translates(result)

    def test_expected_value_only_assesses_first_returned_row(
            self,
            mock_cursor,
            structure_test_class,
            assert_translates
    ):
        """Document that expected-value assessment currently uses the first row."""
        mock_cursor.fetchall.return_value = [
            (80,),
            (100,),
        ]

        test = structure_test_class(
            name="users",
            arguments=["numeric_precision"],
            expected_value=80,
            points=10,
        )

        result = test.run(mock_cursor)

        assert result["is_success"] is True
        assert result["message"]["params"]["actual_value"] == 80

        assert_translates(result)

    # Multiple columns: one query fetches all column names, compared in Python
    def test_multiple_columns_exist_positive_feedback(
            self,
            mock_cursor,
            structure_test_class,
            assert_translates
    ):
        """All required columns exist."""
        mock_cursor.fetchall.side_effect = [[("id",), ("name",), ("email",)]]

        test = structure_test_class(
            name="users",
            column_name=["id", "name"],
            points=10,
        )

        result = test.run(mock_cursor)

        assert result["is_success"] is True
        assert result["message"]["test_key"] == "column_should_exist_positive_feedback"
        assert result["message"]["params"] == {
            structure_test_class.name_parameter: "users",
            "column_name": ["id", "name"],
        }
        assert mock_cursor.execute.call_count == 1

        assert_translates(result)

    def test_multiple_columns_negative_feedback_lists_only_missing(
            self,
            mock_cursor,
            structure_test_class,
            assert_translates
    ):
        """One required column is missing; only that column is reported."""
        mock_cursor.fetchall.side_effect = [[("id",), ("name",)]]

        test = structure_test_class(
            name="users",
            column_name=["id", "missing_column"],
            points=10,
        )

        result = test.run(mock_cursor)

        assert result["is_success"] is False
        assert result["message"]["test_key"] == "column_should_exist_negative_feedback"
        assert result["message"]["params"] == {
            structure_test_class.name_parameter: "users",
            "column_name": ["missing_column"],
        }

        assert_translates(result)

    def test_multiple_columns_should_not_exist_positive_feedback(
            self,
            mock_cursor,
            structure_test_class,
            assert_translates
    ):
        """None of the forbidden columns exist."""
        mock_cursor.fetchall.side_effect = [[("id",), ("name",)]]

        test = structure_test_class(
            name="users",
            column_name=["toimumiskoht", "asukoht"],
            should_exist=False,
            points=10,
        )

        result = test.run(mock_cursor)

        assert result["is_success"] is True
        assert result["message"]["test_key"] == "column_should_not_exist_positive_feedback"
        assert result["message"]["params"]["column_name"] == ["toimumiskoht", "asukoht"]

        assert_translates(result)

    def test_multiple_columns_should_not_exist_negative_feedback_lists_only_found(
            self,
            mock_cursor,
            structure_test_class,
            assert_translates
    ):
        """One forbidden column exists; only that column is reported."""
        mock_cursor.fetchall.side_effect = [[("id",), ("asukoht",)]]

        test = structure_test_class(
            name="users",
            column_name=["toimumiskoht", "asukoht"],
            should_exist=False,
            points=10,
        )

        result = test.run(mock_cursor)

        assert result["is_success"] is False
        assert result["message"]["test_key"] == "column_should_not_exist_negative_feedback"
        assert result["message"]["params"]["column_name"] == ["asukoht"]

        assert_translates(result)

    def test_multiple_columns_reports_missing_in_given_order(
            self,
            mock_cursor,
            structure_test_class
    ):
        """Missing columns are reported in the order the teacher listed them."""
        mock_cursor.fetchall.side_effect = [[("b",)]]

        test = structure_test_class(name="users", column_name=["c", "b", "a"], points=10)
        result = test.run(mock_cursor)

        assert result["message"]["params"]["column_name"] == ["c", "a"]

    def test_multiple_columns_query_uses_object_condition(
            self,
            mock_cursor,
            structure_test_class
    ):
        """The column lookup uses the class's object filter (views-only for views)."""
        mock_cursor.fetchall.side_effect = [[("id",)]]

        test = structure_test_class(name="users", column_name=["id"], points=10)
        test.run(mock_cursor)

        executed_query = mock_cursor.execute.call_args.args[0]
        assert test._object_condition("users") in executed_query

    @pytest.mark.parametrize(
        "extra",
        [{"expected_type": "integer"}, {"expected_value": 80}],
    )
    def test_column_list_rejects_type_and_value_checks(self, structure_test_class, extra):
        """Type and value checks require a single column."""
        with pytest.raises(ValueError, match="single"):
            structure_test_class(name="users", column_name=["id", "name"], **extra)

    def test_all_locales_have_same_structure_test_feedback_keys(self):
        translator = Translator()

        locales = list(translator.data.keys())
        reference_locale = "en"

        for test_type in ["table_structure_test", "view_structure_test", "query_structure_test"]:
            reference_keys = set(translator.data[reference_locale][test_type].keys())

            for locale in locales:
                locale_keys = set(translator.data[locale][test_type].keys())

                assert locale_keys == reference_keys, (
                    f"Locale '{locale}' has different feedback keys for '{test_type}'. "
                    f"Missing: {reference_keys - locale_keys}. "
                    f"Extra: {locale_keys - reference_keys}."
                )


class TestViewStructureTestQuery:
    """View-specific query building."""

    def test_view_query_is_restricted_to_views(self):
        test = ViewStructureTest(name="user_view")

        assert test.query == (
            "SELECT * "
            "FROM information_schema.columns "
            "WHERE table_name = 'user_view' "
            "AND EXISTS (SELECT 1 FROM information_schema.views where table_name = 'user_view')"
        )

    def test_view_column_query_is_restricted_to_views(self):
        test = ViewStructureTest(name="user_view", column_name="id")

        assert "EXISTS (SELECT 1 FROM information_schema.views" in test.query
        assert test.query.endswith("AND column_name = 'id'")

    def test_structure_test_does_not_support_elements(self):
        with pytest.raises(ValueError, match="does not support element checks"):
            StructureTest(name="users", elements=["JOIN"])


class TestElementFeedback:
    """Required and banned element checks (views, and queries after step 3).

    The definition is fetched with one query and elements are matched in Python
    (case-insensitive substring), so the mock returns the definition via fetchone.
    """

    DEFINITION = "SELECT u.name FROM users u JOIN orders o ON o.user_id = u.id WHERE o.total > 0"

    def _mock_definition(self, mock_cursor, definition):
        mock_cursor.fetchone.return_value = (definition,) if definition is not None else None

    def test_required_elements_positive_feedback(
            self,
            mock_cursor,
            element_test_class,
            assert_translates
    ):
        """All required elements are present."""
        self._mock_definition(mock_cursor, self.DEFINITION)

        test = element_test_class(name="user_view", elements=["JOIN", "WHERE"], points=10)
        result = test.run(mock_cursor)

        assert result["is_success"] is True
        assert result["message"]["test_type"] == element_test_class.test_type
        assert result["message"]["test_key"] == "required_elements_positive_feedback"
        assert result["message"]["params"] == {
            element_test_class.name_parameter: "user_view",
            "elements": ["JOIN", "WHERE"],
        }

        assert_translates(result)

    def test_required_elements_negative_feedback_lists_only_missing(
            self,
            mock_cursor,
            element_test_class,
            assert_translates
    ):
        """Only the missing required element is reported, in the given order."""
        self._mock_definition(mock_cursor, self.DEFINITION)

        test = element_test_class(name="user_view", elements=["GROUP BY", "JOIN", "LIMIT"], points=10)
        result = test.run(mock_cursor)

        assert result["is_success"] is False
        assert result["message"]["test_key"] == "required_elements_negative_feedback"
        assert result["message"]["params"]["elements"] == ["GROUP BY", "LIMIT"]

        assert_translates(result)

    def test_banned_elements_positive_feedback_when_absent(
            self,
            mock_cursor,
            element_test_class,
            assert_translates
    ):
        """No banned element is present."""
        self._mock_definition(mock_cursor, self.DEFINITION)

        test = element_test_class(
            name="user_view",
            elements=["UNION", "DISTINCT"],
            should_exist=False,
            points=10,
        )
        result = test.run(mock_cursor)

        assert result["is_success"] is True
        assert result["message"]["test_key"] == "banned_elements_positive_feedback"
        assert result["message"]["params"]["elements"] == ["UNION", "DISTINCT"]

        assert_translates(result)

    def test_banned_elements_negative_feedback_lists_only_found(
            self,
            mock_cursor,
            element_test_class,
            assert_translates
    ):
        """Only the banned element that was found is reported."""
        self._mock_definition(mock_cursor, self.DEFINITION)

        test = element_test_class(
            name="user_view",
            elements=["UNION", "JOIN"],
            should_exist=False,
            points=10,
        )
        result = test.run(mock_cursor)

        assert result["is_success"] is False
        assert result["message"]["test_key"] == "banned_elements_negative_feedback"
        assert result["message"]["params"]["elements"] == ["JOIN"]

        assert_translates(result)

    @pytest.mark.parametrize("should_exist", [True, False])
    def test_single_string_element_is_normalised_to_list(
            self,
            mock_cursor,
            element_test_class,
            should_exist,
            assert_translates
    ):
        """A single string element is handled like a one-item list."""
        self._mock_definition(mock_cursor, self.DEFINITION if should_exist else "SELECT 1")

        test = element_test_class(
            name="user_view",
            elements="JOIN",
            should_exist=should_exist,
            points=10,
        )
        result = test.run(mock_cursor)

        assert test.elements == ["JOIN"]
        assert result["is_success"] is True
        assert result["message"]["params"]["elements"] == ["JOIN"]

        assert_translates(result)

    def test_elements_use_one_query(self, mock_cursor, element_test_class):
        """The definition is fetched once, regardless of how many elements are checked."""
        self._mock_definition(mock_cursor, self.DEFINITION)

        test = element_test_class(name="user_view", elements=["JOIN", "WHERE", "ON", "FROM"], points=10)
        test.run(mock_cursor)

        assert mock_cursor.execute.call_count == 1
        query = mock_cursor.execute.call_args.args[0]
        assert "view_definition" in query
        assert "information_schema.views" in query
        assert f"table_name = '{test._element_target()}'" in query

    def test_element_matching_is_case_insensitive(self, mock_cursor, element_test_class):
        """'join' matches 'JOIN' in the definition, like ILIKE did."""
        self._mock_definition(mock_cursor, self.DEFINITION)

        test = element_test_class(name="user_view", elements=["join", "Where"], points=10)
        result = test.run(mock_cursor)

        assert result["is_success"] is True

    def test_element_matching_is_literal(self, mock_cursor, element_test_class):
        """'_' and '%' are matched literally (with ILIKE they were wildcards)."""
        self._mock_definition(mock_cursor, "SELECT userXid FROM users")

        test = element_test_class(name="user_view", elements=["user_id"], points=10)
        result = test.run(mock_cursor)

        assert result["is_success"] is False
        assert result["message"]["params"]["elements"] == ["user_id"]

    @pytest.mark.parametrize(
        ("should_exist", "is_success"),
        [(True, False), (False, True)],
    )
    def test_missing_view_or_definition(self, mock_cursor, element_test_class, should_exist, is_success):
        """No view (fetchone -> None) or a NULL definition: nothing is present."""
        for definition_row in (None, (None,)):
            mock_cursor.reset_mock()
            mock_cursor.fetchone.return_value = definition_row

            test = element_test_class(
                name="missing_view",
                elements=["JOIN"],
                should_exist=should_exist,
                points=10,
            )
            result = test.run(mock_cursor)

            assert result["is_success"] is is_success
