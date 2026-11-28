"""Entry point for the LogAnalyzer application.

Running ``python -m loganalyzer`` loads ``examples/sample.jsonl`` by default and
opens the Tkinter interface. If the GUI toolkit is missing, a short diagnostic
message is printed instead of a traceback.
"""
import sys


def _run() -> int:
    """Start the application and return a process exit code."""
    try:
        from loganalyzer.application import run

        run()
    except ImportError as exc:  # GUI toolkit / dependencies unavailable.
        sys.stderr.write(
            "LogAnalyzer could not start (GUI toolkit or dependencies missing).\n"
            "Details: %s\n" % exc
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(_run())

