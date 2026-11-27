# Security and Data Handling Rules

## 1. Log Files Are Untrusted Input

Treat all input log files as untrusted data.

Log records may contain:
- API keys.
- Access tokens.
- Passwords.
- Session identifiers.
- Personal information.
- Internal URLs and infrastructure details.
- Arbitrary user-generated text.

Never assume that log contents are safe or well-formed.

## 2. Data Privacy

Do not:
- Send log contents to external services.
- Upload log files to external websites.
- Include real log records in public examples.
- Copy sensitive values into documentation or test fixtures.
- Expose secrets in debug output unnecessarily.

Use synthetic data when creating examples or tests.

## 3. File Safety

Original input files must be treated as read-only.

The application must not:
- Modify input files.
- Delete input files.
- Overwrite input files.
- Rename input files.

Any future export or transformation functionality must write to a separately specified destination.

Do not perform destructive file operations without explicit authorization.

## 4. Path Handling

Validate user-provided paths where appropriate.

Do not assume that paths exist or point to regular files.

Handle permission errors and invalid paths explicitly.

Avoid unsafe temporary-file handling.

## 5. External Communication

Do not introduce network requests or external services unless explicitly approved.

The application is primarily a local log-processing tool.

Do not add telemetry, analytics, or automatic data uploads.

## 6. Secrets

Never hardcode credentials, tokens, or passwords.

Never request actual credentials from the user when they are not necessary for the task.

If sensitive data is accidentally exposed in source code or documentation, report it and propose a safe remediation.