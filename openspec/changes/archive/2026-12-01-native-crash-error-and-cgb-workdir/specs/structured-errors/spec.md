## ADDED Requirements

### Requirement: Unexplained non-zero exits are reported as native_crash

When the model subprocess exits non-zero and no other typed error was produced from its
stderr, the wrapper SHALL append an error of type `native_crash` whose message includes the
return code and whose hint tells the author to apply fillets per prism before union.

#### Scenario: Process dies without a traceback
- **WHEN** the model subprocess exits with a non-zero code and empty stderr
- **THEN** `errors` contains one entry of type `native_crash` and `success` is false

#### Scenario: Known exception present
- **WHEN** stderr contains a recognized OCC exception
- **THEN** no `native_crash` entry is added

### Requirement: Solid-count probe hint names edge-only contact

The `probe_failed` hint SHALL state that a solid count above 1 can come from features that
touch only along an edge, and that overlapping the parent body by at least 0.1 mm fuses them.

#### Scenario: Hint content
- **WHEN** a `probe_failed` error is emitted
- **THEN** its hint mentions edge-only contact and the 0.1 mm overlap
