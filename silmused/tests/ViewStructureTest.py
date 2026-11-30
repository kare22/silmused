from silmused.tests.StructureTest import StructureTest


class ViewStructureTest(StructureTest):

    test_type = "view_structure_test"
    name_parameter = "view_name"
    element_check_is_supported = True
    element_source = ("information_schema.views", "view_definition")

    def _object_condition(self, name):
        return f"table_name = '{name}' AND EXISTS (SELECT 1 FROM information_schema.views where table_name = '{name}')"
