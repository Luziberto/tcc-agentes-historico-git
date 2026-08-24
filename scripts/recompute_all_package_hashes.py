#!/usr/bin/env python3
"""Recompute definitive PACKAGE_HASH.json and update manifest.json and main_sample_freeze_v1.0.json for all 15 cases.
"""

import hashlib
import json
from pathlib import Path

def compute_case_package_hash(case_dir: Path) -> dict:
    manifest_path = case_dir / "manifest.json"
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest_data = json.load(f)
        
    oracle_file = manifest_data["evaluator_only"]["oracle_file"]
    dockerfile = "Dockerfile"
    deps_file = manifest_data["evaluator_only"].get("deps_file", "deps.pinned.txt")
    
    # 1. Update oracle.sha256
    oracle_bytes = (case_dir / oracle_file).read_bytes()
    oracle_hash = hashlib.sha256(oracle_bytes).hexdigest()
    manifest_data["evaluator_only"]["oracle_sha256"] = oracle_hash
    (case_dir / "oracle.sha256").write_text(f"{oracle_hash}  {oracle_file}\n", encoding="utf-8")
    
    # 2. Clean manifest for hashing
    clean_manifest = dict(manifest_data)
    clean_manifest.pop("package_content_sha256", None)
    clean_manifest.pop("package_hash_spec", None)
    manifest_bytes = (json.dumps(clean_manifest, indent=2, sort_keys=True) + "\n").encode("utf-8")
    
    # 3. Build ordered entries
    ordered_paths = [
        dockerfile,
        deps_file,
        oracle_file,
        "oracle.sha256",
        "manifest.json#without_package_hash_fields"
    ]
    
    entries = []
    membership = []
    
    for p in ordered_paths:
        if p == "manifest.json#without_package_hash_fields":
            b = manifest_bytes
        else:
            b = (case_dir / p).read_bytes()
        h = hashlib.sha256(b).hexdigest()
        entries.append((p, b))
        membership.append({
            "path": p,
            "sha256": h,
            "bytes": len(b)
        })
        
    # 4. Compute composite SHA256
    hasher = hashlib.sha256()
    for entry_path, entry_bytes in entries:
        hasher.update(entry_path.encode("utf-8"))
        hasher.update(b"\x00")
        hasher.update(entry_bytes)
        hasher.update(b"\x00")
        
    package_content_sha256 = hasher.hexdigest()
    
    package_hash_doc = {
        "algorithm": "SHA-256",
        "method": "For each (path, bytes) in ordered_entries: hasher.update(path UTF-8); hasher.update(NUL); hasher.update(bytes); hasher.update(NUL). Digest = hex.",
        "ordered_paths": ordered_paths,
        "membership": membership,
        "package_content_sha256": package_content_sha256,
        "manifest_note": "manifest.json hashed as JSON with sort_keys=True, indent=2, trailing newline, after removing keys package_content_sha256 and package_hash_spec.",
        "excludes": [
            "PACKAGE_HASH.json",
            "CANONICAL_PREFLIGHT.json"
        ]
    }
    
    with open(case_dir / "PACKAGE_HASH.json", "w", encoding="utf-8") as f:
        json.dump(package_hash_doc, f, indent=2)
        
    # 5. Write back final manifest with hash fields
    manifest_data["package_content_sha256"] = package_content_sha256
    manifest_data["package_hash_spec"] = f"cases/private/{case_dir.name}/PACKAGE_HASH.json"
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest_data, f, indent=2)
        
    return {
        "case_id": case_dir.name,
        "package_content_sha256": package_content_sha256,
        "oracle_sha256": oracle_hash
    }

def main():
    workspace_root = Path(__file__).resolve().parent.parent
    results = {}
    for i in range(1, 16):
        case_id = f"main-case-{i:02d}"
        case_dir = workspace_root / "cases" / "private" / case_id
        res = compute_case_package_hash(case_dir)
        results[case_id] = res["package_content_sha256"]
        print(f"{case_id}: package_content_sha256 = {res['package_content_sha256']}")
        
    # Update config/main_sample_freeze_v1.0.json
    freeze_path = workspace_root / "config" / "main_sample_freeze_v1.0.json"
    if freeze_path.exists():
        with open(freeze_path, "r", encoding="utf-8") as f:
            freeze_data = json.load(f)
            
        for case_item in freeze_data.get("sample", {}).get("cases", []):
            cid = case_item.get("case_id")
            if cid in results:
                case_item["package_content_sha256"] = results[cid]
                
        with open(freeze_path, "w", encoding="utf-8") as f:
            json.dump(freeze_data, f, indent=2)
        print("Updated config/main_sample_freeze_v1.0.json with definitive package hashes.")

if __name__ == "__main__":
    main()
