# Name: Harshal
# Roll Number / ERP: RU-25-10559
# Unit: Unit 4
# Question: Q 4.1 - Multi-File Log Analyzer & Report Generator

"""Multi-file server log generator, text metrics analyzer, and audit logger."""

import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE_DIR = Path(__file__).resolve().parent
LOG_PATH = BASE_DIR / "server.log"
REPORT_PATH = BASE_DIR / "report.txt"
AUDIT_PATH = BASE_DIR / "audit.txt"

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "in",
    "into", "is", "it", "of", "on", "or", "over", "that", "the", "to",
    "was", "were", "with", "after", "before", "info", "warning", "error",
}

SAMPLE_LOG_LINES = [
    "2026-12-17 08:00:05 INFO Application server startup initiated on port 8080",
    "2026-12-17 08:00:12 INFO Database connection pool initialized successfully",
    "2026-12-17 08:01:40 INFO User authentication service connected to cache cluster",
    "2026-12-17 08:03:18 WARNING High memory latency detected on cache node alpha",
    "2026-12-17 08:04:55 INFO Scheduled backup job started for database shard one",
    "2026-12-17 08:06:10 ERROR Database connection timeout occurred during user query",
    "2026-12-17 08:07:22 WARNING Retry attempt one triggered for database connection",
    "2026-12-17 08:07:45 INFO Database connection restored after brief timeout",
    "2026-12-17 08:09:11 INFO User authentication token verified for session gateway",
    "2026-12-17 08:11:03 ERROR Payment gateway timeout while processing checkout request",
    "2026-12-17 08:12:48 WARNING Cache eviction rate exceeded threshold on cache node",
    "2026-12-17 08:14:20 INFO Request routing table synchronized across worker nodes",
    "2026-12-17 08:16:02 INFO Scheduled backup job completed without checksum errors",
    "2026-12-17 08:18:34 ERROR Authentication service failed due to expired certificate",
    "2026-12-17 08:19:15 WARNING Fallback authentication service activated for gateway",
    "2026-12-17 08:21:00 INFO Renewed certificate deployed to authentication service",
    "2026-12-17 08:23:44 INFO Database query cache warm-up completed for analytics",
    "2026-12-17 08:25:19 WARNING Slow database query detected on analytics service",
    "2026-12-17 08:27:08 ERROR Storage service connection refused by replica host",
    "2026-12-17 08:28:50 WARNING Disk utilization reached eighty percent on storage node",
    "2026-12-17 08:30:12 INFO Storage service reconnected to primary replica host",
    "2026-12-17 08:32:41 INFO Health check endpoint returned status healthy for gateway",
    "2026-12-17 08:35:05 ERROR Cache cluster synchronization timeout during peak traffic",
    "2026-12-17 08:36:30 WARNING Traffic rate limiter throttled burst request stream",
    "2026-12-17 08:38:19 INFO Cache cluster synchronization recovered for all shards",
    "2026-12-17 08:40:00 INFO Metrics exporter pushed telemetry snapshot to dashboard",
    "2026-12-17 08:42:14 WARNING Connection pool near capacity during report generation",
    "2026-12-17 08:45:00 INFO Daily server diagnostics completed with zero pending alerts",
]


def generate_server_log(path: Path) -> None:
    """Create sample server.log using explicit write ('w') mode."""
    with open(path, mode="w", encoding="utf-8") as log_file:
        for line in SAMPLE_LOG_LINES:
            log_file.write(line + "\n")


def extract_meaningful_words(message: str) -> list[str]:
    """Extract lowercase alphabetic tokens >= 3 chars excluding stopwords."""
    cleaned_words: list[str] = []
    for raw in message.split():
        token = raw.strip(".,:;!?()[]{}\"'").lower()
        if len(token) >= 3 and token.isalpha() and token not in STOPWORDS:
            cleaned_words.append(token)
    return cleaned_words


def analyze_log_file(path: Path) -> dict[str, object]:
    """Read server.log using explicit read ('r') mode and compute log statistics."""
    total_lines = 0
    total_words = 0
    total_chars = 0
    severity_counts = {"INFO": 0, "WARNING": 0, "ERROR": 0}
    word_freq: Counter[str] = Counter()

    with open(path, mode="r", encoding="utf-8") as log_file:
        for line in log_file:
            total_lines += 1
            total_chars += len(line)
            tokens = line.split()
            total_words += len(tokens)

            if len(tokens) >= 3:
                level = tokens[2].upper()
                if level in severity_counts:
                    severity_counts[level] += 1
                message_text = " ".join(tokens[3:])
                word_freq.update(extract_meaningful_words(message_text))

    return {
        "total_lines": total_lines,
        "total_words": total_words,
        "total_chars": total_chars,
        "severity_counts": severity_counts,
        "top_5_words": word_freq.most_common(5),
    }


def write_analysis_report(path: Path, metrics: dict[str, object]) -> None:
    """Write formatted analysis summary to report.txt using explicit write ('w') mode."""
    severity = metrics["severity_counts"]
    top_words = metrics["top_5_words"]

    report_lines = [
        "=" * 64,
        "               SERVER LOG ANALYSIS REPORT (Q 4.1)",
        "=" * 64,
        f"Source Log File     : {LOG_PATH.name}",
        f"Generated At        : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "-" * 64,
        "FILE METRICS",
        f"  Total Lines       : {metrics['total_lines']}",
        f"  Total Words       : {metrics['total_words']}",
        f"  Total Characters  : {metrics['total_chars']}",
        "-" * 64,
        "SEVERITY BREAKDOWN",
        f"  INFO              : {severity['INFO']}",
        f"  WARNING           : {severity['WARNING']}",
        f"  ERROR             : {severity['ERROR']}",
        "-" * 64,
        "TOP 5 MOST FREQUENT MEANINGFUL WORDS",
    ]
    for rank, (word, count) in enumerate(top_words, start=1):
        report_lines.append(f"  {rank}. {word:<18} ({count} occurrences)")
    report_lines.append("=" * 64)

    with open(path, mode="w", encoding="utf-8") as report_file:
        report_file.write("\n".join(report_lines) + "\n")


def append_audit_entry(path: Path, metrics: dict[str, object]) -> None:
    """Append an execution timestamp record to audit.txt using explicit append ('a') mode."""
    severity = metrics["severity_counts"]
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    entry = (
        f"[{timestamp}] AUDIT: Analyzed {LOG_PATH.name} "
        f"(lines={metrics['total_lines']}, INFO={severity['INFO']}, "
        f"WARNING={severity['WARNING']}, ERROR={severity['ERROR']}) "
        f"-> wrote {REPORT_PATH.name}\n"
    )
    with open(path, mode="a", encoding="utf-8") as audit_file:
        audit_file.write(entry)


def main() -> None:
    """Orchestrate log generation, parsing, reporting, and audit logging."""
    generate_server_log(LOG_PATH)
    metrics = analyze_log_file(LOG_PATH)
    write_analysis_report(REPORT_PATH, metrics)
    append_audit_entry(AUDIT_PATH, metrics)

    print("Log analysis pipeline completed successfully.")
    print(f"  - Log file    : {LOG_PATH}")
    print(f"  - Report file : {REPORT_PATH}")
    print(f"  - Audit file  : {AUDIT_PATH}")
    print("\n--- Generated Report Preview ---")
    with open(REPORT_PATH, mode="r", encoding="utf-8") as f:
        print(f.read(), end="")


if __name__ == "__main__":
    main()
