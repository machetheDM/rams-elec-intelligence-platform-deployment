"""Every audit line must come out, as JSON, with a UTC time.

The date format once used %f, which time.strftime does not know: on Windows it raised, and
logging swallowed the whole line. Nothing failed; the audit trail was just empty.
"""

import json
import logging
from datetime import datetime, timezone

from security.logging.security_logger import _json_formatter


def test_audit_line_is_json_with_utc_time():
    record = logging.LogRecord("security.audit", logging.INFO, __file__, 1, '{"a": 1}', None, None)
    line = json.loads(_json_formatter.format(record))
    stamp = datetime.strptime(line["timestamp"], "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=timezone.utc)
    assert abs((datetime.now(timezone.utc) - stamp).total_seconds()) < 60
    assert line["message"] == {"a": 1}
