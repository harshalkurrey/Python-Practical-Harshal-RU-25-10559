# Name: Harshal
# Roll Number / ERP: RU-25-10559
# Unit: Unit 4
# Question: Q 4.2 - Structured Data ETL Pipeline (CSV → JSON, XML & HTML)

"""ETL pipeline reading CSV records and exporting JSON, XML, and styled HTML outputs."""

import csv
import html
import json
import sys
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "records.csv"
JSON_PATH = BASE_DIR / "cleaned_output.json"
XML_PATH = BASE_DIR / "cleaned_output.xml"
HTML_PATH = BASE_DIR / "report.html"

SCORE_THRESHOLD = 75.0

SAMPLE_RECORDS = [
    {"ID": "S001", "Name": "Harshal", "Branch": "CSE", "Score": 92.5, "Status": "Honors"},
    {"ID": "S002", "Name": "Aarav Mehta", "Branch": "CSE", "Score": 84.0, "Status": "Active"},
    {"ID": "S003", "Name": "Diya Nair", "Branch": "AIML", "Score": 88.5, "Status": "Honors"},
    {"ID": "S004", "Name": "Rohan Kulkarni", "Branch": "ECE", "Score": 69.0, "Status": "Review"},
    {"ID": "S005", "Name": "Ananya Iyer", "Branch": "AIML", "Score": 95.0, "Status": "Honors"},
    {"ID": "S006", "Name": "Kabir Verma", "Branch": "IT", "Score": 76.5, "Status": "Active"},
    {"ID": "S007", "Name": "Sneha Joshi", "Branch": "ECE", "Score": 81.0, "Status": "Active"},
    {"ID": "S008", "Name": "Aditya Rao", "Branch": "CSE", "Score": 64.5, "Status": "Review"},
    {"ID": "S009", "Name": "Meera Pillai", "Branch": "IT", "Score": 89.0, "Status": "Honors"},
    {"ID": "S010", "Name": "Vikram Singh", "Branch": "AIML", "Score": 72.0, "Status": "Review"},
    {"ID": "S011", "Name": "Priya Deshmukh", "Branch": "ECE", "Score": 78.5, "Status": "Active"},
    {"ID": "S012", "Name": "Siddharth Roy", "Branch": "IT", "Score": 86.0, "Status": "Active"},
    {"ID": "S013", "Name": "Tanvi Sharma", "Branch": "CSE", "Score": 91.0, "Status": "Honors"},
    {"ID": "S014", "Name": "Karan Malhotra", "Branch": "ECE", "Score": 74.0, "Status": "Review"},
]


def generate_source_csv(path: Path) -> None:
    """Write initial structured student records into records.csv."""
    fieldnames = ["ID", "Name", "Branch", "Score", "Status"]
    with open(path, mode="w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(SAMPLE_RECORDS)


def extract_csv_records(path: Path) -> list[dict[str, object]]:
    """Extract and type-normalize records from records.csv."""
    records: list[dict[str, object]] = []
    with open(path, mode="r", newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        for row in reader:
            records.append(
                {
                    "ID": row["ID"].strip(),
                    "Name": row["Name"].strip(),
                    "Branch": row["Branch"].strip(),
                    "Score": round(float(row["Score"]), 2),
                    "Status": row["Status"].strip(),
                }
            )
    return records


def compute_group_stats(scores: list[float]) -> dict[str, object]:
    """Return count, mean, min, and max for a list of numeric scores."""
    return {
        "count": len(scores),
        "mean": round(sum(scores) / len(scores), 2),
        "min": round(min(scores), 2),
        "max": round(max(scores), 2),
    }


def transform_records(records: list[dict[str, object]]) -> dict[str, object]:
    """Compute overall and per-branch summary stats and filter records >= threshold."""
    all_scores = [float(r["Score"]) for r in records]
    overall_stats = compute_group_stats(all_scores)

    grouped_scores: dict[str, list[float]] = {}
    for rec in records:
        branch = str(rec["Branch"])
        grouped_scores.setdefault(branch, []).append(float(rec["Score"]))

    branch_stats = {
        branch: compute_group_stats(scores)
        for branch, scores in sorted(grouped_scores.items())
    }

    filtered_records = sorted(
        (rec for rec in records if float(rec["Score"]) >= SCORE_THRESHOLD),
        key=lambda r: (-float(r["Score"]), str(r["ID"])),
    )

    filtered_scores = [float(r["Score"]) for r in filtered_records]
    filtered_stats = compute_group_stats(filtered_scores) if filtered_scores else {}

    return {
        "metadata": {
            "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "source_file": CSV_PATH.name,
            "filter_rule": f"Score >= {SCORE_THRESHOLD}",
            "total_input_records": len(records),
            "filtered_record_count": len(filtered_records),
        },
        "overall_statistics": overall_stats,
        "filtered_statistics": filtered_stats,
        "branch_statistics": branch_stats,
        "filtered_records": filtered_records,
    }


def export_json(path: Path, payload: dict[str, object]) -> None:
    """Export cleaned/filtered dataset and summary statistics as formatted JSON."""
    with open(path, mode="w", encoding="utf-8") as json_file:
        json.dump(payload, json_file, indent=4)
        json_file.write("\n")


def export_xml(path: Path, payload: dict[str, object]) -> None:
    """Export cleaned/filtered dataset and summary statistics as structured XML."""
    root = ET.Element("ETLPipelineReport")

    meta_el = ET.SubElement(root, "Metadata")
    for key, val in payload["metadata"].items():
        child = ET.SubElement(meta_el, key)
        child.text = str(val)

    overall_el = ET.SubElement(root, "OverallStatistics")
    for key, val in payload["overall_statistics"].items():
        child = ET.SubElement(overall_el, key)
        child.text = str(val)

    branches_el = ET.SubElement(root, "BranchStatistics")
    for branch, stats in payload["branch_statistics"].items():
        branch_el = ET.SubElement(branches_el, "Branch", attrib={"name": str(branch)})
        for key, val in stats.items():
            stat_el = ET.SubElement(branch_el, key)
            stat_el.text = str(val)

    records_el = ET.SubElement(
        root, "FilteredRecords", attrib={"threshold": f"Score >= {SCORE_THRESHOLD}"}
    )
    for rec in payload["filtered_records"]:
        rec_el = ET.SubElement(records_el, "Record", attrib={"id": str(rec["ID"])})
        for key in ("Name", "Branch", "Score", "Status"):
            field_el = ET.SubElement(rec_el, key)
            field_el.text = str(rec[key])

    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    tree.write(path, encoding="utf-8", xml_declaration=True)


def export_html(path: Path, payload: dict[str, object]) -> None:
    """Export a cleanly styled light-theme HTML summary and filtered table report."""
    meta = payload["metadata"]
    overall = payload["overall_statistics"]
    branch_stats = payload["branch_statistics"]
    filtered = payload["filtered_records"]

    branch_rows = "\n".join(
        f"<tr><td>{html.escape(str(branch))}</td>"
        f"<td>{stats['count']}</td>"
        f"<td>{stats['mean']:.2f}</td>"
        f"<td>{stats['min']:.2f}</td>"
        f"<td>{stats['max']:.2f}</td></tr>"
        for branch, stats in branch_stats.items()
    )

    record_rows = []
    for rec in filtered:
        status_text = str(rec["Status"])
        badge_class = "badge-honors" if status_text == "Honors" else "badge-active"
        record_rows.append(
            f"<tr>"
            f"<td>{html.escape(str(rec['ID']))}</td>"
            f"<td>{html.escape(str(rec['Name']))}</td>"
            f"<td>{html.escape(str(rec['Branch']))}</td>"
            f"<td><strong>{float(rec['Score']):.2f}</strong></td>"
            f"<td><span class='badge {badge_class}'>{html.escape(status_text)}</span></td>"
            f"</tr>"
        )
    record_rows_html = "\n".join(record_rows)

    html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Structured Data ETL Report - Harshal (RU-25-10559)</title>
  <style>
    :root {{
      --bg: #f6f8fb;
      --surface: #ffffff;
      --border: #dfe5ef;
      --text: #1e293b;
      --muted: #64748b;
      --accent: #2563eb;
      --honors-bg: #dcfce7;
      --honors-fg: #166534;
      --active-bg: #dbeafe;
      --active-fg: #1e40af;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      padding: 32px 20px;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.5;
    }}
    .container {{
      max-width: 960px;
      margin: 0 auto;
    }}
    header {{
      margin-bottom: 24px;
    }}
    h1 {{
      margin: 0 0 6px;
      font-size: 1.75rem;
      color: #0f172a;
    }}
    .subtitle {{
      margin: 0;
      color: var(--muted);
      font-size: 0.95rem;
    }}
    .cards {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
      gap: 14px;
      margin-bottom: 26px;
    }}
    .card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 16px;
      box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
    }}
    .card-label {{
      font-size: 0.8rem;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: var(--muted);
    }}
    .card-value {{
      font-size: 1.5rem;
      font-weight: 700;
      color: var(--accent);
      margin-top: 4px;
    }}
    .panel {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 20px;
      margin-bottom: 22px;
      box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
    }}
    h2 {{
      margin: 0 0 14px;
      font-size: 1.15rem;
      color: #0f172a;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 0.94rem;
    }}
    th, td {{
      padding: 10px 12px;
      text-align: left;
      border-bottom: 1px solid var(--border);
    }}
    th {{
      background: #f1f5f9;
      font-weight: 600;
      color: #334155;
    }}
    tbody tr:hover {{
      background: #f8fafc;
    }}
    .badge {{
      display: inline-block;
      padding: 2px 10px;
      border-radius: 999px;
      font-size: 0.8rem;
      font-weight: 600;
    }}
    .badge-honors {{ background: var(--honors-bg); color: var(--honors-fg); }}
    .badge-active {{ background: var(--active-bg); color: var(--active-fg); }}
    footer {{
      text-align: center;
      color: var(--muted);
      font-size: 0.85rem;
      margin-top: 10px;
    }}
  </style>
</head>
<body>
  <div class="container">
    <header>
      <h1>Structured Data ETL Pipeline Report</h1>
      <p class="subtitle">
        Student: Harshal (RU-25-10559) &bull; Filter: {html.escape(str(meta['filter_rule']))}
        &bull; Generated: {html.escape(str(meta['generated_at']))}
      </p>
    </header>

    <section class="cards">
      <div class="card">
        <div class="card-label">Total Records</div>
        <div class="card-value">{meta['total_input_records']}</div>
      </div>
      <div class="card">
        <div class="card-label">Qualified (&ge; {SCORE_THRESHOLD:.0f})</div>
        <div class="card-value">{meta['filtered_record_count']}</div>
      </div>
      <div class="card">
        <div class="card-label">Overall Mean</div>
        <div class="card-value">{overall['mean']:.2f}</div>
      </div>
      <div class="card">
        <div class="card-label">Score Range</div>
        <div class="card-value">{overall['min']:.1f} &ndash; {overall['max']:.1f}</div>
      </div>
    </section>

    <section class="panel">
      <h2>Branch-Wise Summary Statistics (All Input Records)</h2>
      <table>
        <thead>
          <tr><th>Branch</th><th>Count</th><th>Mean Score</th><th>Min Score</th><th>Max Score</th></tr>
        </thead>
        <tbody>
          {branch_rows}
        </tbody>
      </table>
    </section>

    <section class="panel">
      <h2>Cleaned &amp; Filtered Records ({html.escape(str(meta['filter_rule']))})</h2>
      <table>
        <thead>
          <tr><th>ID</th><th>Name</th><th>Branch</th><th>Score</th><th>Status</th></tr>
        </thead>
        <tbody>
          {record_rows_html}
        </tbody>
      </table>
    </section>

    <footer>Generated by Python Unit 4 Q4.2 ETL Pipeline</footer>
  </div>
</body>
</html>
"""
    with open(path, mode="w", encoding="utf-8") as html_file:
        html_file.write(html_doc)


def main() -> None:
    """Run the full CSV -> JSON, XML, and HTML ETL pipeline."""
    generate_source_csv(CSV_PATH)
    records = extract_csv_records(CSV_PATH)
    payload = transform_records(records)

    export_json(JSON_PATH, payload)
    export_xml(XML_PATH, payload)
    export_html(HTML_PATH, payload)

    print("ETL Pipeline completed successfully.")
    print(f"  - Source CSV    : {CSV_PATH}")
    print(f"  - JSON Output   : {JSON_PATH}")
    print(f"  - XML Output    : {XML_PATH}")
    print(f"  - HTML Report   : {HTML_PATH}")
    print(
        f"  - Records       : {payload['metadata']['filtered_record_count']} / "
        f"{payload['metadata']['total_input_records']} qualified "
        f"({payload['metadata']['filter_rule']})"
    )


if __name__ == "__main__":
    main()
