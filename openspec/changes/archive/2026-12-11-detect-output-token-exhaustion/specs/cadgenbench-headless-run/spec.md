## ADDED Requirements

### Requirement: Runner reports an output-token stop with its source

When a fixture's `claude -p` result envelope shows that the run ended because it ran out
of output tokens, the runner SHALL print an error that names the fixture, states that the
output token limit was reached (so any script it wrote may be truncated), and names the
envelope field and value that signalled it. The runner SHALL NOT treat this as a usage
limit: it SHALL continue with the next fixture.

#### Scenario: Envelope signals output-token exhaustion
- **WHEN** a fixture's envelope carries the output-token-limit signal
- **THEN** stderr names the fixture, says the output token limit was reached, and quotes the signalling field and value
- **AND** the runner proceeds to the next fixture

#### Scenario: Ordinary error is unchanged
- **WHEN** the envelope has `is_error` true for another reason, or a usage-limit message
- **THEN** the existing error and usage-limit handling applies and no output-token message is printed

#### Scenario: Clean run
- **WHEN** the envelope carries no output-token-limit signal
- **THEN** no output-token message is printed
