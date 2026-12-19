import json
import sys
from silmused.version import __version__
from datetime import datetime

class Results():
    def __init__(self, results, translator, pre_evaluate_error, llm_check_fail):
        self.results = results
        self.translator = translator
        self.pre_evaluate_error = pre_evaluate_error
        self.llm_check_fail = llm_check_fail
        self.max_points = 0
        self.actual_points = 0

    def _message_to_feedback(self, message):
        if 'params' in message:
            dynamic_params = {}
            if isinstance(message['params'], dict):
                for key, param in message['params'].items():
                    if isinstance(param, list):
                        if key == 'wrong_positions':
                            dynamic_params[key] = self.translator.translate_param_positions(param)
                        else:
                            dynamic_params[key] = self.translator.translate_param_separation(param)
                    else:
                        dynamic_params[key] = param
            else:
                for index, param in enumerate(message['params']):
                    if isinstance(param, list):
                        dynamic_params[f"param{index + 1}"] = self.translator.translate_param_separation(param)
                    else:
                        dynamic_params[f"param{index + 1}"] = param

            feedback = self.translator.translate(message['test_type'], message['test_key'], **dynamic_params)
        else:
            feedback = self.translator.translate(message['test_type'], message['test_key'])
        return feedback

    @staticmethod
    def _score_contribution(outcome):
        passed = outcome.get('is_success')
        penalty_percent = outcome.get('penalty_percent', 0)

        if penalty_percent > 0:
            return 0, 0, 0 if passed else penalty_percent

        points = outcome.get('points')
        if points is None:
            points = 0
        return points, points if passed else 0, 0

    def _checks_to_object(self, checks):
        outputs = []
        output_pass = True

        points_max = 0
        points_actual = 0
        total_penalty_percent = 0

        for check in checks:
            if check.get('type') == 'execution':
                continue
            elif check.get('type') == 'message':
                outputs.append({
                    "title": str(check.get('message')),
                    "status": 'PASS'
                })
                continue

            maximum, earned, penalty = self._score_contribution(check)
            points_max += maximum
            points_actual += earned
            total_penalty_percent += penalty

            output = {}
            output["title"] = check.get('title')
            output["status"] = 'PASS' if check.get('is_success') else 'FAIL'
            output_pass = True if check.get('is_success') and output_pass else False
            if not check.get('is_success') and not check.get('is_sys_fail'):
                output["feedback"] = self._message_to_feedback(check.get('message'))
            elif check.get('is_sys_fail'):
                output["feedback"] = str(check.get('message'))
            else:
                output["feedback"] = ''
            outputs.append(output)

        return points_max, points_actual, outputs, output_pass, total_penalty_percent

    def _results_to_object(self):
        tests = []

        points_max = 0
        points_actual = 0
        total_penalty_percent = 0

        if self.results is None:
            return tests, points_max, points_actual, total_penalty_percent
        for result in self.results:
            if result.get('type') == 'execution':
                continue
            elif result.get('type') == 'message':
                tests.append({
                    "title": str(result.get('message')),
                    "status": 'PASS'
                })
                continue

            output = {}
            if result.get('type') == 'checks_layer':
                maximum, earned, checks, output_pass, penalty = self._checks_to_object(result.get('checks'))
                output["checks"] = checks
            else:
                maximum, earned, penalty = self._score_contribution(result)
                output_pass = result.get('is_success')

            points_max += maximum
            points_actual += earned
            total_penalty_percent += penalty
            output["status"] = 'PASS' if output_pass else 'FAIL'

            output["title"] = result.get('title')
            if result.get('message') is not None:
                output["exception_message"] = str(result.get('message'))

            tests.append(output)
        return tests, points_max, points_actual, total_penalty_percent

    @staticmethod
    def _calculate_score(points_max, points_actual, *, use_praks_fallback, total_penalty_percent=0):
        if use_praks_fallback:
            base_score = 100
        elif points_max == 0:
            base_score = 0
        else:
            base_score = 100 * points_actual / points_max

        return round(max(0, base_score - total_penalty_percent))

    def to_json(self):
        try:
            tests, points_max, points_actual, penalty_percent = self._results_to_object()
            use_praks_fallback = bool(tests) and points_max == 0 and points_actual == 0
            score = self._calculate_score(
                points_max,
                points_actual,
                use_praks_fallback=use_praks_fallback,
                total_penalty_percent=penalty_percent,
            )

            if points_max != 0 or use_praks_fallback:
                output = {
                    "result_type": "OK_V3",
                    "points": score,
                    "producer": f"silmused {__version__}",
                    "pre_evaluate_error": self._message_to_feedback(
                        self.pre_evaluate_error) if self.pre_evaluate_error is not None else None,
                    "finished_at": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "tests": tests if self.pre_evaluate_error is None else []
                }
            else:
                output = {
                    "result_type": "OK_V3",
                    "points": score,
                    "producer": f"silmused {__version__}",
                    "pre_evaluate_error": self._message_to_feedback(
                        self.pre_evaluate_error) if self.pre_evaluate_error is not None else None,
                    "flag_for_review": "true" if self.llm_check_fail else "",
                    "finished_at": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "tests": tests if self.pre_evaluate_error is None else []
                }
            return json.dumps(output, ensure_ascii=False)
        except:
            return json.dumps({
                "result_type": "OK_V3",
                "producer": f"silmused {__version__}",
                "pre_evaluate_error": sys.exc_info(),
                "finished_at": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
                "points": 0,
                "tests": []
            }, ensure_ascii=False)

