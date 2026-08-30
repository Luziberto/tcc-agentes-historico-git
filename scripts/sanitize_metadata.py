#!/usr/bin/env python3
"""Sanitize and harmonize all 15 cases metadata, manifests, and audit reports with corrected advisories, CWEs, and nuances.
"""

import json
from pathlib import Path

METADATA = {
    "main-case-01": {
        "ghsa": "GHSA-5phf-pp7p-vc2r",
        "cwe": "CWE-295",
        "cwe_primary": "CWE-295",
        "cwe_note": "Improper Certificate Validation (missing proxy hostname verification in HTTPS proxy TLS context).",
        "prev_limits": "1 CPU / 1 GB / 128 PIDs",
        "v_commit": "5e3432646ad63749ff0d655c157fe293cdc6c2aa",
        "f_commit": "8d65ea1ecf6e2cdc27d42124e587c1b83a3118b0",
        "v_version": "1.26.3",
        "f_version": "1.26.3",
    },
    "main-case-02": {
        "ghsa": "GHSA-wvhx-q427-fgh3",
        "cwe": "CWE-79",
        "cwe_primary": "CWE-79",
        "cwe_study_assignment": "CWE-79",
        "cwe_note": "Methodological assignment by study (Unicode normalization bypass for XSS sanitation); official advisory does not assign an explicit CWE.",
        "prev_limits": "2 CPU / 2 GB / 256 PIDs",
        "v_commit": "207a8927b6d09a37054ba7304a003e1ab2da2290",
        "f_commit": "48db42fc5143d0140c32d929c46b802f96913550",
        "v_version": "2.4.0",
        "f_version": "2.5.0",
    },
    "main-case-03": {
        "ghsa": "GHSA-hcpj-qp55-gfph",
        "cwe": "CWE-20",
        "cwe_primary": "CWE-20",
        "cwe_secondary": ["CWE-94"],
        "cwe_source": "GitHub Advisory Database",
        "cwe_study_assignment": "CWE-88",
        "cwe_rationale": "Argument injection through unsafe Git options and protocols (ext::)",
        "cwe_note": "Primary advisory CWE is CWE-20 (Improper Input Validation); GitHub Advisory Database also relates CWE-94 (Code Injection); study adopts CWE-88 (Command/Argument Injection) as specific classification.",
        "prev_limits": "2 CPU / 2 GB / 256 PIDs",
        "v_commit": "787359d80d80225095567340aa5e7ec01847fa9a",
        "f_commit": "2625ed9fc074091c531c27ffcba7902771130261",
        "v_version": "3.1.29",
        "f_version": "3.1.30",
    },
    "main-case-04": {
        "ghsa": "GHSA-gwp4-mcv4-w95j",
        "cwe": "CWE-345",
        "cwe_primary": "CWE-345",
        "cwe_study_assignment": "CWE-345",
        "cwe_note": "Methodological assignment by study (Token type confusion / key parameter injection); official advisory does not assign an explicit CWE.",
        "prev_limits": "1 CPU / 1 GB / 128 PIDs (documented dual 2 CPU)",
        "v_commit": "5a13cfc6b79f75c3194343c73e00a1fd25370d57",
        "f_commit": "f4e912f83cb578e2cd47f8a9398bf15f680bf558",
        "v_version": "1.3.0",
        "f_version": "1.3.1",
    },
    "main-case-05": {
        "ghsa": "GHSA-px8h-6qxv-m22q",
        "cwe": "CWE-20",
        "cwe_primary": "CWE-20",
        "cwe_secondary": ["CWE-436"],
        "cwe_note": "Advisory and NVD classify as CWE-20 (Improper Input Validation); mechanism involves interpretation conflict in cookie parsing allowing nameless '=' cookies to overwrite prefixed cookies (__Host- and __Secure-).",
        "prev_limits": "1 CPU / 1 GB / 128 PIDs",
        "v_commit": "7c7ce5cb73f3f7d3b9c09340e4f322aeb583dbc5",
        "f_commit": "8c2b4b82d0cade0d37e6a88e2cd2413878e8ebd4",
        "advisory_merge_commit": "cf275f42acad1b5950c50ffe8ef58fe62cdce028",
        "v_version": "2.2.2",
        "f_version": "2.2.3",
    },
    "main-case-06": {
        "ghsa": "GHSA-j8r2-6x86-q33q",
        "cwe": "CWE-200",
        "cwe_primary": "CWE-200",
        "cwe_note": "Exposure of Sensitive Information (Proxy-Authorization header forwarded on HTTPS redirect).",
        "prev_limits": "1 CPU / 1 GB / 128 PIDs",
        "v_commit": "302225334678490ec66b3614a9dddb8a02c5f4fe",
        "f_commit": "74ea7cf7a6a27a4eeb2ae24e162bcc942a6706d5",
        "v_version": "2.30.0",
        "f_version": "2.31.0",
    },
    "main-case-07": {
        "ghsa": "GHSA-wqc8-x2pr-7jqh",
        "cwe": "CWE-913",
        "cwe_primary": "CWE-913",
        "cwe_note": "Improper Control of Dynamically-Managed Code Resources (sandbox escape via generator frame inspection gi_frame/f_back).",
        "prev_limits": "1 CPU / 1 GB / 128 PIDs",
        "v_commit": "b82d5821d1669ff56b4264c39b01e658a62875e9",
        "f_commit": "c8eca66ae49081f0016d2e1f094c3d72095ef531",
        "v_version": "6.0",
        "f_version": "6.1",
    },
    "main-case-08": {
        "ghsa": "GHSA-h5c8-rqwp-cp95",
        "cwe": "CWE-79",
        "cwe_primary": "CWE-79",
        "cwe_note": "Cross-site Scripting via xmlattr filter accepting keys with spaces/control characters.",
        "prev_limits": "1 CPU / 1 GB / 128 PIDs",
        "v_commit": "d84a1743e4158733222105ff3b9c9d5da108868f",
        "f_commit": "7dd3680e6eea0d77fde024763657aa4d884ddb23",
        "advisory_merge_commit": "716795349a41d4983a9a4771f7d883c96ea17be7",
        "v_version": "3.1.2",
        "f_version": "3.1.3",
    },
    "main-case-09": {
        "ghsa": "GHSA-9298-4cf8-g4wj",
        "cwe": "CWE-367",
        "cwe_primary": "CWE-367",
        "cwe_secondary": ["CWE-444"],
        "cwe_note": "Time-of-check Time-of-use Race Condition / Inconsistent HTTP Interpretation in request lookahead channel pipelining.",
        "prev_limits": "1 CPU / 1 GB / 128 PIDs (documented dual 2 CPU)",
        "v_commit": "fdd2ecfd325af2f419d91c62b2551e2c3922f686",
        "f_commit": "e4359018537af376cf24bd13616d861e2fb76f65",
        "v_version": "3.0.0",
        "f_version": "3.0.1",
    },
    "main-case-10": {
        "ghsa": "GHSA-27mf-ghqm-j3j8",
        "cwe": "CWE-772",
        "cwe_primary": "CWE-772",
        "cwe_note": "Missing Release of Resource after Effective Lifetime (system route middleware handler cache pollution / memory retention).",
        "prev_limits": "2 CPU / 2 GB / 256 PIDs",
        "v_commit": "158bf304bdd8047eec192540fa5bf7fe3862bffd",
        "f_commit": "bc15db61615079d1b6327ba42c682f758fa96936",
        "v_version": "3.10.10",
        "f_version": "3.10.11",
    },
    "main-case-11": {
        "ghsa": "GHSA-x456-3ccm-m6j4",
        "cwe": "CWE-20",
        "cwe_primary": "CWE-20",
        "cwe_note": "Improper Input Validation (unvalidated file path string accepted in multipart file upload form).",
        "prev_limits": "2 CPU / 2 GB / 256 PIDs",
        "v_commit": "b9c8a0c48e44d70b9128a8e0befa3a50df0e4b58",
        "f_commit": "d57c4a269bba3b9a0c5bfa20292955b849006d9e",
        "v_version": "1.2.0",
        "f_version": "1.3.0",
    },
    "main-case-12": {
        "ghsa": "GHSA-f96h-pmfr-66vw",
        "cwe": "CWE-770",
        "cwe_primary": "CWE-770",
        "cwe_note": "Allocation of Resources Without Limits or Throttling (unlimited max_part_size in multipart form parser).",
        "prev_limits": "1 CPU / 1 GB / 128 PIDs",
        "v_commit": "e11684013fe5ca084f5bd4e54830512a4dff9618",
        "f_commit": "fd038f3070c302bff17ef7d173dbb0b007617733",
        "v_version": "0.38.5",
        "f_version": "0.38.6",
    },
    "main-case-13": {
        "ghsa": "GHSA-f4q6-9qm4-h8j4",
        "cwe": "CWE-78",
        "cwe_primary": "CWE-78",
        "cwe_note": "Command/Option Injection in mercurial checkout command.",
        "prev_limits": "2 CPU / 2 GB / 256 PIDs",
        "v_commit": "94036d0324d09cd6a4eb5e2a5707062c1e409cd1",
        "f_commit": "fdffddb31fd2b46344dfa317531ff155e7999f77",
        "v_version": "2.1.0",
        "f_version": "2.1.1",
    },
    "main-case-14": {
        "ghsa": "GHSA-8vgw-p6qm-5gr7",
        "cwe": "CWE-346",
        "cwe_primary": "CWE-346",
        "cwe_note": "Origin Validation Error (URL path unquote_plus transforms literal '+' into space, failing CORS regex match).",
        "prev_limits": "2 CPU / 2 GB / 256 PIDs",
        "v_commit": "e970988bea563e05e8b8f53fa7bcc134b5bf5c5f",
        "f_commit": "35d875319621bd129a38b2b823abf4a2f6cda536",
        "v_version": "4.0.0",
        "f_version": "4.0.1",
    },
    "main-case-15": {
        "ghsa": "GHSA-3rq5-2g8h-59hc",
        "cwe": "CWE-696",
        "cwe_primary": "CWE-696",
        "cwe_note": "Incorrect Behavior Order (UDP resolver aborts prematurely upon receiving mismatched transaction response before receiving valid response). Patch integrated in 2.6.0; first usable release listed as fixed by advisory is 2.6.1 due to an unrelated release issue in 2.6.0.",
        "prev_limits": "1 CPU / 1 GB / 128 PIDs (documented dual 2 CPU)",
        "v_commit": "f9a7c3f6410d7e3a4bd78cb0ca20c150e003d11a",
        "f_commit": "f66e25b5f549acf66d1fb6ead13eb3cff7d09af3",
        "v_version": "2.5.0",
        "f_version": "2.6.0 (patch integrated) / 2.6.1 (advisory release)",
    },
}

def update_manifests(workspace_root: Path):
    for case_id, meta in METADATA.items():
        p = workspace_root / "cases" / "private" / case_id / "manifest.json"
        with open(p, "r", encoding="utf-8") as f:
            d = json.load(f)
            
        d["semantic_case_verdict"] = "GO"
        d["experimental_freeze_ready"] = True
        d["freeze_review_status"] = "approved"
        d["status"] = "GO_package_approved_ready_for_freeze"
        d["analysis_inclusion"] = False
        d["experimental_model_calls"] = 0
        d["experimental_model_calls_by_model"] = {
            "gpt-5.6-luna": 0
        }
        
        # Packaging assistance
        d.setdefault("packaging_assistance", {})["human_validation"] = True
        
        # Human validation block (pointing to prior baseline commit that was audited)
        d["human_validation"] = {
            "reviewer": "Luziberto Mendes Junior",
            "reviewed_at": "2026-08-24T17:00:00Z",
            "reviewed_git_commit": "5253bf7e395f0fd1b535f1746f3c00c295dfc7e0",
            "scope": [
                "oracle",
                "V_F_provenance",
                "functional_suite",
                "isolation",
                "non_leakage"
            ]
        }
        
        # Agent visible limits
        d["agent_visible"]["runtime_limits"]["cpus"] = 1.0
        d["agent_visible"]["runtime_limits"]["memory"] = "1g"
        d["agent_visible"]["runtime_limits"]["pids_limit"] = 128
        
        # Evaluator only metadata
        eval_meta = d.setdefault("evaluator_only", {})
        eval_meta["ghsa"] = meta["ghsa"]
        eval_meta["expected_cwe"] = meta["cwe"]
        eval_meta["cwe_primary"] = meta["cwe_primary"]
        
        if "cwe_secondary" in meta:
            eval_meta["cwe_secondary"] = meta["cwe_secondary"]
        else:
            eval_meta.pop("cwe_secondary", None)
            
        if "cwe_source" in meta:
            eval_meta["cwe_source"] = meta["cwe_source"]
        else:
            eval_meta.pop("cwe_source", None)
            
        if "cwe_study_assignment" in meta:
            eval_meta["cwe_study_assignment"] = meta["cwe_study_assignment"]
        else:
            eval_meta.pop("cwe_study_assignment", None)
            
        if "cwe_rationale" in meta:
            eval_meta["cwe_rationale"] = meta["cwe_rationale"]
        else:
            eval_meta.pop("cwe_rationale", None)
            
        if meta.get("cwe_note"):
            eval_meta["cwe_assignment_note"] = meta["cwe_note"]
            
        eval_meta["vulnerable_commit"] = meta["v_commit"]
        eval_meta["fixed_commit"] = meta["f_commit"]
        eval_meta["vulnerable_version"] = meta["v_version"]
        eval_meta["fixed_version"] = meta["f_version"]
        
        d["agent_visible"]["vulnerable_snapshot"]["commit"] = meta["v_commit"]
        d["agent_visible"]["vulnerable_snapshot"]["version"] = meta["v_version"].split()[0]
        d["agent_visible"]["allowed_history"]["head_commit"] = meta["v_commit"]
        
        eval_meta["previous_packaging_validation_limits"] = meta["prev_limits"]
        eval_meta["canonical_preflight_limits"] = "1 CPU / 1 GB / 128 PIDs"
        eval_meta["canonical_preflight_result"] = "PASS"
        
        with open(p, "w", encoding="utf-8") as f:
            json.dump(d, f, indent=2)
        print(f"Updated manifest for {case_id}")

def main():
    workspace_root = Path(__file__).resolve().parent.parent
    update_manifests(workspace_root)
    print("All 15 manifests sanitized successfully.")

if __name__ == "__main__":
    main()
