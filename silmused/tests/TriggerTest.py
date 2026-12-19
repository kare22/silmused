from silmused.tests.TestDefinition import TestDefinition
from silmused.utils import list_to_string


class TriggerTest(TestDefinition):
    def __init__(self, name, title=None, description=None, points=0, arguments=None,
                 custom_feedback=None, manipulation=None, action_timing=None, should_exist=True,
                 llm_check=False, debug=None, penalty_percent=0):

        query = f"SELECT {list_to_string(arguments)[1:-1] if arguments is not None else '*'} FROM information_schema.triggers WHERE trigger_name = '{name}'"
        if manipulation is not None:
            if isinstance(manipulation, str):
                query += f" AND event_manipulation = '{manipulation}'"
            elif isinstance(manipulation, list):
                for (index, arg) in enumerate(manipulation):
                    operator = 'AND (' if index == 0 else 'OR'
                    query += f" {operator} event_manipulation = '{arg}'"
                query += ")"
            else:
                raise AttributeError('Parameter arguments must be a list')

        if action_timing is not None:
            if isinstance(action_timing, str):
                query += f" AND action_timing = '{action_timing}'"
            else:
                raise AttributeError('Parameter action_timing must be a string')

        super().__init__(
            name=name,
            title=title,
            points=points,
            description=description,
            arguments=arguments,
            should_exist=should_exist,
            custom_feedback=custom_feedback,
            llm_check=llm_check,
            query=query,
            debug=debug,
            penalty_percent=penalty_percent
        )

        self.action_timing = action_timing
        self.manipulation = manipulation
        self.test_type = "trigger_test"

    def execute(self, cursor):

        if isinstance(self.arguments, list):
            self.query = self._check_separately_for_all_event_manipulations(cursor)

        cursor.execute(self.query)
        result = cursor.fetchall()

        self.debug_output(result)

        if self.should_exist:
            if self.manipulation is not None:
                return super().response(
                    len(result) > 0,
                    {"test_type": self.test_type,
                     "test_key": "trigger_should_exist_manipulation_positive_feedback",
                     "params": {"trigger_name": self.name, "manipulation": self.manipulation}},
                    {"test_type": self.test_type,
                     "test_key": "trigger_should_exist_manipulation_negative_feedback",
                     "params": {"trigger_name": self.name, "manipulation": self.manipulation}},
                )

            elif self.action_timing is not None:
                return super().response(
                    len(result) > 0,
                    {"test_type": self.test_type,
                     "test_key": "trigger_should_exist_action_timing_positive_feedback",
                     "params": {"trigger_name": self.name, "action_timing": self.action_timing}},
                    {"test_type": self.test_type,
                     "test_key": "trigger_should_exist_action_timing_negative_feedback",
                     "params": {"trigger_name": self.name, "action_timing": self.action_timing}},
                )
            else:
                return super().response(
                    len(result) > 0,
                    {"test_type": self.test_type,
                     "test_key": "trigger_should_exist_positive_feedback",
                     "params": {"trigger_name": self.name}},
                    {"test_type": self.test_type,
                     "test_key": "trigger_should_exist_negative_feedback",
                     "params": {"trigger_name": self.name}},
                )
        else:
            if self.manipulation is not None:
                return super().response(
                    len(result) == 0,
                    {"test_type": self.test_type,
                     "test_key": "trigger_should_not_exist_manipulation_positive_feedback",
                     "params": {"trigger_name": self.name, "manipulation": self.manipulation}},
                    {"test_type": self.test_type,
                     "test_key": "trigger_should_not_exist_manipulation_negative_feedback",
                     "params": {"trigger_name": self.name, "manipulation": self.manipulation}},
                )

            elif self.action_timing is not None:
                return super().response(
                    len(result) == 0,
                    {"test_type": self.test_type,
                     "test_key": "trigger_should_not_exist_action_timing_positive_feedback",
                     "params": {"trigger_name": self.name, "action_timing": self.action_timing}},
                    {"test_type": self.test_type,
                     "test_key": "trigger_should_not_exist_action_timing_negative_feedback",
                     "params": {"trigger_name": self.name, "action_timing": self.action_timing}},
                )
            else:
                return super().response(
                    len(result) == 0,
                    {"test_type": self.test_type,
                     "test_key": "trigger_should_not_exist_positive_feedback",
                     "params": {"trigger_name": self.name}},
                    {"test_type": self.test_type,
                     "test_key": "trigger_should_not_exist_negative_feedback",
                     "params": {"trigger_name": self.name}},
                )

    def _check_separately_for_all_event_manipulations(self, cursor):
        found = []
        for arg in self.manipulation:
            query = (f"SELECT trigger_name FROM information_schema.triggers WHERE trigger_name = '{self.name}' "
                     f"AND event_manipulation = '{arg}'")
            cursor.execute(query)
            result = cursor.fetchall()
            if len(result) > 0:
                found.append(arg)
        if len(found) == 0: return self.query
        query = f"SELECT trigger_name FROM information_schema.triggers WHERE trigger_name = '{self.name}'"
        self.manipulation = found
        for (index, c_name) in enumerate(self.manipulation):
            operator = 'AND (' if index == 0 else 'OR'
            query += f" {operator} event_manipulation = '{c_name}'"
        query += ")"
        return query

    debug_fields = TestDefinition.debug_fields + (
        'description', 'arguments', 'manipulation', 'action_timing', 'custom_feedback', 'llm_check',
        'should_exist',
    )
