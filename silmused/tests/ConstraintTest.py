from silmused.tests.TestDefinition import TestDefinition
from silmused.utils import list_to_string


#  if constraint_name is not None:
#             query += f" AND constraint_name = '{constraint_name}'"
#         if constraint_type is not None:
#             query += f" AND constraint_type = '{constraint_type}'"
class ConstraintTest(TestDefinition):
    def __init__(self, name, title=None, column_name=None, arguments=None, constraint_name=None, constraint_type=None,
                 description=None,
                 should_exist=True, custom_feedback=None, llm_check=False, debug=None, points=0):

        # if column_name is None and constraint_type is not None:
        #    raise Exception('Parameter "column_name" must be set if "constraint_type" exists')

        query = f"SELECT {list_to_string(arguments)[1:-1] if arguments is not None else '*'} FROM information_schema.key_column_usage WHERE table_name = '{name}'"

        if column_name is not None:
            if isinstance(column_name, str):
                query += f" AND column_name = '{column_name}'"
            elif isinstance(column_name, list):
                for (index, c_name) in enumerate(column_name):
                    operator = 'AND (' if index == 0 else 'OR'
                    query += f" {operator} column_name = '{c_name}'"
                query += ")"
            else:
                raise AttributeError('Parameter column_name must be list or string')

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
            debug=debug
        )

        # types we have, primary key, foreign key, unique, check
        # information_schema.key_column_usage - primary key, foreign key, unique
        # information_schema.constraint_column_usage - primary key, foreign key, unique, check ( not null nõuded on ka siin )

        self.constraint_name = constraint_name
        self.constraint_type = constraint_type
        self.test_type = "constraint_test"

    def execute(self, cursor):
        if isinstance(self.column_name, list):
            self.query = self._check_separately_for_all_columns(cursor)

        check_columns_result = self.check_columns(cursor)
        if check_columns_result is not None:
            return check_columns_result
        cursor.execute(self.query)
        result = cursor.fetchall()
        if self.debug is not None: self.debug_output(result)

        # Result assessment
        if self.should_exist:
            if self.column_name is None and self.constraint_name is None and self.constraint_type is None:
                return super().response(
                    len(result) > 0,
                    {"test_type": self.test_type,
                     "test_key": "table_constraint_should_exist_positive_feedback",
                     "params": [self.name]},
                    {"test_type": self.test_type,
                     "test_key": "table_constraint_should_exist_negative_feedback",
                     "params": [self.name]},
                )

            elif self.column_name is not None and self.constraint_name is None and self.constraint_type is None:
                return super().response(
                    len(result) > 0,
                    {"test_type": self.test_type,
                     "test_key": "table_column_constraint_should_exist_positive_feedback",
                     "params": [self.name, self.column_name]},
                    {"test_type": self.test_type,
                     "test_key": "table_column_constraint_should_exist_negative_feedback",
                     "params": [self.name, self.column_name]},
                )
            elif self.column_name is not None and self.constraint_name is not None and self.constraint_type is None:
                return super().response(
                    len(result) > 0,
                    {"test_type": self.test_type,
                     "test_key": "table_column_constraint_name_should_exist_positive_feedback",
                     "params": [self.name, self.column_name, self.constraint_name]},
                    {"test_type": self.test_type,
                     "test_key": "table_column_constraint_name_should_exist_negative_feedback",
                     "params": [self.name, self.column_name, self.constraint_name]},
                )
            elif self.column_name is not None and self.constraint_type is not None:
                if self.constraint_name is None:
                    return super().response(
                        len(result) > 0,
                        {"test_type": self.test_type,
                         "test_key": "table_column_constraint_type_should_exist_positive_feedback",
                         "params": [self.name, self.column_name, self.constraint_type]},
                        {"test_type": self.test_type,
                         "test_key": "table_column_constraint_type_should_exist_negative_feedback",
                         "params": [self.name, self.column_name, self.constraint_type]},
                    )
                else:
                    return super().response(
                        len(result) > 0,
                        {"test_type": self.test_type,
                         "test_key": "table_column_constraint_name_and_type_should_exist_positive_feedback",
                         "params": [self.name, self.column_name, self.constraint_name, self.constraint_type]},
                        {"test_type": self.test_type,
                         "test_key": "table_column_constraint_name_and_type_should_exist_negative_feedback",
                         "params": [self.name, self.column_name, self.constraint_name, self.constraint_type]},
                    )
            else:
                if self.constraint_name is not None and self.constraint_type is None:
                    return super().response(
                        len(result) > 0,
                        {"test_type": self.test_type,
                         "test_key": "table_constraint_name_should_exist_positive_feedback",
                         "params": [self.constraint_name, self.name]},
                        {"test_type": self.test_type,
                         "test_key": "table_constraint_name_should_exist_negative_feedback",
                         "params": [self.constraint_name, self.name]},
                    )
                elif self.constraint_name is None and self.constraint_type is not None:
                    return super().response(
                        len(result) > 0,
                        {"test_type": self.test_type,
                         "test_key": "table_constraint_type_should_exist_positive_feedback",
                         "params": [self.constraint_type, self.name]},
                        {"test_type": self.test_type,
                         "test_key": "table_constraint_type_should_exist_negative_feedback",
                         "params": [self.constraint_type, self.name]},
                    )
                else:
                    return super().response(
                        len(result) > 0,
                        {"test_type": self.test_type,
                         "test_key": "table_constraint_name_and_type_should_exist_positive_feedback",
                         "params": [self.constraint_name, self.constraint_type, self.name]},
                        {"test_type": self.test_type,
                         "test_key": "table_constraint_name_and_type_should_exist_negative_feedback",
                         "params": [self.constraint_name, self.constraint_type, self.name]},
                    )

        # Should exist = False
        else:
            if self.column_name is None and self.constraint_name is None and self.constraint_type is None:
                return super().response(
                    len(result) == 0,
                    {"test_type": self.test_type,
                     "test_key": "table_constraint_should_not_exist_positive_feedback",
                     "params": [self.name]},
                    {"test_type": self.test_type,
                     "test_key": "table_constraint_should_not_exist_negative_feedback",
                     "params": [self.name]},
                )

            elif self.column_name is not None and self.constraint_name is None and self.constraint_type is None:
                return super().response(
                    len(result) == 0,
                    {"test_type": self.test_type,
                     "test_key": "table_column_constraint_should_not_exist_positive_feedback",
                     "params": [self.name, self.column_name]},
                    {"test_type": self.test_type,
                     "test_key": "table_column_constraint_should_not_exist_negative_feedback",
                     "params": [self.name, self.column_name]},
                )
            elif self.column_name is not None and self.constraint_name is not None and self.constraint_type is None:
                return super().response(
                    len(result) == 0,
                    {"test_type": self.test_type,
                     "test_key": "table_column_constraint_name_should_not_exist_positive_feedback",
                     "params": [self.name, self.column_name, self.constraint_name]},
                    {"test_type": self.test_type,
                     "test_key": "table_column_constraint_name_should_not_exist_negative_feedback",
                     "params": [self.name, self.column_name, self.constraint_name]},
                )
            elif self.column_name is not None and self.constraint_type is not None:
                if self.constraint_name is None:
                    return super().response(
                        len(result) == 0,
                        {"test_type": self.test_type,
                         "test_key": "table_column_constraint_type_should_not_exist_positive_feedback",
                         "params": [self.name, self.column_name, self.constraint_type]},
                        {"test_type": self.test_type,
                         "test_key": "table_column_constraint_type_should_not_exist_negative_feedback",
                         "params": [self.name, self.column_name, self.constraint_type]},
                    )
                else:
                    return super().response(
                        len(result) == 0,
                        {"test_type": self.test_type,
                         "test_key": "table_column_constraint_name_and_type_should_not_exist_positive_feedback",
                         "params": [self.name, self.column_name, self.constraint_name, self.constraint_type]},
                        {"test_type": self.test_type,
                         "test_key": "table_column_constraint_name_and_type_should_not_exist_negative_feedback",
                         "params": [self.name, self.column_name, self.constraint_name, self.constraint_type]},
                    )
            else:
                if self.constraint_name is not None and self.constraint_type is None:
                    return super().response(
                        len(result) == 0,
                        {"test_type": self.test_type,
                         "test_key": "table_constraint_name_should_not_exist_positive_feedback",
                         "params": [self.constraint_name, self.name]},
                        {"test_type": self.test_type,
                         "test_key": "table_constraint_name_should_not_exist_negative_feedback",
                         "params": [self.constraint_name, self.name]},
                    )
                elif self.constraint_name is None and self.constraint_type is not None:
                    return super().response(
                        len(result) == 0,
                        {"test_type": self.test_type,
                         "test_key": "table_constraint_type_should_not_exist_positive_feedback",
                         "params": [self.constraint_type, self.name]},
                        {"test_type": self.test_type,
                         "test_key": "table_constraint_type_should_not_exist_negative_feedback",
                         "params": [self.constraint_type, self.name]},
                    )
                else:
                    return super().response(
                        len(result) == 0,
                        {"test_type": self.test_type,
                         "test_key": "table_constraint_name_and_type_should_not_exist_positive_feedback",
                         "params": [self.constraint_name, self.constraint_type, self.name]},
                        {"test_type": self.test_type,
                         "test_key": "table_constraint_name_and_type_should_not_exist_negative_feedback",
                         "params": [self.constraint_name, self.constraint_type, self.name]},
                    )

    def check_columns(self, cursor):
        if self.column_name is None or self.constraint_type == 'CHECK':
            return None

        query = f"SELECT * FROM information_schema.key_column_usage WHERE table_name = '{self.name}'"

        if self.constraint_name is not None:
            query += f" AND constraint_name = '{self.constraint_name}'"

        cursor.execute(query)
        result = cursor.fetchall()

        columns = [res[6] for res in result]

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
            return super().response(
                False,
                None,
                {"test_type": self.test_type,
                 "test_key": "multi_column_name_negative_feedback",
                 "params": [self.column_name, columns]},
            )
        else:
            if len(columns) > 0:
                return super().response(
                    False,
                    None,
                    {"test_type": self.test_type,
                     "test_key": "multi_column_constraint_name_negative_feedback",
                     "params": [self.constraint_name, self.column_name, columns]},
                )
            else:
                return super().response(
                    False,
                    None,
                    {"test_type": self.test_type,
                     "test_key": "multi_column_constraint_name_column_not_found_negative_feedback",
                     "params": [self.constraint_name, self.column_name]},
                )

    def _check_separately_for_all_columns(self, cursor):
        found = []
        for column in self.column_name:
            query = f"SELECT * FROM information_schema.columns WHERE table_name = '{self.name}' AND column_name = '{column}'"
            cursor.execute(query)
            result = cursor.fetchall()
            if len(result) > 0:
                found.append(column)
        if len(found) == 0: return self.query
        query = f"SELECT * FROM information_schema.columns WHERE table_name = '{self.name}'"
        self.column_name = found
        for (index, c_name) in enumerate(self.column_name):
            operator = 'AND (' if index == 0 else 'OR'
            query += f" {operator} column_name = '{c_name}'"
        query += ")"
        return query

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
