from silmused.tests.TestDefinition import TestDefinition


class StructureTest(TestDefinition):
    test_type = "table_structure_test"
    name_parameter = "table_name"
    element_check_is_supported = False
    element_source = None

    TYPE_MAPPING = {
        "float": {"float", "double", "decimal"},
        "integer": {
            "tinyint",
            "smallint",
            "mediumint",
            "int",
            "bigint",
            "integer",
        },
        "text": {"text"},
        "boolean": {"boolean"},
    }

    def __init__(self, name, title=None, column_name=None, arguments=None, expected_value=None, expected_type=None,
                 expected_character_maximum_length=None, should_exist=True, elements=None,
                 description=None, custom_feedback=None, llm_check=False, debug=None, points=0):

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

        supported_types = {*self.TYPE_MAPPING, "varchar"}

        if expected_type is not None and expected_type not in supported_types:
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
        )

        self.column_name = column_name
        self.expected_type = expected_type
        self.expected_character_maximum_length = expected_character_maximum_length
        self.elements = elements

    def execute(self, cursor):
        if self.element_check_is_supported and self.elements is not None:
            problematic_elements = self._find_problematic_elements(cursor)

            if self.debug is not None:
                self.debug_output(problematic_elements)

            return self._assess_elements(problematic_elements)

        if isinstance(self.column_name, list):
            problematic_columns = self._find_problematic_columns(cursor)
            if self.debug is not None:
                self.debug_output(problematic_columns)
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

        actual_type = result[0][0]
        actual_character_maximum_length = result[0][1]

        if self.expected_type == "varchar":
            is_type_correct = actual_type == "character varying"
        else:
            is_type_correct = (
                    actual_type in self.TYPE_MAPPING[self.expected_type]
            )

        if not is_type_correct:
            return super().response(
                False,
                None,
                {
                    "test_type": self.test_type,
                    "test_key": "expected_type_check_negative_feedback",
                    "params": {
                        self.name_parameter: self.name,
                        "column_name": self.column_name,
                        "expected_type": self.expected_type,
                        "actual_type": actual_type,
                    },
                },
            )

        if (self.expected_type == "varchar"
                and self.expected_character_maximum_length is not None):
            is_length_correct = (
                    self.expected_character_maximum_length
                    == actual_character_maximum_length
            )

            return super().response(
                is_length_correct,
                {
                    "test_type": self.test_type,
                    "test_key": (
                        "expected_character_maximum_length_"
                        "type_check_positive_feedback"
                    ),
                    "params": {
                        self.name_parameter: self.name,
                        "column_name": self.column_name,
                        "expected_character_maximum_length":
                            self.expected_character_maximum_length,
                    },
                },
                {
                    "test_type": self.test_type,
                    "test_key": (
                        "expected_character_maximum_length_"
                        "type_check_negative_feedback"
                    ),
                    "params": {
                        self.name_parameter: self.name,
                        "column_name": self.column_name,
                        "expected_character_maximum_length":
                            self.expected_character_maximum_length,
                        "actual_character_maximum_length":
                            actual_character_maximum_length,
                    },
                },
            )

        return super().response(
            True,
            {
                "test_type": self.test_type,
                "test_key": "expected_type_check_positive_feedback",
                "params": {
                    self.name_parameter: self.name,
                    "column_name": self.column_name,
                    "expected_type": self.expected_type,
                },
            },
            None,
        )

    def _assess_expected_value(self, result):
        actual_value = result[0][0] if result else None
        assessment = actual_value == self.expected_value

        params = {
            "expected_value": self.expected_value,
            "actual_value": actual_value,
        }

        if self.should_exist:
            return super().response(
                assessment,
                {
                    "test_type": self.test_type,
                    "test_key": "expected_value_should_exist_positive_feedback",
                    "params": params,
                },
                {
                    "test_type": self.test_type,
                    "test_key": "expected_value_should_exist_negative_feedback",
                    "params": params,
                },
            )

        return super().response(
            not assessment,
            {
                "test_type": self.test_type,
                "test_key": "expected_value_should_not_exist_positive_feedback",
                "params": params,
            },
            {
                "test_type": self.test_type,
                "test_key": "expected_value_should_not_exist_negative_feedback",
                "params": params,
            },
        )

    def _assess_result_existence(self, result):
        has_value = bool(result)

        if self.should_exist:
            if self.column_name is None:
                return super().response(
                    len(result) > 0,
                    {
                        "test_type": self.test_type,
                        "test_key": "structure_should_exist_positive_feedback",
                        "params": {
                            self.name_parameter: self.name
                        }
                    },
                    {
                        "test_type": self.test_type,
                        "test_key": "structure_should_exist_negative_feedback",
                        "params": {
                            self.name_parameter: self.name
                        }
                    },
                )

            return super().response(
                has_value,
                {
                    "test_type": self.test_type,
                    "test_key": "column_should_exist_positive_feedback",
                    "params": {
                        self.name_parameter: self.name,
                        "column_name": self.column_name
                    }
                },
                {
                    "test_type": self.test_type,
                    "test_key": "column_should_exist_negative_feedback",
                    "params": {
                        self.name_parameter: self.name,
                        "column_name": self.column_name
                    }
                },
            )

        else:
            if self.column_name is None:
                return super().response(
                    len(result) == 0,
                    {
                        "test_type": self.test_type,
                        "test_key": "structure_should_not_exist_positive_feedback",
                        "params": {
                            self.name_parameter: self.name
                        }
                    },
                    {
                        "test_type": self.test_type,
                        "test_key": "structure_should_not_exist_negative_feedback",
                        "params": {
                            self.name_parameter: self.name
                        }
                    },
                )

            return super().response(
                not has_value,
                {
                    "test_type": self.test_type,
                    "test_key": "column_should_not_exist_positive_feedback",
                    "params": {
                        self.name_parameter: self.name,
                        "column_name": self.column_name
                    }
                },
                {
                    "test_type": self.test_type,
                    "test_key": "column_should_not_exist_negative_feedback",
                    "params": {
                        self.name_parameter: self.name,
                        "column_name": self.column_name
                    }
                },
            )

    def _assess_columns(self, problematic_columns):
        key = "column_should_exist" if self.should_exist else "column_should_not_exist"
        is_success = not problematic_columns
        params = {
            self.name_parameter: self.name,
            "column_name": self.column_name if is_success else problematic_columns,
        }
        return super().response(
            is_success,
            {"test_type": self.test_type, "test_key": f"{key}_positive_feedback", "params": params},
            {"test_type": self.test_type, "test_key": f"{key}_negative_feedback", "params": params},
        )

    def _object_condition(self, name):
        return f"table_name = '{name}'"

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

        if column_name is None:
            return query

        if isinstance(column_name, str):
            return query + f" AND column_name = '{column_name}'"

        if isinstance(column_name, list):
            conditions = " OR ".join(
                f"column_name = '{column}'"
                for column in column_name
            )
            return f"{query} AND ({conditions})"

        raise AttributeError(
            'Parameter "column_name" must be a list or string'
        )

    def _find_problematic_elements(self, cursor):
        raise NotImplementedError(f"{self.__class__.__name__} must implement _find_problematic_elements()")

    def _assess_elements(self, problematic_elements):
        raise NotImplementedError(f"{self.__class__.__name__} must implement _assess_elements()")

    def _find_problematic_columns(self, cursor):
        cursor.execute(
            "SELECT column_name FROM information_schema.columns "
            f"WHERE {self._object_condition(self.name)}"
        )
        actual_columns = {row[0] for row in cursor.fetchall()}

        if self.should_exist:
            return [c for c in self.column_name if c not in actual_columns]  # missing
        return [c for c in self.column_name if c in actual_columns]  # found but forbidden

    def debug_output(self, result):
        print('STRUCTURE TEST DEBUG: ')
        if self.debug in ['DEBUG', 'ALL']:
            if self.title is not None: print(f"Test title: {self.title}")
            print(f"query: {self.query}")
            print(f"result: {result}")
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
