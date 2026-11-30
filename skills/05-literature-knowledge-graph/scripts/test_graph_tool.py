#!/usr/bin/env python3
"""Small deterministic positive/negative regression test for graph_tool.py."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

def evidence(supports):
    return [{"source_id": "paper-1", "paragraph_id": "p-2", "locator": "JATS paragraph p-2",
             "excerpt_or_value": "Method A was evaluated on Dataset B.",
             "supports": supports, "evidence_type": "quotation", "confidence": 0.98}]


def run_case(graph, expected_code):
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        graph_path, report_path = root / "graph.json", root / "report.json"
        graph_path.write_text(json.dumps(graph), encoding="utf-8")
        result = subprocess.run([sys.executable, str(Path(__file__).with_name("graph_tool.py")),
                                 "--graph", str(graph_path), "--out", str(report_path)], check=False)
        assert result.returncode == expected_code, report_path.read_text(encoding="utf-8")


base = {
    "entities": [
        {"id": "m1", "label": "Method A", "type": "method", "evidence": evidence("m1")},
        {"id": "d1", "label": "Dataset B", "type": "dataset", "evidence": evidence("d1")},
    ],
    "relations": [], "queries": []
}
relation = {"id":"edge-1","subject": "m1", "predicate": "evaluated_on", "object": "d1", "conditions": {},
            "evidence_strength": "direct", "evidence": evidence("pending")}
relation["evidence"][0]["supports"] = relation["id"]
base["relations"] = [relation]
base["queries"] = [{"question": f"query {i}", "result_entity_ids": ["m1", "d1"],
                    "result_relation_ids": [relation["id"]], "evidence_relation_ids": [relation["id"]],
                    "status":"answered","answer":"illustrative result"}
                   for i in range(1, 4)]
run_case(base, 0)

broken = json.loads(json.dumps(base))
broken["relations"][0]["object"] = "m1"
broken["queries"][0]["result_entity_ids"] = ["missing"]
run_case(broken, 2)
print("graph_tool positive/negative tests passed")
