# Architecture Rules

## 1. General Principles

LogAnalyzer must follow a modular, layered architecture.

Each module must have a clearly defined responsibility.

Avoid:
- Mixing file access with business logic.
- Mixing business logic with presentation.
- Circular imports.
- Duplicating the same processing logic in multiple modules.
- Introducing abstractions without a clear practical purpose.

## 2. Architectural Layers

The intended logical layers are:

### Application

Responsible for coordinating application components and controlling the execution flow.

Application code may depend on Core, Data Access, Models, and Presentation.

It must not contain low-level JSON parsing or file-reading implementations.

### Data Access

Responsible for reading input files and providing data to the rest of the application.

Responsibilities:
- Opening and closing files.
- Sequential reading.
- Providing lazy iterators over input records.
- Handling file-related errors.
- Preserving information about malformed input records.

Data Access must not contain filtering, statistical analysis, or presentation logic.

### Core

Contains the main application logic.

Responsibilities:
- Parsing and validating log records.
- Filtering records.
- Searching records.
- Calculating statistics.
- Applying business rules.

Core must not depend on Presentation.

Core must not directly manage terminal output or user-interface elements.

### Models

Contains shared data structures used by different application layers.

Examples:
- LogEntry.
- ReadResult.
- ParsingResult.
- StatisticsResult.

Models must not depend on Application or Presentation.

Prefer explicit data structures over unstructured dictionaries when a stable model is justified.

Do not force every JSON object into a rigid schema: input records may have different structures.

### Presentation

Responsible for displaying application data to the user.

It may contain:
- Output formatting.
- Terminal interaction.
- Future graphical or text-based interfaces.

Presentation must not implement file-reading or business logic.

### Utils

Contains small, reusable helper functions.

Do not use Utils as a place for unrelated application logic.

## 3. Dependency Direction

Follow this general dependency direction:

Application -> Core -> Models

Application -> Data Access

Application -> Presentation

Data Access -> Models

Core -> Models

Presentation -> Models

The exact dependency graph may evolve, but avoid circular dependencies and keep Core independent of Presentation.

## 4. Existing Project Structure

Before creating or moving files, inspect the actual repository structure.

The following is a logical reference, not permission to restructure the repository:

- `src/log_analyzer/` — application source code.
- `data_access/` — input and file-reading components.
- `core/` — parsing, filtering, searching, and analysis.
- `models/` — shared data structures.
- `presentation/` — user-facing output.
- `utils/` — reusable helpers.
- `tests/` — automated tests.
- `docs/` — architecture and development documentation.
- `examples/` — synthetic example data.

Do not rename packages, move modules, or reorganize directories without approval.

## 5. Extensibility

The architecture should allow future presentation interfaces to be added without rewriting Core or Data Access.

New functionality should be implemented in the layer that owns its responsibility.

Before introducing a new architectural abstraction, explain:
- What problem it solves.
- Why the existing structure is insufficient.
- What complexity it introduces.

Obtain approval for architectural changes.