import logging
import sys


class _StdoutHandler(logging.Handler):
    def emit(self, record):
        try:
            print(self.format(record))
        except Exception:
            self.handleError(record)


_output = logging.Logger("silmused", logging.DEBUG)
_output.addHandler(_StdoutHandler())


class SilmusedLogger:
    """Per-test diagnostics that leave application logging settings untouched."""

    def __init__(self, debug=None):
        self.debug = debug.upper() if isinstance(debug, str) else debug
        if self.debug not in (None, "DEBUG", "ALL"):
            _output.warning("Warning! %s is not valid debug level, choose 'DEBUG' or 'ALL'", self.debug)
            self.debug = None

    def log_test(self, test, result, label="result"):
        if self.debug is None:
            return
        heading = (test.test_type or type(test).__name__).replace("_", " ").upper()
        _output.debug("%s DEBUG:", heading)
        if test.title is not None:
            _output.debug("Test title: %s", test.title)
        if label == "result":
            self.log_query(test.query)
        _output.debug("%s: %s", label, result)
        if self.debug == "ALL":
            for field in test.debug_fields:
                value = getattr(test, field, None)
                if value is not None:
                    _output.debug("%s: %s", field, value)

    def log_query(self, query, **results):
        if self.debug is None:
            return
        _output.debug("query: %s", query)
        for label, value in results.items():
            _output.debug("%s: %s", label, value)

    def log_feedback(self, message, **details):
        if self.debug is None:
            return
        _output.debug("FEEDBACK DEBUG:")
        if self.debug == "ALL":
            for field, value in details.items():
                if value is not None:
                    _output.debug("%s: %s", field, value)
        _output.debug("Feedback: %s", message)

    def log_error(self, query):
        if self.debug is not None:
            _output.exception("SYS ERROR DEBUG:\nsys_error: %s\nERROR QUERY:\n%s", sys.exc_info()[1], query)
