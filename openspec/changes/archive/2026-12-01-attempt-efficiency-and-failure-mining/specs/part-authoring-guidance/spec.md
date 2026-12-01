## ADDED Requirements

### Requirement: Run environment facts trace to counted failures
When the part prompt `prompts/part.md` carries a "### Run environment facts" block, the
block SHALL sit directly before "### Contract rules", and each line in it SHALL be
followed by an HTML comment naming the error type it addresses, its failed-record count
and part count from `log.py attempt stats`, and the date of that count. A fact SHALL be
added only for an error type with at least 3 occurrences in at least 2 parts, and only
when `script_lint.py` cannot flag the class deterministically; a class lint can flag
SHALL become a lint rule instead.

#### Scenario: Block renders in the builder prompt
- **WHEN** the part prompt is rendered for any eval case
- **THEN** the output contains "### Run environment facts" before "### Contract rules"

#### Scenario: Each fact carries its count
- **WHEN** `prompts/part.md` is read
- **THEN** every line in the facts block is followed by a comment of the form
  `<!-- <type>: <count> fails / <parts> parts, <YYYY-MM-DD> -->`
