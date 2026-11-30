from silmused.tests.StructureTest import StructureTest

class QueryStructureTest(StructureTest):
    test_type = "query_structure_test"
    name_parameter = "table_name"
    element_check_is_supported = True
    element_source = ("information_schema.views", "view_definition")
    def _element_target(self):
        return "query_view"