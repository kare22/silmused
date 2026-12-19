from silmused.tests.TestDefinition import TestDefinition


class IndexTest(TestDefinition):
    def __init__(self, name, title=None, description=None, custom_feedback=None, debug=None, points=0, penalty_percent=0):
        super().__init__(
            name=name,
            title=title,
            points=points,
            description=description,
            custom_feedback=custom_feedback,
            query=f"SELECT * FROM pg_indexes WHERE indexname = '{name}'",
            debug=debug,
            penalty_percent=penalty_percent
        )
        self.test_type = "index_test"

    def execute(self, cursor):
        cursor.execute(self.query)
        result = cursor.fetchall()
        self.debug_output(result)

        # Result Assessment
        return super().response(
            len(result) > 0,
            {"test_type": self.test_type,
             "test_key": "index_positive_feedback",
             "params": {"index_name": self.name}},
            {"test_type": self.test_type,
             "test_key": "index_negative_feedback",
             "params": {"index_name": self.name}}
        )

    debug_fields = TestDefinition.debug_fields + (
        'description', 'custom_feedback',
    )
