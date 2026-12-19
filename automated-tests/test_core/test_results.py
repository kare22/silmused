import json
from unittest.mock import Mock

import pytest

from silmused.Results import Results
from silmused.tests.StructureTest import StructureTest


class TestResults:
    @pytest.fixture
    def results(self):
        return Results(results=[], translator=Mock(), pre_evaluate_error=None, llm_check_fail=False)

    def test_message_to_feedback_zero_params(self, results):
        """Test _message_to_feedback with zero parameters."""
        results.translator.translate.return_value = 'Translated message'

        message = {
            'test_type': 'structure_test',
            'test_key': 'table_should_exist_positive_feedback',
            'params': []
        }

        result = results._message_to_feedback(message)
        assert result == 'Translated message'
        results.translator.translate.assert_called_once_with('structure_test', 'table_should_exist_positive_feedback')

    def test_message_to_feedback_one_param(self, results):
        """Test _message_to_feedback with one parameter."""
        results.translator.translate.return_value = 'Translated message'

        message = {
            'test_type': 'structure_test',
            'test_key': 'table_should_exist_positive_feedback',
            'params': ['users']
        }

        results._message_to_feedback(message)
        results.translator.translate.assert_called_once_with(
            'structure_test', 'table_should_exist_positive_feedback', param1='users'
        )

    def test_message_to_feedback_five_params(self, results):
        """Test _message_to_feedback with five parameters."""
        results.translator.translate.return_value = 'Translated message'

        message = {
            'test_type': 'query_data_test',
            'test_key': 'query_expected_value_group_numbers_positive_feedback',
            'params': ['10', '5', '15', 'price', 'products']
        }

        results._message_to_feedback(message)
        results.translator.translate.assert_called_once_with(
            'query_data_test', 'query_expected_value_group_numbers_positive_feedback',
            param1='10', param2='5', param3='15', param4='price', param5='products'
        )

    def test_message_to_feedback_more_than_five_params(self, results):
        """Test _message_to_feedback with more than five parameters."""
        results.translator.translate.return_value = 'Translated message'

        message = {
            'test_type': 'test',
            'test_key': 'key',
            'params': ['1', '2', '3', '4', '5', '6']
        }

        result = results._message_to_feedback(message)
        assert result == 'Translated message'
        results.translator.translate.assert_called_once_with(
            'test', 'key',
            param1='1', param2='2', param3='3', param4='4', param5='5', param6='6'
        )

    def test_checks_to_object_execution_type(self, results):
        """Test _checks_to_object with execution type (should be skipped)."""

        checks = [
            {'type': 'execution', 'message': 'Success'}
        ]

        points_max, points_actual, outputs, output_pass, penalty = results._checks_to_object(checks)
        assert points_max == 0
        assert points_actual == 0
        assert penalty == 0
        assert len(outputs) == 0

    def test_checks_to_object_message_type(self, results):
        """Test _checks_to_object with message type."""

        checks = [
            {'type': 'message', 'message': 'Section Title'}
        ]

        points_max, points_actual, outputs, output_pass, penalty = results._checks_to_object(checks)
        assert penalty == 0
        assert len(outputs) == 1
        assert outputs[0]['title'] == 'Section Title'
        assert outputs[0]['status'] == 'PASS'

    def test_checks_to_object_with_successful_check(self, results):
        """Test _checks_to_object with successful check."""

        checks = [
            {
                'type': 'check',
                'title': 'Test check',
                'points': 10,
                'is_success': True
            }
        ]

        points_max, points_actual, outputs, output_pass, penalty = results._checks_to_object(checks)
        assert points_max == 10
        assert points_actual == 10
        assert penalty == 0
        assert output_pass is True
        assert outputs[0]['status'] == 'PASS'
        assert outputs[0]['title'] == 'Test check'

    def test_checks_to_object_with_failed_check(self, results):
        """Test _checks_to_object with failed check."""
        results.translator.translate.return_value = 'Error message'

        checks = [
            {
                'type': 'check',
                'title': 'Test check',
                'points': 10,
                'is_success': False,
                'is_sys_fail': False,
                'message': {'test_type': 'test', 'test_key': 'key', 'params': []}
            }
        ]

        points_max, points_actual, outputs, output_pass, penalty = results._checks_to_object(checks)
        assert points_max == 10
        assert points_actual == 0
        assert penalty == 0
        assert output_pass is False
        assert outputs[0]['status'] == 'FAIL'
        assert 'feedback' in outputs[0]

    def test_results_to_object_with_checks_layer(self, results):
        """Test _results_to_object with checks_layer type."""
        results.results = [
            {
                'type': 'checks_layer',
                'title': 'Test Group',
                'checks': [
                    {'type': 'check', 'title': 'Check 1', 'points': 10, 'is_success': True}
                ]
            }
        ]

        tests, points_max, points_actual, penalty = results._results_to_object()
        assert len(tests) == 1
        assert tests[0]['title'] == 'Test Group'
        assert 'checks' in tests[0]
        assert points_max == 10
        assert points_actual == 10
        assert penalty == 0

    def test_results_to_object_with_message_type(self, results):
        """Test _results_to_object with message type."""
        results.results = [
            {'type': 'message', 'message': 'Section Title'}
        ]

        tests, points_max, points_actual, penalty = results._results_to_object()
        assert len(tests) == 1
        assert tests[0]['title'] == 'Section Title'
        assert tests[0]['status'] == 'PASS'
        assert penalty == 0

    @pytest.mark.ci
    @pytest.mark.parametrize("grouped", [False, True], ids=["standalone", "grouped"])
    @pytest.mark.parametrize("passed, expected_score", [(True, 17), (False, 7)], ids=["pass", "fail"])
    def test_percentage_penalty_preserves_regular_point_weights(
        self, results, grouped, passed, expected_score
    ):
        penalty_test = StructureTest(name='users', points=0, penalty_percent=10)
        outcome = penalty_test.response(
            passed, message_failure={'test_type': 'test', 'test_key': 'penalty_failed'}
        )
        if grouped:
            outcome = {'type': 'checks_layer', 'title': 'Penalty checks', 'checks': [outcome]}

        results.results = [
            {'points': 20, 'is_success': True},
            {'points': 100, 'is_success': False},
            outcome,
        ]
        results.translator.translate.return_value = 'Failed penalty check'

        report = json.loads(results.to_json())

        assert report['points'] == expected_score
        penalty_output = report['tests'][-1]
        assert penalty_output['status'] == ('PASS' if passed else 'FAIL')
        if grouped:
            assert penalty_output['checks'][0]['status'] == penalty_output['status']

    @pytest.mark.ci
    @pytest.mark.parametrize(
        "standalone_percent, grouped_percent, expected_score",
        [(10, 20, 50), (50, 40, 0), (70, 50, 0)],
        ids=["additive", "above_base_score", "above_100_percentage_points"],
    )
    def test_percentage_penalties_add_across_standalone_and_grouped_checks(
        self, results, standalone_percent, grouped_percent, expected_score
    ):
        results.results = [
            {'points': 80, 'is_success': True},
            {'points': 20, 'is_success': False},
            {'points': 0, 'is_success': False, 'penalty_percent': standalone_percent},
            {
                'type': 'checks_layer',
                'title': 'Penalty checks',
                'checks': [
                    {
                        'points': 0,
                        'is_success': False,
                        'penalty_percent': grouped_percent,
                        'message': {'test_type': 'test', 'test_key': 'penalty_failed'},
                    },
                ],
            },
        ]
        results.translator.translate.return_value = 'Failed penalty check'

        report = json.loads(results.to_json())

        assert report['points'] == expected_score
