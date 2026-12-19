# from silmused.test_cases.query_tests.paring_koik import tests
#from silmused.test_cases.query_tests.eurovisioon_db.euro_praks_3_1 import tests
#from silmused.test_cases.query_tests.eurovisioon.euro_praks_6_2 import tests
#from silmused.test_cases.query_tests.eurovisioon.euro_kodu_6_1 import tests
#from silmused.test_cases.query_tests.eurovisioon.euro_querys import querys
from silmused.Runner import Runner
from silmused.test_cases.query_tests.uus_male.uus_male_querys import querys
from silmused.test_cases.query_tests.uus_male.uus_male_kodu_1_1 import tests

file = True
db_user = "postgres"
test_query = 'query'
lang = 'et'
#base_database_path = "silmused/test_cases/ope_createdb.sql"
#base_database_path = "silmused/test_cases/query_tests/eurovisioon/eurovisioon.sql"
base_database_path = "silmused/test_cases/query_tests/uus_male/male27_baas_1612.sql"
query_sql_path = "silmused/test_cases/query_tests/eurovisioon/query.sql"

file_path = base_database_path
if file:
    with open(query_sql_path, 'r') as file:
        query_sql = file.read()
        r = Runner(file_path, tests, db_user=db_user, db_port=5432, lang=lang, test_query=test_query,
                   query_sql=query_sql,
                   encoding="UTF-8")
        print(r.get_results())
else:
    for key in querys:
        r = Runner(file_path, tests, db_user=db_user, db_port=5432, lang=lang, test_query=test_query, query_sql=querys[key],
                   encoding="UTF-8")
        print(r.get_results())

#r = Runner(file_path, tests, db_user=db_user, lang=lang, test_query=test_query, query_sql=query_sql, encoding="UTF-8")
#print(r.get_results())
