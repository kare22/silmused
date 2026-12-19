import os
import re
import subprocess
from uuid import uuid4

import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

from silmused.Results import Results
from silmused.Translator import Translator


def _results_to_string(results):
    string = ''
    for result in results:
        if result.get('type') != 'execution' and result.get('message') is not None:
            string += str(result.get('message')) + '\n'

    print(string)


class Runner:
    def __init__(self, backup_file_path, tests, lang='en', test_name='', db_user='postgres', db_host='localhost',
                 db_password='postgres', db_port='5432', test_query='test', query_sql='', encoding=None):
        self.file_path = backup_file_path
        self.tests = tests
        self.test_name = test_name
        self.db_user = db_user
        self.db_name = ''
        self.db_password = db_password
        self.db_host = db_host
        self.db_port = db_port
        self.test_query = test_query
        self.query_sql = query_sql
        self.encoding = encoding

        self.db_name = f"db{'_' + self.test_name if self.test_name != '' else ''}_{self.file_path.split('/')[-1].split('.')[0]}_{str(uuid4()).replace('-', '_')}"

        self.results = []
        self.translator = Translator(locale=lang)
        self.pre_evaluate_error = None
        self.llm_check_fail = False

        if self.test_query == 'test':
            if self._file_is_valid_pg_dump():
                self._create_db_from_psql_dump()
                self.results = self._run_tests()
            elif self._file_is_valid_pg_insert():
                self.pre_evaluate_error = self._create_db_from_psql_insert() if self.pre_evaluate_error is None else self.pre_evaluate_error
                self.results = self._run_tests()
            else:
                self.pre_evaluate_error = {"test_type": "sys_fail", "test_key": "incorrect_dump_file"}
        elif self.test_query == 'query':
            if len(self.query_sql) == 0:
                self.pre_evaluate_error = {"test_type": "sys_fail", "test_key": "empty_query_file"}
            elif self._file_is_valid_pg_dump():
                self._create_db_from_psql_dump()
                self.pre_evaluate_error = self._create_query_view()
                self.results = self._run_tests()
            elif self._file_is_valid_pg_insert():
                self.pre_evaluate_error = self._create_db_from_psql_insert()
                self.pre_evaluate_error = self._create_query_view() if self.pre_evaluate_error is None else self.pre_evaluate_error
                self.results = self._run_tests()
            else:
                self.pre_evaluate_error = {"test_type": "sys_fail", "test_key": "incorrect_dump_file"}
        else:
            self.pre_evaluate_error = {"test_type": "sys_fail", "test_key": "incorrect_test_format"}

    def _file_is_valid_pg_dump(self):
        if not os.path.isfile(self.file_path):
            return False

        try:
            with open(self.file_path, 'rb') as file:
                magic_number = file.read(5)
                return magic_number == b'PGDMP'
        except IOError:
            return False

    def _create_db_from_psql_dump(self):
        subprocess.run(["createdb", "-U", self.db_user, self.db_name])

        subprocess.run(
            ["psql", "-U", self.db_user, "-d", self.db_name, "-c", "DROP SCHEMA public CASCADE;"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )

        subprocess.run(
            ["pg_restore", "-U", self.db_user, "-d", self.db_name, "--no-owner", "--no-acl", "-1", self.file_path]
        )

    def _file_is_valid_pg_insert(self):
        if not os.path.isfile(self.file_path):
            return False

        if not self.file_path.lower().endswith('.sql'):
            return False

        # if len(self.encoding) > 0:
        try:
            with open(self.file_path, 'r', encoding=self.encoding) as file:
                lines = file.readlines()
                return any(line.strip().startswith("INSERT") for line in lines)
        except IOError:
            return False

    def _create_db_from_psql_insert(self):
        connection = self._connect(db_name='postgres')
        connection.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = connection.cursor()

        try:
            cursor.execute(f"CREATE DATABASE {self.db_name};")
        except Exception as exception:
            return {"test_type": "sys_fail",
                    "test_key": "create_db_failed",
                    "params": {"exception": exception}}
        finally:
            cursor.close()
            connection.close()

        connection = self._connect()
        cursor = connection.cursor()

        try:
            # if len(self.encoding) > 0:
            with open(self.file_path, 'r', encoding=self.encoding) as file:
                sql_script = file.read()

            # Postgre 17.6+ added rstrict/unrestrict to dump files, if these are not removed then psycopg2 script execution fails
            if re.findall(r"\\restrict", sql_script):
                sql_script = re.sub(r"(--.*$)|(^\\restrict.*$)|(^\\unrestrict.*$)", "", sql_script,
                                    flags=re.MULTILINE)
            if re.findall(r".*CREATE SCHEMA public;.*", sql_script):
                cursor.execute('DROP SCHEMA IF EXISTS public')
            cursor.execute(sql_script)
            connection.commit()
        except Exception as exception:
            return {"test_type": "sys_fail",
                    "test_key": "sql_insert_import",
                    "params": {"exception": exception}}
        finally:
            cursor.close()
            connection.close()

    def _run_tests(self):
        connection = self._connect()
        cursor = connection.cursor()

        try:
            results = []

            for test in self.tests:
                results.append(test.run(cursor))

            return results
        except Exception as exception:
            if isinstance(exception.args[0], dict):
                self.pre_evaluate_error = exception.args[0]
                if 'llm_check_fail' in exception.args[0]['test_key']:
                    self.llm_check_fail = True
            else:
                self.pre_evaluate_error = ({"test_type": "sys_fail", "test_key":
                                            "sql_test_run",
                                            "params": {"exception": exception}})
        finally:
            cursor.close()
            connection.close()

    def _create_query_view(self):
        connection = self._connect()
        cursor = connection.cursor()
        try:
            cursor.execute("CREATE VIEW query_view AS " + self.query_sql)
            cursor.execute("create table query_test as select * from query_view limit 0;")
            cursor.execute("alter table query_test add column test_id serial;")
            cursor.execute("insert into query_test select * from query_view;")
            connection.commit()
        except:
            return {"test_type": "sys_fail",
                    "test_key": "incorrect_query",
                    "params": {"query": self.query_sql}}
        finally:
            cursor.close()
            connection.close()

    def _connect(self, db_name=None):
        connection_layer = psycopg2.connect(
            host=self.db_host,
            port=self.db_port,
            database=self.db_name if db_name is None else db_name,
            user=self.db_user,
            password=self.db_password
        )

        return connection_layer

    def get_results(self):
        return Results(
            results=self.results,
            translator=self.translator,
            pre_evaluate_error=self.pre_evaluate_error,
            llm_check_fail=self.llm_check_fail,
        ).to_json()
