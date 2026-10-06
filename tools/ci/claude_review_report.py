"""Extract Claude's final review for a PR comment without exposing raw tool logs."""

import json
import sys
from pathlib import Path


def render(source, destination):
    payload = json.loads(Path(source).read_text(encoding="utf-8"))
    events = payload if isinstance(payload, list) else [payload]
    result = next((event for event in reversed(events) if event.get("type") == "result"), None)
    if result is None:
        raise ValueError("Claude did not return a final result")
    text = result.get("result", "").strip()
    denials = result.get("permission_denials_count", len(result.get("permission_denials", [])))
    incomplete = result.get("is_error", False) or result.get("subtype") != "success" or denials > 0 or not text
    heading = "Claude otomatik review — tamamlanamadı" if incomplete else "Claude otomatik review"
    report = f"## {heading}\n\n{text or 'Sonuç metni üretilemedi.'}\n"
    if incomplete:
        report += f"\nReview tamamlanmış kabul edilmemeli. Araç izin reddi sayısı: {denials}.\n"
        Path(str(destination) + ".incomplete").touch()
    Path(destination).write_text(report, encoding="utf-8")


if __name__ == "__main__":
    render(sys.argv[1], sys.argv[2])
