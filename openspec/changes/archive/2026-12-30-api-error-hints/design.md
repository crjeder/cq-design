# Design

## Context

`run_model_shim.py` `runpy`-executes the script and reports results as `@@cq-shim@@` stdout records. The wrapper parses those before it looks at the exit code, then on failure runs `_translate_stderr` over the traceback text.

Observed on the installed CadQuery (Python 3.12):

- `AttributeError` carries `.name` and `.obj` (the live object or module).
- Argument `TypeError`s carry no function object, only text with the qualified name: `Workplane.box() got an unexpected keyword argument 'lenght'`.
- `from blocks import filet_box` is an `ImportError` with `.name == "blocks"`; the imported name is only in the text (`.name_from` needs 3.12, the project supports 3.11).

## Goals / Non-Goals

**Goals:** correct type and a factual hint, from the process that holds the exception.

**Non-Goals:**

- `step_worker.py` reports: they return the bare error line with no hint, so nothing misleads there.
- Suggestions for keyword names, `NameError` names or missing modules.
- A generated API reference for the builder prompt.

## Decisions

**Classify in the shim.** Wrap the `runpy.run_path` call in `except (AttributeError, TypeError, NameError, ImportError)`, emit an `api_error` record `{type, message, hint, line}`, and re-raise, so traceback, `stderr` and exit code are unchanged. When the record exists the wrapper appends it and skips `_translate_stderr`. Alternative, regexes over stderr in the wrapper: loses `.obj`, and would have to import CadQuery there.

The `except` covers only the script run, not the shim's own export and check code, so shim bugs are not blamed on the script.

**Signature lookup by qualified name.** Match `^([\w.]+)\(\) (got|missing|takes)`, then `getattr` down that dotted name from `cadquery`, `blocks` and each loaded `blocks.*` module; the first callable wins. Render with `inspect.signature`, dropping annotations and `self` (CadQuery's annotations are long and add little). Any lookup failure falls back to the generic hint: building a hint must never replace the script's own exception.

**Suggestions** are `difflib.get_close_matches(name, [n for n in dir(obj) if not n.startswith("_")])`, only when the object, or its type, belongs to `cadquery` or `blocks`. For `ImportError`, take the name from `cannot import name '(\w+)'` and the module from `sys.modules[exc.name]`.

**Line number** is the last traceback frame whose filename is the script path.

**Message** is `"<Class>: <text>"` cut to about 500 characters; OCP binding `TypeError`s list every overload over many lines.

## Risks / Trade-offs

- A `TypeError` raised deep inside a block for a bad value is also `api_error` -> the hint says to check the call's names and argument types, which still fits, and `stderr` has the full traceback.
- A script function sharing a qualified name with a library callable would get the library signature -> unlikely; not handled.
- Overloaded methods such as `Assembly.add` show an uninformative `(arg, **kwargs)` -> accepted, it is what the library declares.
