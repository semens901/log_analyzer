"""Legacy synthetic demo data for the LogAnalyzer GUI (no longer used).

The application now loads real JSONL data (``examples/sample.jsonl``). This module
is retained only for reference / manual UI experiments. Everything here is fake;
no real log files or personal data are used.
"""
from typing import Any, Dict, List

DEMO_FILE_INFO: Dict[str, str] = {
    "name": "sample.jsonl",
    "path": "~/logs/sample.jsonl",
    "view_mode": "Structured view",
}

# Static, hand-written demo figures (no statistics are actually computed).
DEMO_SUMMARY: Dict[str, Any] = {
    "total": 20,
    "DEBUG": 5,
    "INFO": 8,
    "WARNING": 3,
    "ERROR": 3,
    "CRITICAL": 1,
}

# Legacy sample records (not loaded by the application anymore).
DEMO_RECORDS: List[Dict[str, Any]] = [
    {"timestamp": "2026-11-28T10:14:58.010", "level": "DEBUG", "logger": "cache.manager",
     "message": "Cache initialized with 256 entries", "thread": "main"},
    {"timestamp": "2026-11-28T10:14:59.245", "level": "DEBUG", "logger": "config.loader",
     "message": "Looked up environment variable LOG_LEVEL", "thread": "main"},
    {"timestamp": "2026-11-28T10:15:00.512", "level": "INFO", "logger": "app.startup",
     "message": "Configuration loaded", "thread": "main"},
    {"timestamp": "2026-11-28T10:15:01.108", "level": "INFO", "logger": "app.startup",
     "message": "LogAnalyzer started in development mode", "thread": "main"},
    {"timestamp": "2026-11-28T10:15:02.331", "level": "DEBUG", "logger": "http.client",
     "message": "Outgoing request prepared", "thread": "worker-1"},
    {"timestamp": "2026-11-28T10:15:03.660", "level": "INFO", "logger": "auth.service",
     "message": "User authentication successful", "thread": "worker-1",
     "context": {"user": "alice", "method": "password", "roles": ["admin", "developer"]},
     "tags": ["auth", "security"]},
    {"timestamp": "2026-11-28T10:15:04.902", "level": "INFO", "logger": "http.server",
     "message": "Request processing started", "thread": "worker-2",
     "context": {"method": "GET", "path": "/api/items", "remote_addr": "10.0.0.14"}},
    {"timestamp": "2026-11-28T10:15:05.333", "level": "ERROR", "logger": "database.connection",
     "message": "Failed to connect to database", "thread": "worker-2",
     "context": {"host": "localhost", "port": 5432, "retry": 3},
     "tags": ["database", "connection", "error"]},
    {"timestamp": "2026-11-28T10:15:06.117", "level": "INFO", "logger": "http.server",
     "message": "Request processing finished", "thread": "worker-2",
     "context": {"status": 200, "duration_ms": 214}},
    {"timestamp": "2026-11-28T10:15:07.480", "level": "WARNING", "logger": "http.server",
     "message": "Slow response detected: 1240 ms", "thread": "worker-3",
     "context": {"duration_ms": 1240, "threshold_ms": 1000, "path": "/api/report"},
     "tags": ["performance", "http"]},
    {"timestamp": "2026-11-28T10:15:08.760", "level": "ERROR", "logger": "http.client",
     "message": "Request timeout", "thread": "worker-3",
     "context": {"url": "https://service.local/api", "timeout_ms": 30000}},
    {"timestamp": "2026-11-28T10:15:09.870", "level": "DEBUG", "logger": "auth.token",
     "message": "Token validation cache hit", "thread": "worker-1"},
    {"timestamp": "2026-11-28T10:15:11.275", "level": "INFO", "logger": "cache.manager",
     "message": "Cache warm-up completed", "thread": "main",
     "context": {"entries": 256, "duration_ms": 87}},
    {"timestamp": "2026-11-28T10:15:12.905", "level": "WARNING", "logger": "worker.pool",
     "message": "Worker pool utilization at 85%", "thread": "main",
     "context": {"active": 17, "capacity": 20}},
    {"timestamp": "2026-11-28T10:15:14.888", "level": "ERROR", "logger": "config.loader",
     "message": "Missing required configuration key 'db.host'", "thread": "main",
     "context": {"section": "database", "key": "db.host"}},
    {"timestamp": "2026-11-28T10:15:16.230", "level": "WARNING", "logger": "auth.token",
     "message": "Token will expire in 5 minutes", "thread": "worker-1",
     "context": {"user": "alice", "expires_in_s": 300}},
    {"timestamp": "2026-11-28T10:15:18.004", "level": "DEBUG", "logger": "worker.pool",
     "message": "Worker thread picked up task id=42", "thread": "worker-4"},
    {"timestamp": "2026-11-28T10:15:19.540", "level": "INFO", "logger": "database.connection",
     "message": "Database connection established", "thread": "worker-2",
     "context": {"host": "localhost", "port": 5432, "pool_size": 10, "latency_ms": 12},
     "tags": ["database", "connection"]},
    {"timestamp": "2026-11-28T10:15:20.115", "level": "INFO", "logger": "scheduler.jobs",
     "message": "Scheduled job 'cleanup' registered", "thread": "main",
     "context": {"job": "cleanup", "interval_s": 3600}},
    {"timestamp": "2026-11-28T10:15:21.123", "level": "CRITICAL", "logger": "app.runtime",
     "message": "Unhandled exception in request handler", "thread": "worker-2",
     "context": {"exception": "ValueError", "request_id": "a1b2c3",
                 "trace": ["handler.py:52 in process", "router.py:18 in dispatch"]},
     "tags": ["runtime", "critical", "exception"]},
]
