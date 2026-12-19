import sys

from silmused.Logger import SilmusedLogger


class ExecuteLayer:
    def __init__(self, query, debug=None):
        self.query = query
        self.logger = SilmusedLogger(debug)
        self.debug = self.logger.debug

    def run(self, cursor):
        try:
            cursor.execute(self.query)

            self.logger.log_query(self.query)

            return {
                'type': 'execution',
                'message': 'Success',
                'query': self.query,
            }
        except:
            cursor.execute('ROLLBACK')

            self.logger.log_error(self.query)

            return {
                'type': 'execution',
                'message': 'Failure',
                'error': sys.exc_info(),
                'query': self.query,
            }