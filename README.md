- [Silmused Overview](#silmused-overview)
   * [Introduction & Purpose](#introduction-purpose)
      + [What is Silmused?](#what-is-silmused)
      + [Key Use Cases](#key-use-cases)
      + [Current Versions](#current-versions)
   * [Architecture Overview](#architecture-overview)
      + [Core Components](#core-components)
      + [Test Types Categorization](#test-types-categorization)
         - [Database Tests](#database-tests)
         - [Query Tests](#query-tests)
      + [Layer System](#layer-system)
   * [Component Reference](#component-reference)
      + [Runner](#runner)
         - [Initialization Parameters](#initialization-parameters)
         - [Database Creation](#database-creation)
         - [Key Methods](#key-methods)
      + [Results](#results)
      + [TestDefinition](#testdefinition)
         - [Common Methods](#common-methods)
         - [Error Handling](#error-handling)
      + [Test Classes](#test-classes)
         - [StructureTest](#structuretest)
         - [DataTest](#datatest)
         - [ViewDataTest](#viewdatatest)
         - [ConstraintTest](#constrainttest)
         - [FunctionTest](#functiontest)
         - [ProcedureTest](#proceduretest)
         - [ViewStructureTest](#viewstructuretest)
         - [IndexTest](#indextest)
         - [TriggerTest](#triggertest)
         - [QueryStructureTest](#querystructuretest)
         - [QueryDataTest](#querydatatest)
      + [Supporting Classes](#supporting-classes)
         - [ChecksLayer](#checkslayer)
         - [ExecuteLayer](#executelayer)
         - [TitleLayer](#titlelayer)
      + [Translator](#translator)
   * [Test Parameters Reference](#test-parameters-reference)
      + [Parameter Usage Patterns](#parameter-usage-patterns)
         - [String Handling](#string-handling)
         - [Expected Value Patterns](#expected-value-patterns)
         - [Column Name Patterns](#column-name-patterns)
         - [Dynamic Expected Values](#dynamic-expected-values)
         - [Resolving Alternative Column Names](#resolving-alternative-column-names)
         - [Elements Checks](#elements-checks)
         - [Debug Mode](#debug-mode)
         - [LLM Check](#llm-check)
   * [Usage Patterns](#usage-patterns)
      + [Database Testing Workflow](#database-testing-workflow)
      + [Query Testing Workflow](#query-testing-workflow)
      + [Command Line Interface](#command-line-interface)
      + [Complete Example](#complete-example)
   * [Output Format](#output-format)
      + [JSON Structure](#json-structure)
      + [Points Calculation](#points-calculation)
        - [Percentage Penalties](#percentage-penalties)
      + [Feedback System](#feedback-system)
      + [Result Structure](#result-structure)
   * [Translation System](#translation-system)
      + [Overview](#overview)
      + [Translation File Structure](#translation-file-structure)
      + [Supported Languages](#supported-languages)
      + [Test Types and Keys](#test-types-and-keys)
      + [Message Templates](#message-templates)
      + [Usage](#usage)
      + [Custom Feedback](#custom-feedback)
   * [Development & Test Suite](#development-test-suite)
   * [Best Practices](#best-practices)
   * [Troubleshooting](#troubleshooting)
      + [Common Issues](#common-issues)
   * [Additional Resources](#additional-resources)

# Silmused Overview

A comprehensive guide to the Silmused PostgreSQL testing framework.

## Introduction & Purpose

### What is Silmused?

Silmused is a Python-based testing framework designed to automatically validate PostgreSQL databases and SQL queries. It provides a comprehensive suite of test classes that can verify database structures, data integrity, constraints, functions, procedures, triggers, views, indexes, and query results.

### Key Use Cases

Silmused supports two main testing modes:

1. **Database Tests** - Validates the structure and content of a PostgreSQL database:
   - Table and view structure (columns, types, constraints)
   - Data content and correctness
   - Constraints (primary keys, foreign keys, unique, check)
   - Functions and procedures
   - Triggers
   - Indexes

2. **Query Tests** - Validates SQL query results:
   - Query structure (columns present/absent)
   - Query data (row counts, specific values, value ranges)
   - Result ordering (using `test_id` column)

### Current Versions

- Python: 3.12
- psycopg2: 2.9.9
- Silmused: ![PyPI version](https://img.shields.io/pypi/v/silmused)

## Architecture Overview

### Core Components

Silmused is built around four main components:

1. **Runner** - The orchestration engine that:
   - Creates temporary test databases
   - Executes test suites
   - Manages database connections
   - Passes test outcomes to `Results` when output is requested

2. **Results** - Calculates scores, formats feedback, and produces the `OK_V3` JSON report.

3. **TestDefinition** - The base class for all test types that:
   - Provides common parameters and behavior
   - Handles error catching and feedback generation
   - Manages test execution lifecycle

4. **Translator** - The internationalization system that:
   - Provides multi-language feedback messages
   - Supports template-based message formatting
   - Currently supports English and Estonian

### Test Types Categorization

#### Database Tests

These test classes inherit from `TestDefinition` and validate database structures:

- `StructureTest` - Tests table structure
- `DataTest` - Tests table data content
- `ViewDataTest` - Tests view data content
- `ConstraintTest` - Tests table/column constraints
- `FunctionTest` - Tests database functions
- `ProcedureTest` - Tests stored procedures
- `ViewStructureTest` - Tests view structure and view definitions (subclass of `StructureTest`)
- `MaterialisedViewTest` - Tests materialized views
- `IndexTest` - Tests database indexes
- `TriggerTest` - Tests database triggers

#### Query Tests

These test classes validate SQL query results:

- `QueryStructureTest` - Tests query result structure and the submitted SQL (subclass of `StructureTest`)
- `QueryDataTest` - Tests query result data using the shared `DataTest` behavior

**Important:** Query tests use a special workflow where the input SQL query is executed and results are stored in a temporary table named `query_test` with an additional `test_id` column for row ordering.

### Layer System

Three supporting classes provide organizational and execution capabilities:

1. **ChecksLayer** - Groups related tests together with a shared title
2. **ExecuteLayer** - Executes SQL queries between tests (useful for trigger testing)
3. **TitleLayer** - Adds section titles to test output

These classes do not inherit from `TestDefinition` as they serve organizational purposes rather than testing functionality.

## Component Reference

### Runner

The `Runner` class is the primary interface for setting up test databases and executing tests. Call `runner.get_results()` to retrieve the report.

#### Initialization Parameters

```python
Runner(
    backup_file_path,      # Required: Path to SQL dump or SQL script
    tests,                 # Required: List of test objects
    lang='en',             # Language for feedback ('en' or 'et')
    test_name='',          # Optional name for test database
    db_user='postgres',    # PostgreSQL username
    db_host='localhost',   # Database host
    db_password='postgres', # Database password
    db_port='5432',        # Database port
    test_query='test',      # 'test' for database tests, 'query' for query tests
    query_sql='',          # SQL query string (for query tests)
    encoding=None          # File encoding (e.g., 'UTF-8')
)
```

#### Database Creation

The Runner automatically:
1. Creates a randomly-named database (format: `db_{test_name}_{filename}_{uuid}`)
2. Accepts both `pg_dump` binary files and SQL scripts (INSERT statements)
3. Validates file format before processing
4. Handles encoding issues (including PostgreSQL 17.6+ `\restrict` commands)

#### Key Methods

- `get_results()` passes the outcomes to `Results.to_json()` and returns the `OK_V3` JSON string.
- `_run_tests()` - Executes all tests in sequence
- `_create_db_from_psql_dump()` - Creates database from pg_dump file
- `_create_db_from_psql_insert()` - Creates database from SQL script
- `_create_query_view()` - Creates temporary query_test table for query tests

### Results

[`Results`](silmused/Results.py) turns raw test outcomes into the report for a grading run. `Runner.get_results()` creates a `Results` instance with the outcomes, the configured `Translator`, any pre-evaluation error, and the LLM review flag.

`Results.to_json()` combines scores from standalone tests and individual checks inside a `ChecksLayer`. It scales the regular points to 100 and applies [penalties](#percentage-penalties) before rounding. It also formats test statuses and feedback, preserving the grouping in the final `OK_V3` JSON.

### TestDefinition

The base class for all test types (except Layers). Provides common functionality:

#### Common Methods

- `run(cursor)` - Main entry point that executes the test and handles errors
- `execute(cursor)` - Abstract method implemented by each test class
- `response(is_success, message_success, message_failure, points, is_sys_fail)` - Formats test response

#### Error Handling

TestDefinition automatically handles common SQL errors:
- `UndefinedColumn` - Column doesn't exist
- `UndefinedTable` - Table doesn't exist
- `AmbiguousColumn` - Column reference is ambiguous
- `UndefinedFunction` - Function doesn't exist
- `IndexError` - No result found

These errors are caught and formatted into user-friendly feedback messages.

### Test Classes

#### StructureTest

Tests table structure using `information_schema.columns`. `ViewStructureTest` and `QueryStructureTest` inherit from it, so all structure tests share the same parameters, behavior, and feedback keys.

**Key Features:**
- Tests table existence (`name` only)
- Tests column existence or absence (`column_name`, controlled by `should_exist`)
- Tests multiple columns at once (`column_name` as a list):
  - `should_exist=True` - every listed column must exist; feedback names only the missing ones
  - `should_exist=False` - none of the listed columns may exist; feedback names only the ones found
  - All columns are fetched with one query and compared in Python
- Tests column data types (`expected_type`) and varchar maximum length (`expected_character_maximum_length`)
- Tests any `information_schema.columns` field with `arguments` + `expected_value`, e.g. `is_nullable` of a column or `COUNT(*)` of a table's columns
- Supports `debug` and `llm_check`

**Supported Types** (PostgreSQL `data_type` names):
- `'integer'` - Matches: smallint, integer, bigint
- `'float'` - Matches: float, real, double precision, numeric
- `'varchar'` - Matches: character varying
- `'text'` - Matches: text
- `'boolean'` - Matches: boolean

Type checks always read `data_type` and `character_maximum_length`, regardless of `arguments`. When `expected_character_maximum_length` is set, a wrong type is reported before the length.

**Parameter rules** (a `ValueError` is raised otherwise):
- `expected_type` requires a single `column_name`
- `expected_value` requires `arguments`; the first selected field is compared
- `expected_type` and `expected_value` cannot be combined with a list of columns
- `elements` is not supported by `StructureTest` (use `ViewStructureTest` or `QueryStructureTest`)
- `where` is not supported by structure tests

```python
StructureTest(name='users', column_name=['id', 'email'], points=10)
StructureTest(name='users', column_name='email', expected_type='varchar',
              expected_character_maximum_length=255, points=10)
StructureTest(name='users', column_name='email', arguments=['is_nullable'],
              expected_value='NO', points=5)
StructureTest(name='isikud', arguments=['COUNT(*)'], expected_value=9, points=5)
```

#### DataTest

Tests table data content using direct SQL queries.

**Key Features:**
- Tests data existence
- Tests exact values
- Tests dynamically computed expected values with `expected_value_query`
- Tests value ranges (two numbers)
- Tests value groups: every expected value must be returned; extra values are allowed only with `allow_extra_values=True`
- Tests the order of returned values with `check_order=True`
- Tests NULL values
- Converts expected values to the types PostgreSQL returns (floats to `Decimal`, ISO strings to `date`/`time`/`datetime`)
- Supports WHERE clauses
- Supports JOIN clauses (INNER JOIN)
- Supports resolving expected column names with `column_resolvers`
- Supports `debug` and `llm_check`

See [Expected Value Patterns](#expected-value-patterns) for how `expected_value` is interpreted.

**Note:** `DataTest.column_name` must be a string. List-based `column_name` checks are supported by structure tests: `StructureTest`, `ViewStructureTest`, and `QueryStructureTest`.

#### ViewDataTest

Tests view data content using the same data assertions as `DataTest`, with view-specific feedback. Use this class instead of passing an `isView` flag to `DataTest`.

**Key Features:**
- Tests data existence and exact values
- Tests dynamically computed expected values with `expected_value_query`
- Tests value ranges and value groups, including `allow_extra_values` and `check_order`
- Supports WHERE clauses and JOIN clauses
- Supports resolving expected column names with `column_resolvers`
- Supports `debug` and `llm_check`

**Note:** `ViewDataTest.column_name` must be a string.

```python
ViewDataTest(
    name='active_users',
    column_name='email',
    expected_value='admin@example.com',
    points=20
)
```

#### ConstraintTest

`ConstraintTest` checks whether a PostgreSQL table has a matching constraint. Pass the table as `name`. The optional `constraint_name`, `constraint_type`, and `column_name` must all match the same constraint. The examples below use a table called `games`.

**Foreign key on a local column.** Use the referencing column, such as `games.white_player`. Omitting `constraint_name` lets students choose their own name for the key. A foreign key on `black_player` alone would fail this test.

```python
from silmused.tests.ConstraintTest import ConstraintTest

ConstraintTest(name="games", constraint_type="FOREIGN KEY", column_name="white_player")
```

**Composite constraint.** Pass a list to require one constraint covering every listed column. Column order does not affect the match, and the constraint may include additional columns. Two separate single-column constraints do not satisfy this example.

```python
ConstraintTest(name="games", constraint_type="UNIQUE", column_name=["home_score", "away_score"])
```

**Require absence.** With `should_exist=False`, the test passes when no constraint matches the supplied criteria. This example allows foreign keys elsewhere on `games` and checks that `note` has none.

```python
ConstraintTest(name="games", constraint_type="FOREIGN KEY", column_name="note", should_exist=False)
```

**Test a CHECK with actual rows.** Suppose `games` has a constraint named `score_range` defined as `CHECK (home_score >= minimum_score)`. For a metadata check alone, use `column_name="minimum_score"` to require that the expression uses that column. To test enforcement, supply both `valid_row` and `invalid_row` as nonempty dictionaries mapping column names to values. This requires a named `CHECK` and `should_exist=True` (the default).

```python
ConstraintTest(
    name="games",
    constraint_name="score_range",
    constraint_type="CHECK",
    column_name=["home_score", "minimum_score"],
    valid_row={"id": 11, "home_score": 5, "minimum_score": 5},
    invalid_row={"id": 11, "home_score": 4, "minimum_score": 5},
)
```

Choose an unused `id` and supply any other values the table requires. PostgreSQL must accept the boundary case (`5 >= 5`) and reject the second row specifically for violating `games.score_range`. A duplicate primary key or a different failing check would fail the grading test. Each insert runs in its own savepoint and is rolled back, so both examples can use the same ID.

`ConstraintTest` also supports `debug` and `llm_check`.

#### FunctionTest

Tests database functions using `pg_catalog.pg_proc` and `information_schema.routines`.

**Key Features:**
- Tests function existence
- Tests function type (FUNCTION vs PROCEDURE)
- Tests function parameter count
- Tests function return values
- Tests function result count
- Supports function arguments
- Supports dynamically computed expected values with `expected_value_query`
- Supports required/banned function body elements with `elements`
- Supports result count ranges when `expected_count` is a numeric list
- Supports `debug` and `llm_check`

#### ProcedureTest

Tests stored procedures using similar approach to FunctionTest.

**Key Features:**
- Tests procedure existence
- Tests procedure type
- Tests procedure parameter count
- Tests procedure result count via `after_query`
- Supports `pre_query` for setup
- Requires `after_query` to verify results
- Supports required/banned procedure body elements with `elements`
- Supports `debug` and `llm_check`

**Note:** `after_query` is required for normal procedure result verification. When using `elements`, the test checks procedure source text in `pg_proc.prosrc` rather than executing the procedure result path.

#### ViewStructureTest

Tests view structure. Inherits everything from `StructureTest` (columns, column lists, types, `expected_value`) and adds:

- Checks are restricted to real views: a table with the same name does not satisfy a view test
- Supports required/banned view definition elements with `elements` (see [Elements Checks](#elements-checks))
- Feedback uses the `view_structure_test` locale section and the `view_name` parameter

```python
ViewStructureTest(name='v_active_users', column_name=['id', 'email'], points=10)
ViewStructureTest(name='v_active_users', elements=['JOIN', 'WHERE'], points=10)
```

Materialized views are tested with `MaterialisedViewTest` (`isMaterialized=True`).

#### IndexTest

Tests database indexes using `pg_indexes`.

**Key Features:**
- Tests index existence by name
- Supports `debug`

#### TriggerTest

Tests database triggers using `information_schema.triggers`.

**Key Features:**
- Tests trigger existence
- Tests trigger event manipulation (INSERT, UPDATE, DELETE)
- Tests trigger action timing (BEFORE, AFTER)
- Often used with `ExecuteLayer` for setup
- Supports `debug` and `llm_check`

#### QueryStructureTest

Tests query result structure using `information_schema.columns` on the `query_test` table. Inherits everything from `StructureTest` and adds:

- Supports required/banned SQL elements in the submitted query with `elements`; these are checked against the definition of the generated `query_view`
- Feedback uses the `query_structure_test` locale section and refers to "the query" instead of a table name

Use `name='query_test'`. The table also contains the internal `test_id` column added by the runner.

```python
QueryStructureTest(name='query_test', column_name=['eesnimi', 'perenimi'], points=10)
QueryStructureTest(name='query_test', column_name=['id', 'isikukood'], should_exist=False, points=5)
QueryStructureTest(name='query_test', elements='LIMIT', should_exist=False, points=5)
```

#### QueryDataTest

Tests query result data using direct SQL queries on the `query_test` table. It inherits from `DataTest`, reusing its data assertions while identifying the tested object as a query for feedback.

**Key Features:**
- Tests row counts
- Tests specific values (using `test_id` for row ordering)
- Tests dynamically computed expected values with `expected_value_query`
- Tests value ranges
- Tests value groups, including `allow_extra_values`
- Tests the result order with `check_order=True`, ordered by `test_id` (the submitted query's row order)
- Supports WHERE clauses
- Supports resolving expected column names with `column_resolvers`
- Supports `debug` and `llm_check`

**Note:** `QueryDataTest.column_name` must be a string.

### Supporting Classes

#### ChecksLayer

Groups related tests together with a shared title. Results are nested in the output JSON.

**Parameters:**
- `title` - Title for the test group
- `tests` - List of test objects

**Example:**
```python
ChecksLayer(
    title='Users table validation',
    tests=[
        StructureTest(name='users', points=10),
        DataTest(name='users', column_name='COUNT(*)', expected_value=100, points=20)
    ]
)
```

#### ExecuteLayer

Executes SQL queries between tests. Useful for preparing data before trigger tests.

**Parameters:**
- `query` - SQL query to execute
- `debug` - Optional debug flag. When set, prints the executed query or system error details.

**Example:**
```python
ExecuteLayer("INSERT INTO users (email) VALUES ('test@example.com')", debug='DEBUG')
```

#### TitleLayer

Adds section titles to test output. Appears as a message in results.

**Parameters:**
- `title` - Title string

**Example:**
```python
TitleLayer('Database Structure Tests')
```

### Translator

The Translator class provides internationalization support for feedback messages.

**Features:**
- Loads translation files from `silmused/locale/`
- Supports JSON-based translation files
- Template-based message formatting with parameter substitution
- Currently supports: English (`en.json`) and Estonian (`et.json`)

**Translation Structure:**
- Organized by test type (e.g., `table_structure_test`, `table_data_test`, `view_data_test`, `query_data_test`)
- Each test type has test keys (e.g., `table_should_exist_positive_feedback`)
- Messages support positional parameters (`$param1`, `$param2`, etc.) and, for some test types, named placeholders such as `$index_name`, `$trigger_name`, and `$procedure_name`

## Test Parameters Reference

All test classes inherit common parameters from `TestDefinition`. The following table describes all available parameters:

| Parameter                           | Type        | Default | Required | Applies to | Description |
|-------------------------------------|-------------|---------|----------|------------|-------------|
| `name`                              | string      | -       | **Yes** | All tests | Table/view/function/procedure/trigger/index name. Use lowercase names unless the underlying SQL object was created with quoted case-sensitive identifiers. |
| `points`                            | int/float   | `0`     | No | All tests | Nonnegative points awarded when the test passes. |
| `penalty_percent`                   | int/float   | `0`     | No | All tests | Percentage points deducted from the grade out of 100 when the test fails. Accepts 0 to 100. A positive penalty requires `points=0`. |
| `title`                             | string      | `None`  | No | All tests | Test description shown in feedback. |
| `column_name`                       | string/list | `None`  | No | Varies by test | Column name(s) to test. `DataTest`, `ViewDataTest`, and `QueryDataTest` accept a string only; structure tests (`StructureTest`, `ViewStructureTest`, `QueryStructureTest`) also accept lists. |
| `should_exist`                      | boolean     | `True`  | No | Most tests | Whether the tested result should exist. For `elements`, `True` means required elements and `False` means banned elements. |
| `expected_value`                    | any         | `None`  | No | Data/query/function/structure tests | Expected value; can be a single value, `'NULL'`, numeric range/list, or list of strings depending on the test type. Structure tests compare it with the first field selected by `arguments` (required). |
| `expected_value_query`              | string      | `None`  | No | `DataTest`, `ViewDataTest`, `QueryDataTest`, `FunctionTest` | SQL query executed before the assertion; the first result cell becomes `expected_value`. |
| `where`                             | string      | `None`  | No | Data/query/function tests (not structure tests) | WHERE clause for filtering. SQL values use single quotes inside Python double quotes. |
| `join`                              | string      | `None`  | No | `DataTest`, `ViewDataTest`, `QueryDataTest` | JOIN clause. Currently one direct JOIN clause is supported. |
| `description`                       | string      | `None`  | No | All tests | Internal description; included in raw test response but not shown in final feedback. |
| `arguments`                         | list        | `None`  | No | Function/procedure/trigger tests, structure tests | Function/procedure arguments, trigger event manipulations, or `information_schema.columns` fields to select (e.g. `['is_nullable']`, `['COUNT(*)']`). Ignored by structure type checks. |
| `expected_type`                     | string      | `None`  | No | Structure tests | Expected column type: `'varchar'`, `'integer'`, `'float'`, `'text'`, or `'boolean'`. Requires a single `column_name`. |
| `expected_character_maximum_length` | int         | `None`  | No | Structure tests | Expected column maximum length for varchar columns. Checked only when `expected_type='varchar'`. |
| `expected_count`                    | int/list    | `None`  | No | `FunctionTest`, `ProcedureTest` | Expected row count. Numeric list/range behavior is implemented for `FunctionTest`; `ProcedureTest` uses exact count comparison. |
| `pre_query`                         | string      | `None`  | No | `ProcedureTest` | SQL to run before the procedure call. |
| `after_query`                       | string      | `None`  | **Yes** for `ProcedureTest` | `ProcedureTest` | SQL to run after the procedure call to verify results. |
| `custom_feedback`                   | string      | `None`  | No | Most tests | Custom feedback message. It is routed through the translation system and overrides default positive and negative feedback. |
| `query`                             | string      | `None`  | No | Internal | **Do not set manually** in normal tests; generated by test classes. |
| `constraint_name`                   | string      | `None`  | No | `ConstraintTest` | Constraint name. |
| `constraint_type`                   | string      | `None`  | No | `ConstraintTest` | Constraint type: `'PRIMARY KEY'`, `'FOREIGN KEY'`, `'UNIQUE'`, or `'CHECK'`. |
| `valid_row` | dict | `None` | Paired with `invalid_row` | `ConstraintTest` | Row PostgreSQL must accept when testing enforcement of a named, required `CHECK`. |
| `invalid_row` | dict | `None` | Paired with `valid_row` | `ConstraintTest` | Row PostgreSQL must reject for violating that same `CHECK` on the target table. |
| `number_of_parameters`              | int         | `None`  | No | `FunctionTest`, `ProcedureTest` | Expected number of function/procedure parameters. |
| `isMaterialized`                    | boolean     | `False` | No | `MaterialisedViewTest` | Whether the target view is materialized. Supports existence and column checks. |
| `action_timing`                     | string      | `None`  | No | `TriggerTest` | Trigger action timing: `'BEFORE'` or `'AFTER'`. |
| `elements`                          | str/list    | `None`  | No | `QueryStructureTest`, `ViewStructureTest`, `FunctionTest`, `ProcedureTest` | Required or banned SQL/source fragments. Controlled by `should_exist`. |
| `allow_extra_values`                | boolean     | `False` | No | `DataTest`, `ViewDataTest`, `QueryDataTest` | For value groups: allow result values that are not in `expected_value`. Cannot be combined with `check_order`. |
| `check_order`                       | boolean     | `False` | No | `DataTest`, `ViewDataTest`, `QueryDataTest` | For value groups: values must be returned in the given order. Requires `should_exist=True`. `QueryDataTest` orders by `test_id`. |
| `column_resolvers`                  | dict        | `None`  | No | `DataTest`, `ViewDataTest`, `QueryDataTest` | Maps each expected column name to fallback names, a regex pattern, and/or a 1-based column position. Resolution runs before the data query. |
| `llm_check`                         | boolean     | `False` | No | Most `TestDefinition` tests | Pre-runs the generated query and fails if row existence contradicts `should_exist`. |
| `debug`                             | string      | `None`  | No | Most tests, `ExecuteLayer` | Enables debug print output. Valid values are `'DEBUG'` and `'ALL'`. |

### Parameter Usage Patterns

#### String Handling

When writing WHERE clauses, remember:
- SQL values must be in single quotes: `'value'`
- Python strings use double quotes: `"..."`

**Example:**
```python
DataTest(
    name='users',
    where="email='admin@example.com'",  # SQL uses ' inside Python "
    points=15
)
```

**For columns with spaces or special characters:**
```python
QueryDataTest(
    name='query_test',
    where='"Title beginning"' + "='Dance'",  # Column name with spaces
    points=20
)
```

#### Expected Value Patterns

The following applies to `DataTest`, `ViewDataTest`, and `QueryDataTest`.

**Single Value:**
```python
expected_value=100
expected_value='admin@example.com'
expected_value='NULL'
```
The query must return exactly one row. No rows gives `test_query_returned_no_rows`; several rows give `test_query_returned_more_rows_than_expected` (use `where` to narrow the result). With `should_exist=False` the value must differ.

**Automatic type conversion:** expected values are converted to the types PostgreSQL returns, so they compare correctly:
```python
expected_value=144.4         # compared as Decimal('144.4') (numeric columns)
expected_value='2015-05-23'  # compared as a date
expected_value='10:00:00'    # compared as a time
expected_value='2015-05-23 10:00:00'  # compared as a datetime
```

**Numeric Range** (a list of exactly two numbers):
```python
expected_value=[100, 200]  # Value must be between 100 and 200 (inclusive)
```
With `should_exist=False` the value must be outside the range.

**Value Group** (a list of strings, or more than two numbers):
```python
expected_value=['active', 'pending', 'inactive']
```
- Every expected value must appear in the result. Feedback lists the missing values.
- By default the result may not contain other values; feedback lists the unexpected ones. Use `allow_extra_values=True` to permit extra values.
- With `should_exist=False`, none of the values may appear; feedback lists the ones found.

> A list of exactly two numbers is always treated as a range. A group of exactly two numbers cannot be expressed with `expected_value`; use `expected_value_query` (its results are always treated as a group) or two single-value tests.

**Ordered Group** (`check_order=True`):
```python
QueryDataTest(
    name='query_test',
    column_name='pealkiri',
    expected_value=['A', 'B', 'C'],
    check_order=True,
    points=10
)
```
Values must be returned in exactly this order; feedback lists the wrong positions. `check_order` requires `should_exist=True` and cannot be combined with `allow_extra_values`. `QueryDataTest` orders rows by the internal `test_id`, which keeps the submitted query's own row order. `DataTest` and `ViewDataTest` add no ordering, so PostgreSQL's row order applies.

#### Column Name Patterns

**Single Column:**
```python
column_name='email'
```

**Multiple Columns:**
```python
column_name=['email', 'username']  # Tests for multiple columns
```

Multiple-column checks are intended for structure tests: `StructureTest`, `ViewStructureTest`, and `QueryStructureTest`. `DataTest`, `ViewDataTest`, and `QueryDataTest` require `column_name` to be a single string.

#### Dynamic Expected Values

Use `expected_value_query` when the expected value should be computed from the database at runtime. The first cell of the query result becomes `expected_value`.

```python
DataTest(
    name='orders',
    column_name='COUNT(*)',
    expected_value_query='SELECT COUNT(*) FROM expected_orders',
    points=20
)
```

This is supported by `DataTest`, `ViewDataTest`, `QueryDataTest`, and `FunctionTest`.

#### Resolving Alternative Column Names

Use `column_resolvers` when the expected column name may differ from the name in the tested table, view, or query result. It maps each expected column name to a resolver configuration. The same resolver is used for `column_name` and for column references in `where`, written as `$expected_column`.

```python
DataTest(
    name='persons',
    column_name='birth_date',
    where="$birth_place = 'Tartu'",
    expected_value='1990-01-01',
    column_resolvers={
        'birth_date': {
            'fallbacks': ['synnkuupaev']
        },
        'birth_place': {
            'fallbacks': ['synnikoht']
        }
    },
    points=10
)
```

For this test, if the table contains `synnkuupaev` and `synnikoht` but not `birth_date` or `birth_place`, the generated query uses those actual column names:

```sql
SELECT synnkuupaev FROM persons WHERE (synnikoht = 'Tartu')
```

Each resolver can define one or more of the following options:

| Option | Example | Behavior |
|--------|---------|----------|
| `fallbacks` | `['synnkuupaev', 'synnipaev']` | Tries the listed actual column names in order and uses the first exact match. |
| `pattern` | `r'^birth_?.*date$'` | Matches column names with a case-insensitive, full-string regular expression. It is used only when exactly one column matches. |
| `position` | `3` | Uses the column at that 1-based ordinal position, if available. |

Resolution follows this priority:

1. If the expected name itself exists, it is always used.
2. Otherwise, fallback names are checked in list order.
3. If none match, the regex is tried. It must match exactly one available column; zero or multiple matches do not resolve it.
4. If no unique regex match is found, the configured position is tried.

For example, `{'birth_date': {'pattern': r'^birth_?.*date$'}}` can match `birthdate` or `birth_old_date` when that is the only matching column. If both columns are present, the pattern is ambiguous and will not choose either; configure an explicit fallback or position instead. Exact expected names take precedence over all resolver options, and configured fallback names take precedence over both pattern and position.

Only names in `column_name` and `$column_name` placeholders in `where` are resolved. The metadata lookup reads columns of the named object in the `public` schema, ordered by ordinal position. A `where` column that needs resolving must use the `$name` placeholder form; ordinary unmarked names are not interpreted as resolver keys.

#### Elements Checks

Use `elements` to require or ban SQL/source fragments. `should_exist=True` means the element is required; `should_exist=False` means it is banned.

```python
QueryStructureTest(
    name='query_test',
    elements='LIMIT',
    should_exist=False,
    title='Query must not use LIMIT',
    points=10
)
```

`elements` can be a string or list. Feedback names only the missing required elements or the banned elements that were found, in the order given. `QueryStructureTest` checks the definition of the generated `query_view`, `ViewStructureTest` checks the view's definition, and `FunctionTest`/`ProcedureTest` check `pg_proc.prosrc`.

For `ViewStructureTest` and `QueryStructureTest`, the definition is fetched once and each element is matched as a **case-insensitive, literal substring** (`'join'` matches `JOIN`; `_` and `%` are not wildcards). PostgreSQL stores view definitions in a normalized form, so match keywords and names rather than exact spacing or formatting.

#### Debug Mode

Most tests and `ExecuteLayer` support `debug='DEBUG'` or `debug='ALL'`.

- `DEBUG` prints the test title, generated query, result, and feedback debugging information. For structure element and column-list checks it prints the problematic elements or columns instead of the query result.
- `ALL` also prints the test object's configured fields, such as `name`, `column_name`, `expected_value`, `elements`, and `points`.
- SQL system errors print the exception and generated query when debug is enabled.

```python
StructureTest(
    name='users',
    column_name='email',
    debug='DEBUG',
    points=10
)
```

#### LLM Check

`llm_check=True` runs the generated query before the normal test execution and checks whether row existence matches `should_exist`. If the check fails, Silmused returns the `sys_fail.llm_check_fail` feedback message, or `custom_feedback` if one is provided.

```python
QueryStructureTest(
    name='query_test',
    elements='GROUP BY',
    should_exist=True,
    llm_check=True,
    custom_feedback='The query must use GROUP BY.',
    points=10
)
```

## Usage Patterns

### Database Testing Workflow

1. **Prepare Database:**
   ```bash
   pg_dump -U postgres mydatabase > mydb.sql
   ```

2. **Write Tests:**
   ```python
    from silmused.ChecksLayer import ChecksLayer
    from silmused import StructureTest, DataTest, ConstraintTest, TitleLayer
    
    tests = [
        TitleLayer('Homework 3'),
        ChecksLayer(
            title='Table Persons tests ',
            tests=[
                StructureTest(title='Does table Persons exists?',name='persons',points=30),
                DataTest(title='Does table Persons have correct rows of data?',name='persons',expected_value=17,points=20),
                ConstraintTest(title='Does the primary key exist?',name='persons',constraint_type='PRIMARY KEY',points=20),
                ConstraintTest(title='Does the unique constraint exist?',name='persons',constraint_type='UNIQUE',points=10),
            ]
        ),
        TitleLayer('Practical 3'),
        ChecksLayer(
            title='Table Clubs tests',
            tests=[
                StructureTest(title='Does column location exists?',name='clubs',column_name='location',points=30),
                DataTest(title='Is column location filled with data?',name='clubs',column_name='location',points=20),
                ]
        )
    ]
   ```

3. **Run Tests:**
   ```python
   runner = Runner(
       backup_file_path='mydb.sql',
       tests=tests,
       lang='en'
   )
   results = runner.get_results()
   print(results)
   ```

### Query Testing Workflow

1. **Prepare Database and Query:**
   - Database SQL file (for query execution context)
   - SQL query file (the query to test)

2. **Write Query Tests:**
   ```python
   from silmused import Runner, QueryStructureTest, QueryDataTest

   tests = [
       QueryStructureTest(
           name='query_test',  # Always 'query_test' for query tests
           column_name='Title',
           title='Query has Title column',
           points=20
       ),
       QueryDataTest(
           name='query_test',
           column_name='COUNT(*)',
           expected_value=10,
           title='Query returns 10 rows',
           points=30
       ),
       QueryDataTest(
           name='query_test',
           column_name='pealkiri',
           where="test_id=1",  # test_id is added automatically for row ordering
           expected_value="Madness of Love",
           title='First row is correct',
           points=30
       )
   ]
   ```

3. **Run Query Tests:**
   ```python
   with open('query.sql', 'r') as f:
       query_sql = f.read()

   runner = Runner(
       backup_file_path='database.sql',
       tests=tests,
       test_query='query',  # Enable query test mode
       query_sql=query_sql,
       lang='en'
   )
   results = runner.get_results()
   print(results)
   ```

### Command Line Interface

Silmused can be run from the command line:

**Database Tests:**
```bash
silmused <database_dump_file> <tests_file> <db_user> <hostname> <port> <db_password> <test_language> test '' <encoding>
```

**Example:**
```bash
silmused lahendus.sql tests.py postgres localhost 5432 postgresql en test '' UTF-8
```

**Query Tests:**
```bash
silmused <query_file> <tests_file> <db_user> <hostname> <port> <db_password> <test_language> query <query_test_database> <encoding>
```

**Example:**
```bash
silmused query.sql euro_kodu_3_2.py postgres localhost 5432 postgresql et query eurovisioon.sql UTF-8
```

**Note:** The tests file must include an array with the key `"tests"`:
```python
tests = [
    StructureTest(...),
    DataTest(...)
]
```

The final `<encoding>` argument is optional. When omitted, `encoding=None` is passed to Python file reading. Query mode reads `<query_file>` as the submitted SQL query and uses `<query_test_database>` as the database dump or SQL script that provides the execution context. Invalid dump files, empty query files, and invalid `test_query` values are reported through translated `sys_fail` messages.

### Complete Example

```python
from silmused import (
    Runner, ChecksLayer, StructureTest, DataTest, 
    ConstraintTest, FunctionTest, TitleLayer
)

tests = [
    TitleLayer('Database Structure'),
    
    ChecksLayer(
        title='Users table validation',
        tests=[
            StructureTest(name='users', title='Table exists', points=10),
            StructureTest(name='users', column_name='email', expected_type='varchar', expected_character_maximum_length=255, points=15),
            StructureTest(name='users', column_name='created_at', expected_type='text', points=10),
            ConstraintTest(name='users', constraint_type='PRIMARY KEY', points=20),
            ConstraintTest(name='users', constraint_type='UNIQUE', column_name='email', points=15),
            DataTest(name='users', column_name='COUNT(*)', expected_value=100, points=20),
            DataTest(name='users', where="email='admin@example.com'", expected_value='admin@example.com', column_name='email', points=10)
        ]
    ),
    
    TitleLayer('Functions'),
    
    FunctionTest(
        name='calculate_total',
        arguments=[100, 0.2],
        expected_value=120,
        number_of_parameters=2,
        title='Calculate total function works correctly',
        points=30
    )
]

runner = Runner(
    backup_file_path='database.sql',
    tests=tests,
    lang='en',
    encoding='UTF-8'
)

results = runner.get_results()
print(results)
```

## Output Format

### JSON Structure

`runner.get_results()` returns the `OK_V3` JSON string produced by [`Results`](#results).

```json
{
  "result_type": "OK_V3",
  "points": 85,
  "producer": "silmused 1.7.8",
  "finished_at": "2024-01-15T10:30:00Z",
  "tests": [
    {
      "title": "Users table exists",
      "status": "PASS",
      "feedback": ""
    },
    {
      "title": "Email column exists",
      "status": "FAIL",
      "feedback": "Wrong, expected to find column email in table users"
    },
    {
      "title": "Users table validation",
      "status": "FAIL",
      "checks": [
        {
          "title": "Table exists",
          "status": "PASS",
          "feedback": ""
        },
        {
          "title": "Email column exists",
          "status": "FAIL",
          "feedback": "Wrong, expected to find column email in table users"
        }
      ]
    }
  ]
}
```

### Points Calculation

The base score is `100 * earned_points / total_points`. The total includes the points available from regular tests, and the earned points come from the regular tests that pass. If the run contains test results and both point totals are zero, the base score is 100. An empty run scores 0. Silmused rounds the final score to the nearest integer after applying any penalties.

#### Percentage Penalties

Set `points=0` and `penalty_percent=10` to deduct 10 percentage points from the grade out of 100 when a test fails. A passing penalty test has no effect on the score. Penalty tests leave the regular point totals unchanged, whether they run on their own or inside a `ChecksLayer`.

```python
from silmused import StructureTest
from silmused.ChecksLayer import ChecksLayer

tests = [
    StructureTest(name='users', title='Users table exists', points=80),
    StructureTest(name='profiles', title='Profiles table exists', points=20),
    StructureTest(
        name='users', column_name='email', title='Email column exists',
        points=0, penalty_percent=10,
    ),
    ChecksLayer(
        title='Timestamp checks',
        tests=[
            StructureTest(
                name='users', column_name='created_at', title='Created-at column exists',
                points=0, penalty_percent=20,
            ),
        ],
    ),
]
```

Silmused adds the percentage points from all failed penalty tests and subtracts that total from the base score, with a minimum final score of 0. If the student earns 80 regular points in this example, the final score is 70 when only the 10-point penalty applies, 60 when only the 20-point penalty applies, and 50 when both apply (`80 - 10 - 20`). An assignment with a regular maximum of 120 uses the same deduction after scaling the grade to 100.

### Feedback System

Feedback messages are generated through the Translator system:
1. Test execution determines success/failure
2. Test type, test key, and feedback parameters are determined
3. Translator looks up message in locale file
4. Parameters are substituted into message template
5. List parameters are rendered with localized separators, such as `or` in English and `või` in Estonian
6. Custom feedback (if provided) overrides default positive and negative feedback

Most tests use positional feedback parameters (`$param1`, `$param2`, etc.). Some newer feedback entries use named parameters, especially `IndexTest`, `TriggerTest`, and `ProcedureTest`.

### Result Structure

- **Root Level:**
  - `result_type`: Always `"OK_V3"`
  - `points`: Percentage score (0-100)
  - `producer`: Version string (e.g., `"silmused 1.7.8"`)
  - `finished_at`: ISO 8601 timestamp
  - `tests`: Array of test results

- **Test Result:**
  - `title`: Test title
  - `status`: `"PASS"` or `"FAIL"`
  - `feedback`: Human-readable feedback message (empty for passing tests)
  - `checks`: (Optional) Nested results for ChecksLayer groups

- **System Failures:**
  - `exception_message`: Raw exception message for system failures
  - `status`: `"FAIL"` for system failures

## Translation System

### Overview

Silmused uses a JSON-based translation system located in `silmused/locale/`. Translation files are organized by test type and test key.

### Translation File Structure

```json
{
  "test_type": {
    "test_key": "Message template with $param1, $param2, etc.",
    ...
  },
  ...
}
```

Some templates use named placeholders instead of positional placeholders:

```json
{
  "trigger_test": {
    "trigger_exists_negative_feedback": "Wrong, trigger '$trigger_name' was not found"
  }
}
```

### Supported Languages

- **English** (`en`) - Default, located in `silmused/locale/en.json`
- **Estonian** (`et`) - Located in `silmused/locale/et.json`

### Test Types and Keys

Translation messages are organized by test type:

- `table_structure_test` - StructureTest messages
- `view_structure_test` - ViewStructureTest messages
- `table_data_test` - DataTest messages
- `view_data_test` - ViewDataTest messages
- `constraint_test` - ConstraintTest messages
- `function_test` - FunctionTest messages
- `procedure_test` - ProcedureTest messages
- `view_test` - MaterialisedViewTest messages
- `index_test` - IndexTest messages
- `trigger_test` - TriggerTest messages
- `query_structure_test` - QueryStructureTest messages

The three structure sections use the same keys (for example `column_should_exist_negative_feedback`, `column_expected_value_should_exist_negative_feedback`, `required_elements_positive_feedback`) with named parameters such as `$table_name`/`$view_name`, `$column_name`, `$property`, `$expected_value`, and `$elements`.
- `query_data_test` - QueryDataTest messages
- `sys_fail` - System error messages
- `custom_feedback` - Custom feedback wrapper

Newer feedback keys include required/banned `elements` messages for functions, procedures, views, materialized views, and query structure tests, plus expanded `sys_fail` messages for invalid dumps, empty query files, invalid test format, undefined database objects, ambiguous columns, round-function type errors, missing result indexes, and `llm_check` failures.

### Message Templates

Messages support parameter substitution using `$param1`, `$param2`, and so on. Named placeholders are also supported for messages that pass semantic parameter names.

**Example:**
```json
{
  "table_structure_test": {
    "column_should_exist_positive_feedback": "Correct, column '$column_name' was found in table '$table_name'",
    "column_should_exist_negative_feedback": "Wrong, expected to find column '$column_name' in table '$table_name', but it was not found"
  }
}
```

### Usage

Set the language when creating the Runner:

```python
runner = Runner(
    backup_file_path='database.sql',
    tests=tests,
    lang='et'  # Estonian feedback
)
```

### Custom Feedback

Every test supports `custom_feedback` parameter that overrides the default translated messages:

```python
DataTest(
    name='users',
    column_name='COUNT(*)',
    expected_value=100,
    custom_feedback='Expected exactly 100 users, but found a different number',
    points=20
)
```

When `custom_feedback` is provided, it replaces both positive and negative feedback messages.

Internally, custom feedback is routed through the `custom_feedback.custom_feedback` locale key, so custom messages participate in the same translation and formatting flow as default feedback.

## Development & Test Suite

Automated regression tests live in `automated-tests/`:

- `automated-tests/test_core/` - Unit tests for core classes such as `Runner`, `Results`, `Translator`, `ChecksLayer`, `ExecuteLayer`, `TitleLayer`, and `TestDefinition`. The [results tests](automated-tests/test_core/test_results.py) cover scoring, grouped checks, and feedback.
- `automated-tests/test_feedback/` - Feedback tests for every test type and system failure feedback.
- `automated-tests/integration/` - Integration-style tests using mocked PostgreSQL connections.

Run the test suite with pytest:

```bash
pytest automated-tests
```

Run focused subsets when developing feedback or integration behavior:

```bash
pytest automated-tests/test_feedback -v
pytest automated-tests/integration -v
```

Example test cases are no longer fully bundled as normal tracked files. The `silmused/test_cases` path is managed as a Git submodule backed by the private `silmused-test-cases` repository. After cloning, initialize submodules if you need those examples:

```bash
git submodule update --init
```

## Best Practices

1. **Always use lowercase for table/column names** - Silmused expects lowercase names
2. **Use descriptive titles** - They appear in test results and help debugging
3. **Group related tests** - Use `ChecksLayer` to organize tests logically
4. **Set appropriate points** - Total points typically sum to 100 for percentage scoring
5. **Use `description` for internal notes** - Not shown in feedback, useful for documentation
6. **Test incrementally** - Start with structure tests, then data tests
7. **Handle edge cases** - Test both positive (`should_exist=True`) and negative (`should_exist=False`) cases
8. **Use string concatenation for complex WHERE clauses** - When dealing with column names containing spaces or special characters
9. **For query tests, always use `name='query_test'`** - This is the automatically created table name
10. **Use `test_id` for row ordering in query tests** - The `test_id` column is automatically added for row ordering
11. **Use `elements` sparingly** - It is best for checking required or banned SQL constructs, not for validating complete query correctness
12. **Use `debug='DEBUG'` while developing tests** - Remove or disable debug output before production grading runs
13. **Use `expected_value_query` for dynamic fixtures** - Prefer it when expected values depend on the imported database state

## Troubleshooting

### Common Issues

**Problem:** Tests fail with "table not found"
- **Solution:** Ensure table names are lowercase in tests

**Problem:** Query tests not working
- **Solution:** Make sure `test_query='query'` and `query_sql` is set, and use `name='query_test'` for all query tests

**Problem:** Encoding errors
- **Solution:** Specify `encoding='UTF-8'` when loading SQL files with special characters

**Problem:** Database connection fails
- **Solution:** Check database credentials, host, port, and ensure PostgreSQL is running

**Problem:** Expected value not matching
- **Solution:** Check data types - use string conversion for comparisons if needed

**Problem:** Procedure tests fail
- **Solution:** Ensure `after_query` is provided (required for procedure tests)

**Problem:** Constraint tests not finding constraints
- **Solution:** Check constraint names and types - they must match exactly (case-sensitive)

**Problem:** Query/view/function/procedure element checks give unexpected failures
- **Solution:** Remember that `should_exist=True` means required elements and `should_exist=False` means banned elements. Lists are checked item by item.

**Problem:** `column_name` lists fail in data tests
- **Solution:** `DataTest`, `ViewDataTest`, and `QueryDataTest` expect a single string column name. Use `column_resolvers` to map expected names to acceptable alternatives.

**Problem:** Need to inspect generated SQL or raw results
- **Solution:** Add `debug='DEBUG'` or `debug='ALL'` to the test while developing.

**Problem:** LLM check fails with unfair-solution feedback
- **Solution:** Verify that `llm_check=True` is intentional and that the generated query returns rows when `should_exist=True`, or no rows when `should_exist=False`.

## Additional Resources

- Review `demo.py`, `query_demo.py`, and `demo_test_cases.py` for complete working examples
- Review `automated-tests/` for feedback, core, and integration regression tests
