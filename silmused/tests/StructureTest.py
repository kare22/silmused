from silmused.tests.TestDefinition import TestDefinition


class StructureTest(TestDefinition):
    test_type = "table_structure_test"
    name_parameter = "table_name"
    element_check_is_supported = False
    element_source = None

    TYPE_MAPPING = {
        "float": {"float", "double precision", "real", "numeric"},
        "integer": {
            "smallint",
            "bigint",
            "integer",
        },
        "text": {"text"},
        "boolean": {"boolean"},
        "varchar": {"character varying"},
    }

    def __init__(self, name, title=None, column_name=None, arguments=None, expected_value=None, expected_type=None,
                 expected_character_maximum_length=None, should_exist=True, elements=None,
                 description=None, custom_feedback=None, llm_check=False, debug=None, points=0, penalty_percent=0):

        if elements is not None and not self.element_check_is_supported:
            raise ValueError(f"{self.__class__.__name__} does not support element checks")

        if isinstance(elements, str):
            elements = [elements]

        if column_name is None and expected_type is not None:
            raise ValueError('Parameter "expected_type" requires "column_name" to be set')

        if isinstance(column_name, list) and (expected_type is not None or expected_value is not None):
            raise ValueError('Parameters "expected_type" and "expected_value" require a single "column_name"')

        if expected_value is not None and arguments is None:
            raise ValueError('Parameter "expected_value" requires "arguments" to select the field to compare')

        if expected_type is not None and expected_type not in self.TYPE_MAPPING:
            raise ValueError(f"Unsupported expected type: {expected_type}")

        query = self._build_query(name, arguments, column_name, expected_type)

        super().__init__(
            name=name,
            title=title,
            points=points,
            arguments=arguments,
            description=description,
            expected_value=expected_value,
            query=query,
            should_exist=should_exist,
            custom_feedback=custom_feedback,
            llm_check=llm_check,
            debug=debug,
            penalty_percent=penalty_percent
        )

        self.column_name = column_name
        self.expected_type = expected_type
        self.expected_character_maximum_length = expected_character_maximum_length
        self.elements = elements

    def execute(self, cursor):
        if self.element_check_is_supported and self.elements is not None:
            problematic_elements = self._find_problematic_elements(cursor)

            if self.debug is not None:
                self.debug_output(problematic_elements, label="problematic elements")

            return self._assess_elements(problematic_elements)

        if isinstance(self.column_name, list):
            problematic_columns = self._find_problematic_columns(cursor)
            if self.debug is not None:
                self.debug_output(problematic_columns, label="problematic columns")
            return self._assess_columns(problematic_columns)

        cursor.execute(self.query)
        result = cursor.fetchall()

        if self.debug is not None:
            self.debug_output(result)

        # Result Assessment
        if self.expected_value is None and self.expected_type is None:
            return self._assess_result_existence(result)

        if self.expected_type is not None:
            return self._assess_expected_column_type(result)

        return self._assess_expected_value(result)

    def _assess_expected_column_type(self, result):
        if not result:
            return self._assess_result_existence(result)

        actual_type, actual_length = result[0]
        params = {self.name_parameter: self.name, "column_name": self.column_name}
        type_params = {**params, "expected_type": self.expected_type}
        if actual_type not in self.TYPE_MAPPING[self.expected_type]:
            return super().response(
                False,
                None,
                self._feedback("expected_type_check_negative_feedback",
                               {**type_params, "actual_type": actual_type}),
            )

        if self.expected_type == "varchar" and self.expected_character_maximum_length is not None:
            length_params = {**params, "expected_character_maximum_length": self.expected_character_maximum_length}
            return super().response(
                actual_length == self.expected_character_maximum_length,
                self._feedback("expected_character_maximum_length_type_check_positive_feedback",
                               length_params),
                self._feedback("expected_character_maximum_length_type_check_negative_feedback",
                               {**length_params, "actual_character_maximum_length": actual_length}),
            )
        return super().response(
            True,
            self._feedback("expected_type_check_positive_feedback", type_params),
        )

    def _assess_expected_value(self, result):
        actual_value = result[0][0] if result else None
        is_match = actual_value == self.expected_value
        is_success = is_match if self.should_exist else not is_match

        params = {
            self.name_parameter: self.name,
            "property": self.arguments[0],
            "expected_value": self.expected_value,
            "actual_value": actual_value,
        }

        if self.column_name is None:
            if self.should_exist:
                return super().response(
                    is_success,
                    self._feedback("expected_value_should_exist_positive_feedback", params),
                    self._feedback("expected_value_should_exist_negative_feedback", params),
                )
            return super().response(
                is_success,
                self._feedback("expected_value_should_not_exist_positive_feedback", params),
                self._feedback("expected_value_should_not_exist_negative_feedback", params),
            )

        params["column_name"] = self.column_name
        if self.should_exist:
            return super().response(
                is_success,
                self._feedback("column_expected_value_should_exist_positive_feedback", params),
                self._feedback("column_expected_value_should_exist_negative_feedback", params),
            )
        return super().response(
            is_success,
            self._feedback("column_expected_value_should_not_exist_positive_feedback", params),
            self._feedback("column_expected_value_should_not_exist_negative_feedback", params),
        )

    def _assess_result_existence(self, result):
        has_value = bool(result)
        is_success = has_value if self.should_exist else not has_value

        if self.column_name is None:
            params = {self.name_parameter: self.name}
            if self.should_exist:
                return super().response(
                    is_success,
                    self._feedback("structure_should_exist_positive_feedback", params),
                    self._feedback("structure_should_exist_negative_feedback", params),
                )
            return super().response(
                is_success,
                self._feedback("structure_should_not_exist_positive_feedback", params),
                self._feedback("structure_should_not_exist_negative_feedback", params),
            )

        else:
            params = {self.name_parameter: self.name, "column_name": self.column_name}
            if self.should_exist:
                return super().response(
                    is_success,
                    self._feedback("column_should_exist_positive_feedback", params),
                    self._feedback("column_should_exist_negative_feedback", params),
                )
            return super().response(
                is_success,
                self._feedback("column_should_not_exist_positive_feedback", params),
                self._feedback("column_should_not_exist_negative_feedback", params),
            )

    def _assess_columns(self, problematic_columns):
        is_success = not problematic_columns
        params = {
            self.name_parameter: self.name,
            "column_name": self.column_name if is_success else problematic_columns,
        }
        if self.should_exist:
            return super().response(
                is_success,
                self._feedback("column_should_exist_positive_feedback", params),
                self._feedback("column_should_exist_negative_feedback", params),
            )
        return super().response(
            is_success,
            self._feedback("column_should_not_exist_positive_feedback", params),
            self._feedback("column_should_not_exist_negative_feedback", params),
        )

    def _object_condition(self, name):
        return f"table_name = '{name}'"

    def _assess_elements(self, problematic_elements):
        is_success = not problematic_elements
        params = {
            self.name_parameter: self.name,
            "elements": self.elements if is_success else problematic_elements,
        }
        if self.should_exist:
            return super().response(
                is_success,
                self._feedback("required_elements_positive_feedback", params),
                self._feedback("required_elements_negative_feedback", params),
            )
        return super().response(
            is_success,
            self._feedback("banned_elements_positive_feedback", params),
            self._feedback("banned_elements_negative_feedback", params),
        )

    def _element_target(self):
        return self.name

    def _find_problematic(self, items, is_present):
        """Items whose presence doesn't match should_exist."""
        return [item for item in items if is_present(item) != self.should_exist]

    def _find_problematic_columns(self, cursor):
        cursor.execute(
            "SELECT column_name FROM information_schema.columns "
            f"WHERE {self._object_condition(self.name)}"
        )
        actual_columns = {row[0] for row in cursor.fetchall()}
        return self._find_problematic(self.column_name, lambda column: column in actual_columns)

    def _find_problematic_elements(self, cursor):
        source, definition_column = self.element_source
        cursor.execute(f"SELECT {definition_column} FROM {source} WHERE table_name = '{self._element_target()}'")
        row = cursor.fetchone()
        definition = (row[0] or "").lower() if row else ""
        return self._find_problematic(self.elements, lambda element: element.lower() in definition)

    def _build_query(self, name, arguments, column_name, expected_type):
        if expected_type is not None:
            selected_columns = "data_type, character_maximum_length"
        else:
            selected_columns = ", ".join(arguments) if arguments else "*"

        query = (
            f"SELECT {selected_columns} "
            f"FROM information_schema.columns "
            f"WHERE {self._object_condition(name)}"
        )

        if column_name is None or isinstance(column_name, list):
            return query
        if isinstance(column_name, str):
            return query + f" AND column_name = '{column_name}'"
        raise TypeError(
            'Parameter "column_name" must be a list or string'
        )

    def debug_output(self, result, label="result"):
        print(f"{self.test_type.replace('_', ' ').upper()} DEBUG:")
        if self.debug in ['DEBUG', 'ALL']:
            if self.title is not None: print(f"Test title: {self.title}")
            if label == "result":
                print(f"query: {self.query}")
            print(f"{label}: {result}")
        if self.debug == 'ALL':
            if self.name is not None: print(f"name: {self.name}")
            if self.arguments is not None: print(f"arguments: {self.arguments}")
            if self.column_name is not None: print(f"column_name: {self.column_name}")
            if self.description is not None: print(f"description: {self.description}")
            if self.expected_value is not None: print(f"expected_value: {self.expected_value}")
            if self.expected_type is not None: print(f"expected_type: {self.expected_type}")
            if self.expected_character_maximum_length is not None: print(
                f"expected_character_maximum_length: {self.expected_character_maximum_length}")
            if self.should_exist is not None: print(f"should_exist: {self.should_exist}")
            if self.elements is not None: print(f"elements: {self.elements}")
            if self.custom_feedback is not None: print(f"custom_feedback: {self.custom_feedback}")
            if self.llm_check is not None: print(f"llm_check: {self.llm_check}")
            if self.points is not None: print(f"points: {self.points}")
            if self.test_type is not None: print(f"test_type: {self.test_type}")
        if self.debug not in ['DEBUG', 'ALL']:
            print(f"Warning! {self.debug} is not valid debug level, choose 'DEBUG' or 'ALL'")
