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

    def _elements_query(self, elements, joiner):
        source, definition = self.element_source
        conditions = f" {joiner} ".join(f"{definition} ILIKE '%{e}%'" for e in elements)
        return f"SELECT * FROM {source} WHERE table_name = '{self.name}' AND ({conditions})"

    def _check_separately_for_all_elements(self, cursor):
        problematic_elements = []
        source, definition = self.element_source

        for element in self.elements:
            query = (
                "SELECT * "
                f"FROM {source} "
                f"WHERE table_name = '{self.name}' "
                f"AND {definition} ILIKE '%{element}%'"
            )

            cursor.execute(query)
            result = cursor.fetchall()

            if self.should_exist and not result:
                problematic_elements.append(element)
            elif not self.should_exist and result:
                problematic_elements.append(element)

        if not problematic_elements:
            if self.should_exist:
                return self._elements_query(self.elements, "AND")
            else:
                return self._elements_query(self.elements, "OR")
        else:
            return self._elements_query(problematic_elements, "OR")

    def _assess_elements(self, result):
        elements_found = bool(result)

        if self.should_exist:
            assessment = elements_found
            key = "view_required_elements"
        else:
            assessment = not elements_found
            key = "view_banned_elements"

        params = {
            self.name_parameter: self.name,
            "elements": self.elements,
        }

        return super().response(
            assessment,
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