import inspect
import pkgutil
from collections import Counter
from importlib import import_module

import pytest

import silmused.tests as test_package
from silmused.tests.TestDefinition import TestDefinition as _TestDefinition


def concrete_test_classes():
    """Discover framework classes, including those inheriting their constructor."""
    for module_info in pkgutil.walk_packages(test_package.__path__, test_package.__name__ + "."):
        module = import_module(module_info.name)
        for _, cls in inspect.getmembers(module, inspect.isclass):
            if cls.__module__ != module.__name__ or cls is _TestDefinition:
                continue
            if issubclass(cls, _TestDefinition) and not inspect.isabstract(cls):
                yield cls


@pytest.mark.ci
@pytest.mark.parametrize("test_class", list(concrete_test_classes()), ids=lambda cls: cls.__name__)
def test_debug_fields_cover_constructor_and_common_fields(test_class):
    parameters = {
        param.name
        for param in inspect.signature(test_class).parameters.values()
        if param.kind not in (inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.VAR_KEYWORD)
    }
    # The logger handles these separately from the extended parameter list.
    parameters -= {"debug", "title", "query"}
    required = parameters.union(_TestDefinition.debug_fields)
    counts = Counter(test_class.debug_fields)
    missing = sorted(required - counts.keys())
    duplicates = sorted(field for field, count in counts.items() if count > 1)

    assert not missing and not duplicates, (
        f"{test_class.__name__}.debug_fields missing={missing}, duplicates={duplicates}"
    )
