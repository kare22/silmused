from silmused.tests.StructureTest import StructureTest


class ViewStructureTest(StructureTest):

    test_type = "view_structure_test"
    name_parameter = "view_name"
    element_check_is_supported = True
    element_source = ("information_schema.views", "view_definition")

    def debug_output(self, result):
        print("VIEW STRUCTURE TEST DEBUG:")
        super().debug_output(result)

    def _object_condition(self, name):
        return f"table_name = '{name}' AND EXISTS (SELECT 1 FROM information_schema.views where table_name = '{name}')"

    def _find_problematic_elements(self, cursor):
        """Return required elements that are missing, or banned elements that are used."""
        source, definition = self.element_source
        problematic_elements = []

        for element in self.elements:
            cursor.execute(
                f"SELECT 1 FROM {source} "
                f"WHERE table_name = '{self.name}' "
                f"AND {definition} ILIKE '%{element}%'"
            )
            is_used = bool(cursor.fetchall())

            if is_used != self.should_exist:
                problematic_elements.append(element)

        return problematic_elements

    def _assess_elements(self, problematic_elements):
        key = "required_elements" if self.should_exist else "banned_elements"
        is_success = not problematic_elements

        params = {
            self.name_parameter: self.name,
            "elements": self.elements if is_success else problematic_elements,
        }

        return super().response(
            is_success,
            {
                "test_type": self.test_type,
                "test_key": f"{key}_positive_feedback",
                "params": params,
            },
            {
                "test_type": self.test_type,
                "test_key": f"{key}_negative_feedback",
                "params": params,
            },
        )
