"""Generate small synthetic JSONL files used by schema/table unit tests.

Run from anywhere:  python examples/generate_log_samples.py
Files are written to ``examples/test_logs/``.
"""
import json
from pathlib import Path

OUTPUT_DIR = Path(__file__).resolve().parent / "test_logs"


def write_sample(name, records, extra_lines=()):
    """Write one JSONL sample file and return its path."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUTPUT_DIR / name
    with path.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
        for line in extra_lines:
            handle.write(line + "\n")
    return path


def main():
    levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]

    write_sample("homogeneous.jsonl", [
        {"timestamp": "2026-11-28T10:00:0%d.000" % index, "level": level,
         "logger": "app.%d" % index, "message": "message %d" % index,
         "thread": "worker-%d" % (index % 3)}
        for index, level in enumerate(levels)
    ])

    write_sample("aliases.jsonl", [
        {"@timestamp": "2026-11-28T11:00:0%d.000" % index, "severity": level,
         "service": "svc-%d" % index, "msg": "aliased message %d" % index,
         "host": "host-%d" % (index % 2), "status": 200 + index}
        for index, level in enumerate(["INFO", "WARN", "ERR", "FATAL", "INFO"])
    ])

    write_sample("heterogeneous.jsonl", [
        {"timestamp": "2026-11-28T12:00:00.000", "level": "INFO", "message": "base"},
        {"timestamp": "2026-11-28T12:00:01.000", "level": "ERROR", "message": "no logger"},
        {"timestamp": "2026-11-28T12:00:02.000", "level": "WARNING",
         "message": "rare key", "error_code": "E42"},
        {"timestamp": "2026-11-28T12:00:03.000", "level": "DEBUG",
         "message": "with context", "context": {"host": "localhost", "port": 5432},
         "tags": ["db", "slow"]},
        {"timestamp": "2026-11-28T12:00:04.000", "level": "CRITICAL",
         "message": "with retry", "retry": 3},
        {"timestamp": None, "level": "INFO", "message": "null timestamp"},
        {"timestamp": "2026-11-28T12:00:06.000", "level": None, "message": "null level"},
    ])

    write_sample("mixed_types.jsonl", [
        {"timestamp": "2026-11-28T13:00:00.000", "level": "INFO", "value": 1, "flag": True},
        {"timestamp": "2026-11-28T13:00:01.000", "level": "INFO", "value": "one", "flag": False},
        {"timestamp": "2026-11-28T13:00:02.000", "level": "INFO", "value": None, "flag": None},
        {"timestamp": "2026-11-28T13:00:03.000", "level": "INFO", "value": 1.5},
    ])

    write_sample("nested.jsonl", [
        {"timestamp": "2026-11-28T14:00:00.000", "level": "ERROR", "message": "nested",
         "context": {"request": {"id": "abc", "path": "/api"}, "retry": [1, 2, 3]},
         "tags": ["a", "b"]},
    ])

    write_sample("sensitive.jsonl", [
        {"timestamp": "2026-11-28T15:00:00.000", "level": "INFO", "message": "login",
         "password": "secret", "token": "abc123", "authorization": "Bearer xyz"},
    ])

    write_sample("unicode.jsonl", [
        {"timestamp": "2026-11-28T16:00:00.000", "level": "INFO",
         "message": "Привет, мир — юникод", "logger": "тест"},
    ])

    write_sample("many_keys.jsonl", [
        {"timestamp": "2026-11-28T17:00:0%d.000" % index, "level": "INFO",
         "message": "m%d" % index,
         **{"k%d" % key: key * 10 + index for key in range(12)}}
        for index in range(6)
    ])

    write_sample("malformed.jsonl", [
        {"timestamp": "2026-11-28T18:00:00.000", "level": "INFO", "message": "valid"},
    ], extra_lines=[
        '{"timestamp": "2026-11-28T18:00:01.000", "level": "ERROR",',
        "not a json line",
        "[1, 2, 3]",
        "",
    ])

    write_sample("empty.jsonl", [])
    print("wrote samples to", OUTPUT_DIR)


if __name__ == "__main__":
    main()