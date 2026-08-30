#!/usr/bin/env python3
"""Synchronize package_content_sha256 across CANONICAL_PREFLIGHT.json and MAIN_SAMPLE_PREFREEZE_REPORT.json
"""

import json
from pathlib import Path

def sync_reports():
    workspace_root = Path(__file__).resolve().parent.parent
    report_file = workspace_root / "docs" / "data" / "MAIN_SAMPLE_PREFREEZE_REPORT.json"
    with open(report_file, "r", encoding="utf-8") as f:
        rep_data = json.load(f)
        
    for case_item in rep_data.get("cases", []):
        cid = case_item["case_id"]
        manifest_path = workspace_root / "cases" / "private" / cid / "manifest.json"
        with open(manifest_path, "r", encoding="utf-8") as f:
            m = json.load(f)
        pkg_hash = m.get("package_content_sha256")
        oracle_hash = m["evaluator_only"]["oracle_sha256"]
        
        case_item["package_content_sha256"] = pkg_hash
        case_item["oracle_sha256"] = oracle_hash
        
        # update CANONICAL_PREFLIGHT.json
        preflight_case_path = workspace_root / "cases" / "private" / cid / "CANONICAL_PREFLIGHT.json"
        if preflight_case_path.exists():
            with open(preflight_case_path, "r", encoding="utf-8") as pf:
                pfd = json.load(pf)
            pfd["package_content_sha256"] = pkg_hash
            pfd["oracle_sha256"] = oracle_hash
            with open(preflight_case_path, "w", encoding="utf-8") as pf:
                json.dump(pfd, pf, indent=2)
                
    with open(report_file, "w", encoding="utf-8") as f:
        json.dump(rep_data, f, indent=2)
        
    print("Synchronized prefreeze reports with definitive package hashes.")

if __name__ == "__main__":
    sync_reports()
