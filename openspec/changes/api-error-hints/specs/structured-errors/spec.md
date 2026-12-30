# Spec Delta

## ADDED Requirements

### Requirement: Python API errors are reported as api_error
When a model script fails with `AttributeError`, `TypeError`, `NameError` or `ImportError` (subclasses included), the wrapper SHALL report one entry with `type: "api_error"`, `message` (exception class and text), a `hint` that does not attribute the failure to geometry, and `line` (the script line, when known). It SHALL NOT also report `occ_exception`. The traceback SHALL stay in `stderr`.

#### Scenario: Error in the script's own code
- **WHEN** line 3 of the script adds `None` to an integer
- **THEN** `errors` contains one `api_error` entry with `line: 3`, no `occ_class`, and a hint about names and argument types

#### Scenario: OCC exception is unaffected
- **WHEN** the script raises an OCC kernel exception or a `cq-verify` RuntimeError
- **THEN** `errors` holds the same typed entry as before and no `api_error`

### Requirement: A misspelled cadquery or blocks name gets suggestions
When the missing attribute or imported name belongs to a `cadquery` or `blocks` object or module, the `hint` SHALL name the closest existing public names, if any are close.

#### Scenario: Misspelled Workplane method
- **WHEN** the script calls `cq.Workplane().extrud(1)`
- **THEN** the `api_error` hint names `extrude`

#### Scenario: Misspelled block import
- **WHEN** the script runs `from blocks import filet_box`
- **THEN** the `api_error` hint names `fillet_box`

#### Scenario: No close name
- **WHEN** the missing name resembles no existing name
- **THEN** an `api_error` entry is still reported, with the generic hint

### Requirement: A bad cadquery or blocks call gets the real signature
When a call to a `cadquery` or `blocks` function or method fails on its arguments (unexpected keyword, missing argument, too many arguments, duplicate value), the `hint` SHALL contain that callable's name and actual parameter list with defaults, read from the installed library.

#### Scenario: Wrong keyword
- **WHEN** the script calls `cq.Workplane().box(1, 1, lenght=2)`
- **THEN** the `api_error` hint contains `Workplane.box(` and the parameters `length`, `width`, `height`

#### Scenario: Callable not from cadquery or blocks
- **WHEN** the script calls its own function with an unknown keyword
- **THEN** the entry is `api_error` with the generic hint
