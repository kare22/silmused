from silmused.tests.TestDefinition import TestDefinition
from silmused.utils import list_to_string


class ProcedureTest(TestDefinition):
    def __init__(self, name, arguments, title=None, description=None, expected_value=None,
                 expected_count=None, number_of_parameters=None, pre_query=None, after_query=None,
                 should_exist=True, elements=None, custom_feedback=None, llm_check=False,
                 debug=None, points=0, penalty_percent=0):
        query = f"CALL {name}({list_to_string(arguments)})"
        if after_query is None:
            raise Exception('Parameter "after_query" is required')

        if elements is not None:
            query = f"SELECT * FROM pg_proc WHERE proname = '{name}'"
            if isinstance(elements, str):
                query += f" AND prosrc ILIKE '%{elements}%'"
            elif isinstance(elements, list):
                for (index, arg) in enumerate(elements):
                    operator = 'AND (' if index == 0 else 'OR'
                    query += f" {operator} prosrc ILIKE '%{arg}%'"
                query += ")"
            else:
                raise AttributeError('Parameter elements must be list or string')

        super().__init__(
            name=name,
            title=title,
            points=points,
            arguments=arguments,
            description=description,
            expected_value=expected_value,
            expected_count=expected_count,
            pre_query=pre_query,
            query=query,
            after_query=after_query,
            custom_feedback=custom_feedback,
            llm_check=llm_check,
            debug=debug,
            penalty_percent=penalty_percent
        )

        self.number_of_parameters = number_of_parameters
        self.elements = elements
        self.should_exist = should_exist
        self.test_type = "procedure_test"

    def execute(self, cursor):

        # Check that procedure name exists
        test_procedure_exists_result = self.test_procedure_exists(cursor)
        if test_procedure_exists_result is not None:
            return test_procedure_exists_result

        # Check that type is correct
        test_procedure_type_result = self.test_procedure_type(cursor)
        if test_procedure_type_result is not None:
            return test_procedure_type_result

        # Check that procedure number of arguments is correct
        if self.number_of_parameters is not None:
            test_procedure_args_result = self.test_procedure_args(cursor)
            if test_procedure_args_result is not None:
                return test_procedure_args_result

        if self.pre_query is not None:
            cursor.execute(self.pre_query)

        # Check for required or banned elements
        if isinstance(self.elements, list):
            self.query = self._check_separately_for_all_elements(cursor)

        cursor.execute(self.query)
        if self.elements is None: cursor.execute(self.after_query)

        result = cursor.fetchall()

        self.debug_output(result)

        # Result assessment
        if self.elements is not None:
            if self.should_exist:
                return super().response(
                    len(result) > 0,
                    {"test_type": self.test_type,
                     "test_key": "procedure_required_elements_positive_feedback",
                     "params": {"required_elements": self.elements, "procedure_name": self.name}},
                    {"test_type": self.test_type,
                     "test_key": "procedure_required_elements_negative_feedback",
                     "params": {"required_elements": self.elements, "procedure_name": self.name}},
                )
            else:
                return super().response(
                    len(result) == 0,
                    {"test_type": self.test_type,
                     "test_key": "procedure_banned_elements_positive_feedback",
                     "params": {"required_elements": self.elements, "procedure_name": self.name}},
                    {"test_type": self.test_type,
                     "test_key": "procedure_banned_elements_negative_feedback",
                     "params": {"required_elements": self.elements, "procedure_name": self.name}},
                )
        elif self.expected_count is None:
            return super().response(
                len(result) > 0,
                {"test_type": self.test_type,
                 "test_key": "procedure_not_expected_result_count_positive_feedback",
                 "params": {"procedure_name": self.name, "procedure_arguments": list_to_string(self.arguments)}},
                {"test_type": self.test_type,
                 "test_key": "procedure_not_expected_result_count_negative_feedback",
                 "params": {"procedure_name": self.name, "procedure_arguments": list_to_string(self.arguments)}}
            )
        else:
            return super().response(
                len(result) == self.expected_count,
                {"test_type": self.test_type,
                 "test_key": "procedure_expected_result_count_positive_feedback",
                 "params": {"expected_count": self.expected_count, "procedure_name": self.name,
                            "procedure_arguments": list_to_string(self.arguments)}},
                {"test_type": self.test_type,
                 "test_key": "procedure_expected_result_count_negative_feedback",
                 "params": {"expected_count": self.expected_count, "procedure_name": self.name,
                            "procedure_arguments": list_to_string(self.arguments), "real_result": len(result)}}
            )

    def test_procedure_exists(self, cursor):
        query = f"SELECT * FROM pg_catalog.pg_proc WHERE proname='{self.name}'"
        cursor.execute(query)
        result = cursor.fetchall()
        self.logger.log_query(query, result=result)

        # Result assessment
        if len(result) <= 0:
            return super().response(
                False,
                {"test_type": self.test_type,
                 "test_key": "procedure_exists_positive_feedback",
                 "params": {"procedure_name": self.name}},
                {"test_type": self.test_type,
                 "test_key": "procedure_exists_negative_feedback",
                 "params": {"procedure_name": self.name}}
            )
        return None

    def test_procedure_type(self, cursor):
        query = f"SELECT routine_name FROM information_schema.routines WHERE routine_type = 'PROCEDURE' AND routine_name='{self.name}'"
        cursor.execute(query)
        result = cursor.fetchall()
        self.logger.log_query(query, result=result)

        # Result assessment
        if not len(result) > 0:
            return super().response(
                False,
                {"test_type": self.test_type,
                 "test_key": "procedure_type_positive_feedback",
                 "params": {"procedure_name": self.name}},
                {"test_type": self.test_type,
                 "test_key": "procedure_type_negative_feedback",
                 "params": {"procedure_name": self.name}}
            )
        return None

    def test_procedure_args(self, cursor):
        query = f"SELECT pronargs FROM pg_catalog.pg_proc WHERE proname='{self.name}'"
        cursor.execute(query)
        number_of_parameters_result = cursor.fetchall()[0][0]
        self.logger.log_query(query, number_of_parameters_result=number_of_parameters_result)

        # Result assessment
        if not number_of_parameters_result == self.number_of_parameters:
            return super().response(
                False,
                {"test_type": self.test_type,
                 "test_key": "procedure_parameters_exists_positive_feedback",
                 "params": {"procedure_name": self.name}},
                {"test_type": self.test_type,
                 "test_key": "procedure_parameters_exists_negative_feedback",
                 "params": {"number_of_parameters": self.number_of_parameters, "procedure_name": self.name, "real_result": number_of_parameters_result}}
            )
        return None

    def _check_separately_for_all_elements(self, cursor):
        found = []
        for element in self.elements:
            query = f"SELECT * FROM pg_proc WHERE proname = '{self.name}' AND prosrc ILIKE '%{element}%'"
            cursor.execute(query)
            result = cursor.fetchall()
            if self.should_exist and len(result) == 0:
                found.append(element)
            elif not self.should_exist and len(result) > 0:
                found.append(element)
        if len(found) == 0: return self.query
        query = f"SELECT * FROM pg_proc WHERE proname = '{self.name}'"
        self.elements = found
        for (index, arg) in enumerate(self.elements):
            operator = 'AND (' if index == 0 else 'OR'
            query += f" {operator} prosrc ILIKE '%{arg}%'"
        query += ")"
        return query

    debug_fields = (
        'name', 'arguments', 'description', 'expected_value', 'expected_count',
        'number_of_parameters', 'pre_query', 'after_query', 'should_exist', 'elements',
        'custom_feedback', 'llm_check', 'points', 'test_type',
    )
