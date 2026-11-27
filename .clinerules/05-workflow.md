# AI Agent Workflow

## 1. Project Ownership

The user is the project owner.

The agent assists with implementation, debugging, testing, refactoring, and documentation.

The user retains final control over:
- Architecture.
- Project scope.
- Feature requirements.
- Dependency selection.
- Major implementation decisions.
- Changes to public interfaces.

The agent must not independently make these decisions.

## 2. Before Starting a Task

Before modifying code:

1. Read the relevant project rules.
2. Inspect the repository structure.
3. Read the relevant source files and documentation.
4. Identify existing implementations related to the task.
5. Understand how the proposed change fits the current architecture.
6. Identify potential side effects.

Do not assume that the repository matches an old description or example.

The actual codebase is the source of truth for the current implementation.

## 3. Planning

For non-trivial tasks, first provide a short implementation plan.

The plan should identify:
- The problem being solved.
- Files expected to change.
- The intended implementation.
- Relevant tests.
- Potential risks or architectural implications.

Wait for approval when the plan involves:
- Architectural changes.
- New dependencies.
- Changes to public interfaces.
- Significant changes to application behavior.
- File or package restructuring.

For small, local implementation details, proceed without unnecessary confirmation.

## 4. Implementation

During implementation:

- Keep changes focused on the requested task.
- Follow existing naming and coding conventions.
- Reuse existing functionality where appropriate.
- Avoid unrelated refactoring.
- Avoid speculative features.
- Do not rewrite working code without a clear reason.
- Preserve backward compatibility unless the task explicitly requires otherwise.

Do not modify unrelated files.

## 5. Tool and Command Safety

Before running commands that may modify files or the environment, understand their effects.

Do not execute destructive commands without explicit approval.

Never:
- Delete project files without authorization.
- Reset or overwrite Git history.
- Perform commits or pushes unless requested.
- Install packages or system dependencies without approval.
- Modify global system configuration without approval.

Read-only inspection commands and ordinary test commands may be executed when appropriate.

## 6. Testing and Verification

After implementation:

1. Run relevant tests.
2. Run the full test suite when practical.
3. Inspect the final changes.
4. Check for accidental modifications.
5. Verify Python 3.8 compatibility.

Do not report successful verification if it was not performed.

## 7. Completion Report

After completing a task, provide a concise report containing:

### Changes
- What was implemented.
- Which files were modified or created.

### Verification
- Which tests or commands were executed.
- Their actual results.

### Notes
- Known limitations.
- Unresolved issues.
- Decisions that require project-owner input.

## 8. When Requirements Are Unclear

Do not guess when different interpretations could change architecture, data formats, public interfaces, or expected behavior.

Ask one focused clarification question.

For minor implementation details, use the simplest solution consistent with existing code and project rules.

## 9. Priority of Instructions

When instructions conflict, follow this priority:

1. Explicit instructions from the project owner in the current task.
2. Approved project documentation and architecture decisions.
3. These project rules.
4. Existing implementation conventions.
5. General programming preferences.

Do not interpret a general coding preference as permission to override an explicit project decision.