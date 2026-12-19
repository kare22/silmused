import psycopg2
from psycopg2 import errors, sql

from silmused.tests.TestDefinition import TestDefinition


def _sql_text(value):
    """Quote text for the standalone SQL included in grading results."""
    return "E'" + value.replace("\\", "\\\\").replace("'", "''") + "'"


class ConstraintTest(TestDefinition):
    def __init__(self, name, title=None, column_name=None, constraint_name=None, constraint_type=None,
                 description=None,
                 should_exist=True, custom_feedback=None, llm_check=False, debug=None, points=0,
                 penalty_percent=0, *, arguments=None, valid_row=None, invalid_row=None):

        if column_name is not None and not isinstance(column_name, (str, list)):
            raise AttributeError('Parameter column_name must be list or string')

        projection = ", ".join(arguments) if arguments else "*"
        self.valid_row = valid_row
        self.invalid_row = invalid_row
        if valid_row is not None or invalid_row is not None:
            if not should_exist or constraint_type != "CHECK" or not constraint_name:
                raise ValueError("Row examples require a named CHECK with should_exist=True")
            for row in (valid_row, invalid_row):
                if not isinstance(row, dict) or not row or not all(isinstance(key, str) for key in row):
                    raise ValueError("Supply both valid_row and invalid_row as nonempty column-to-value dictionaries")
            projection = "table_schema, " + projection
        constraint_columns = f"""WITH constraint_columns AS (
                SELECT tc.*, usage.column_name, usage.ordinal_position,
                       usage.position_in_unique_constraint,
                       array_agg(usage.column_name::text) OVER (PARTITION BY c.oid) AS local_columns
                FROM information_schema.table_constraints AS tc
                JOIN pg_catalog.pg_namespace AS ns ON ns.nspname = tc.table_schema
                JOIN pg_catalog.pg_class AS t ON t.relnamespace = ns.oid AND t.relname = tc.table_name
                JOIN pg_catalog.pg_constraint AS c ON c.conrelid = t.oid AND c.conname = tc.constraint_name
                LEFT JOIN LATERAL (
                    SELECT ku.column_name, ku.ordinal_position, ku.position_in_unique_constraint
                    FROM information_schema.key_column_usage AS ku
                    WHERE tc.constraint_type <> 'CHECK'
                      AND ku.constraint_schema = tc.constraint_schema AND ku.constraint_name = tc.constraint_name
                      AND ku.table_schema = tc.table_schema AND ku.table_name = tc.table_name
                    UNION ALL
                    SELECT cu.column_name, NULL, NULL
                    FROM information_schema.constraint_column_usage AS cu
                    WHERE tc.constraint_type = 'CHECK'
                      AND cu.constraint_schema = tc.constraint_schema AND cu.constraint_name = tc.constraint_name
                      AND cu.table_schema = tc.table_schema AND cu.table_name = tc.table_name
                      -- An incoming FK with the same name can also report columns on this table.
                      AND EXISTS (
                          SELECT 1 FROM pg_catalog.pg_attribute AS a
                          WHERE a.attrelid = c.conrelid AND a.attnum = ANY(c.conkey)
                            AND a.attname = cu.column_name
                      )
                ) AS usage ON true
                WHERE tc.table_name = {_sql_text(name)} AND pg_catalog.pg_table_is_visible(t.oid)"""
        if constraint_name is not None:
            constraint_columns += f" AND tc.constraint_name = {_sql_text(constraint_name)}"
        if constraint_type == "CHECK":
            # The information schema also labels NOT NULL constraints as CHECK.
            constraint_columns += " AND c.contype = 'c'"
        elif constraint_type is not None:
            constraint_columns += f" AND tc.constraint_type = {_sql_text(constraint_type)}"
        constraint_columns += "\n)"

        self._column_feedback_query = constraint_columns + """
            SELECT DISTINCT column_name FROM constraint_columns
            WHERE column_name IS NOT NULL ORDER BY column_name"""
        query = constraint_columns + f" SELECT {projection} FROM constraint_columns"
        if column_name is not None:
            columns = [column_name] if isinstance(column_name, str) else column_name
            requested = ", ".join(_sql_text(column) for column in columns)
            query += f" WHERE ARRAY[{requested}]::text[] <@ local_columns"

        super().__init__(
            name=name,
            column_name=column_name,
            title=title,
            points=points,
            arguments=arguments,
            description=description,
            query=query,
            should_exist=should_exist,
            custom_feedback=custom_feedback,
            llm_check=llm_check,
            debug=debug,
            penalty_percent=penalty_percent
        )

        # types we have, primary key, foreign key, unique, check
        # information_schema.key_column_usage - primary key, foreign key, unique
        # information_schema.constraint_column_usage - primary key, foreign key, unique, check ( not null nõuded on ka siin )

        self.constraint_name = constraint_name
        self.constraint_type = constraint_type
        self.test_type = "constraint_test"

    def _custom_feedback_message(self):
        return self._feedback("custom_feedback", {"message": self.custom_feedback})

    def execute(self, cursor):
        cursor.execute(self.query)
        result = cursor.fetchall()
        if self.debug is not None:
            self.debug_output(result)

        if self.should_exist and not result and isinstance(self.column_name, list):
            column_feedback = self.check_columns(cursor)
            if column_feedback is not None:
                return column_feedback

        if result and self.valid_row is not None:
            return self._assess_check_enforcement(cursor, result[0][0])
        return self._assess_result_existence(result)

    def _assess_check_enforcement(self, cursor, schema):
        params = {"table_name": self.name, "constraint_name": self.constraint_name}
        inserted, _ = self._try_insert(cursor, schema, self.valid_row)
        if not inserted:
            return self.response(False, None, self._feedback("check_valid_row_rejected", params))

        inserted, error = self._try_insert(cursor, schema, self.invalid_row)
        if inserted:
            return self.response(False, None, self._feedback("check_invalid_row_accepted", params))
        if isinstance(error, errors.CheckViolation):
            diag = error.diag
            if (diag.schema_name, diag.table_name, diag.constraint_name) == (schema, self.name, self.constraint_name):
                return self.response(True, self._feedback("check_enforcement_positive_feedback", params))
        return self.response(False, None, self._feedback("check_invalid_row_wrong_error", params))

    def _try_insert(self, cursor, schema, row):
        statement = sql.SQL("INSERT INTO {} ({}) VALUES ({})").format(
            sql.Identifier(schema, self.name),
            sql.SQL(", ").join(map(sql.Identifier, row)),
            sql.SQL(", ").join(sql.Placeholder() for _ in row),
        )
        cursor.execute("SAVEPOINT constraint_test_row")
        try:
            cursor.execute(statement, tuple(row.values()))
            return cursor.rowcount == 1, None
        except psycopg2.Error as error:
            return False, error
        finally:
            cursor.execute("ROLLBACK TO SAVEPOINT constraint_test_row")
            cursor.execute("RELEASE SAVEPOINT constraint_test_row")

    def _assess_result_existence(self, result):
        if self.column_name is None:
            if self.should_exist:
                return self._assess_required_table_constraint(bool(result))
            return self._assess_forbidden_table_constraint(not result)

        if self.should_exist:
            return self._assess_required_column_constraint(bool(result))
        return self._assess_forbidden_column_constraint(not result)

    def _assess_required_table_constraint(self, success):
        if self.constraint_name is not None and self.constraint_type is not None:
            params = {"constraint_name": self.constraint_name, "constraint_type": self.constraint_type, "table_name": self.name}
            return self.response(
                success,
                self._feedback("table_constraint_name_and_type_should_exist_positive_feedback", params),
                self._feedback("table_constraint_name_and_type_should_exist_negative_feedback", params),
            )
        if self.constraint_name is not None:
            params = {"constraint_name": self.constraint_name, "table_name": self.name}
            return self.response(
                success,
                self._feedback("table_constraint_name_should_exist_positive_feedback", params),
                self._feedback("table_constraint_name_should_exist_negative_feedback", params),
            )
        if self.constraint_type is not None:
            params = {"constraint_type": self.constraint_type, "table_name": self.name}
            return self.response(
                success,
                self._feedback("table_constraint_type_should_exist_positive_feedback", params),
                self._feedback("table_constraint_type_should_exist_negative_feedback", params),
            )
        params = {"table_name": self.name}
        return self.response(
            success,
            self._feedback("table_constraint_should_exist_positive_feedback", params),
            self._feedback("table_constraint_should_exist_negative_feedback", params),
        )

    def _assess_forbidden_table_constraint(self, success):
        if self.constraint_name is not None and self.constraint_type is not None:
            params = {"constraint_name": self.constraint_name, "constraint_type": self.constraint_type, "table_name": self.name}
            return self.response(
                success,
                self._feedback("table_constraint_name_and_type_should_not_exist_positive_feedback", params),
                self._feedback("table_constraint_name_and_type_should_not_exist_negative_feedback", params),
            )
        if self.constraint_name is not None:
            params = {"constraint_name": self.constraint_name, "table_name": self.name}
            return self.response(
                success,
                self._feedback("table_constraint_name_should_not_exist_positive_feedback", params),
                self._feedback("table_constraint_name_should_not_exist_negative_feedback", params),
            )
        if self.constraint_type is not None:
            params = {"constraint_type": self.constraint_type, "table_name": self.name}
            return self.response(
                success,
                self._feedback("table_constraint_type_should_not_exist_positive_feedback", params),
                self._feedback("table_constraint_type_should_not_exist_negative_feedback", params),
            )
        params = {"table_name": self.name}
        return self.response(
            success,
            self._feedback("table_constraint_should_not_exist_positive_feedback", params),
            self._feedback("table_constraint_should_not_exist_negative_feedback", params),
        )

    def _assess_required_column_constraint(self, success):
        if self.constraint_name is not None and self.constraint_type is not None:
            params = {"table_name": self.name, "column_name": self.column_name, "constraint_name": self.constraint_name, "constraint_type": self.constraint_type}
            return self.response(
                success,
                self._feedback("table_column_constraint_name_and_type_should_exist_positive_feedback", params),
                self._feedback("table_column_constraint_name_and_type_should_exist_negative_feedback", params),
            )
        if self.constraint_name is not None:
            params = {"table_name": self.name, "column_name": self.column_name, "constraint_name": self.constraint_name}
            return self.response(
                success,
                self._feedback("table_column_constraint_name_should_exist_positive_feedback", params),
                self._feedback("table_column_constraint_name_should_exist_negative_feedback", params),
            )
        if self.constraint_type is not None:
            params = {"table_name": self.name, "column_name": self.column_name, "constraint_type": self.constraint_type}
            return self.response(
                success,
                self._feedback("table_column_constraint_type_should_exist_positive_feedback", params),
                self._feedback("table_column_constraint_type_should_exist_negative_feedback", params),
            )
        params = {"table_name": self.name, "column_name": self.column_name}
        return self.response(
            success,
            self._feedback("table_column_constraint_should_exist_positive_feedback", params),
            self._feedback("table_column_constraint_should_exist_negative_feedback", params),
        )

    def _assess_forbidden_column_constraint(self, success):
        if self.constraint_name is not None and self.constraint_type is not None:
            params = {"table_name": self.name, "column_name": self.column_name, "constraint_name": self.constraint_name, "constraint_type": self.constraint_type}
            return self.response(
                success,
                self._feedback("table_column_constraint_name_and_type_should_not_exist_positive_feedback", params),
                self._feedback("table_column_constraint_name_and_type_should_not_exist_negative_feedback", params),
            )
        if self.constraint_name is not None:
            params = {"table_name": self.name, "column_name": self.column_name, "constraint_name": self.constraint_name}
            return self.response(
                success,
                self._feedback("table_column_constraint_name_should_not_exist_positive_feedback", params),
                self._feedback("table_column_constraint_name_should_not_exist_negative_feedback", params),
            )
        if self.constraint_type is not None:
            params = {"table_name": self.name, "column_name": self.column_name, "constraint_type": self.constraint_type}
            return self.response(
                success,
                self._feedback("table_column_constraint_type_should_not_exist_positive_feedback", params),
                self._feedback("table_column_constraint_type_should_not_exist_negative_feedback", params),
            )
        params = {"table_name": self.name, "column_name": self.column_name}
        return self.response(
            success,
            self._feedback("table_column_constraint_should_not_exist_positive_feedback", params),
            self._feedback("table_column_constraint_should_not_exist_negative_feedback", params),
        )

    def check_columns(self, cursor):
        if self.column_name is None or self.constraint_type == 'CHECK':
            return None

        cursor.execute(self._column_feedback_query)
        columns = [row[0] for row in cursor.fetchall()]

        if isinstance(self.column_name, str) and self.column_name in columns:
            return None
        elif isinstance(self.column_name, list):
            is_correct = True
            for column_name in self.column_name:
                if not column_name in columns:
                    is_correct = False
                    break
            if is_correct:
                return None
        if self.constraint_name is None:
            feedback = self._feedback("multi_column_name_negative_feedback", {"table_name": self.name, "column_name": self.column_name, "found_columns": columns})
        elif columns:
            feedback = self._feedback(
                "multi_column_constraint_name_negative_feedback", {"table_name": self.name, "constraint_name": self.constraint_name, "column_name": self.column_name, "found_columns": columns}
            )
        else:
            feedback = self._feedback(
                "multi_column_constraint_name_column_not_found_negative_feedback", {"table_name": self.name, "constraint_name": self.constraint_name, "column_name": self.column_name}
            )
        return self.response(False, None, feedback)

    def debug_output(self, result):
        print('CONSTRAINT TEST DEBUG: ')
        if self.debug == 'DEBUG':
            if self.title is not None: print(f"Test title: {self.title}")
            print(f"query: {self.query}")
            print(f"result: {result}")
        if self.debug == 'ALL':
            if self.name is not None: print(f"name: {self.name}")
            if self.column_name is not None: print(f"column_name: {self.column_name}")
            if self.arguments is not None: print(f"arguments: {self.arguments}")
            if self.constraint_name is not None: print(f"constraint_name: {self.constraint_name}")
            if self.constraint_type is not None: print(f"constraint_type: {self.constraint_type}")
            if self.description is not None: print(f"description: {self.description}")
            if self.should_exist is not None: print(f"should_exist: {self.should_exist}")
            if self.custom_feedback is not None: print(f"custom_feedback: {self.custom_feedback}")
            if self.llm_check is not None: print(f"llm_check: {self.llm_check}")
            if self.points is not None: print(f"points: {self.points}")
            if self.test_type is not None: print(f"test_type: {self.test_type}")
        if self.debug not in ['DEBUG', 'ALL']:
            print(f"Warning! {self.debug} is not valid debug level, choose 'DEBUG' or 'ALL'")
