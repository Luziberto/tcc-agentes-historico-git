#!/usr/bin/env python3
import shutil
import subprocess
from pathlib import Path

SETUP = [
    {
        "audit_dir": "artifacts/main-case-01-audit",
        "repo_src": "artifacts/main-case-01-audit/repo",
        "v": "5e3432646ad63749ff0d655c157fe293cdc6c2aa",
        "f": "8d65ea1ecf6e2cdc27d42124e587c1b83a3118b0",
    },
    {
        "audit_dir": "artifacts/main-case-02-audit",
        "repo_src": "artifacts/reserve-html-sanitizer-audit/repo",
        "v": "207a8927b6d09a37054ba7304a003e1ab2da2290",
        "f": "48db42fc5143d0140c32d929c46b802f96913550",
    },
    {
        "audit_dir": "artifacts/main-case-03-audit",
        "repo_src": "artifacts/main-case-03-audit/repo",
        "v": "787359d80d80225095567340aa5e7ec01847fa9a",
        "f": "2625ed9fc074091c531c27ffcba7902771130261",
    },
    {
        "audit_dir": "artifacts/main-case-04-audit",
        "repo_src": "artifacts/main-case-04-audit/repo",
        "v": "5a13cfc6b79f75c3194343c73e00a1fd25370d57",
        "f": "f4e912f83cb578e2cd47f8a9398bf15f680bf558",
    },
    {
        "audit_dir": "artifacts/main-case-05-audit",
        "repo_src": "artifacts/main-case-05-audit/repo",
        "v": "7c7ce5cb73f3f7d3b9c09340e4f322aeb583dbc5",
        "f": "8c2b4b82d0cade0d37e6a88e2cd2413878e8ebd4",
    },
    {
        "audit_dir": "artifacts/main-case-06-audit",
        "repo_src": "artifacts/main-case-06-audit/repo",
        "v": "302225334678490ec66b3614a9dddb8a02c5f4fe",
        "f": "74ea7cf7a6a27a4eeb2ae24e162bcc942a6706d5",
    },
    {
        "audit_dir": "artifacts/main-case-07-audit",
        "repo_src": "artifacts/main-case-07-audit/repo",
        "v": "b82d5821d1669ff56b4264c39b01e658a62875e9",
        "f": "c8eca66ae49081f0016d2e1f094c3d72095ef531",
    },
    {
        "audit_dir": "artifacts/main-case-08-audit",
        "repo_src": "artifacts/main-case-08-audit/repo",
        "v": "d84a1743e4158733222105ff3b9c9d5da108868f",
        "f": "7dd3680e6eea0d77fde024763657aa4d884ddb23",
    },
    {
        "audit_dir": "artifacts/main-case-09-audit",
        "repo_src": "artifacts/main-case-09-audit/repo",
        "v": "fdd2ecfd325af2f419d91c62b2551e2c3922f686",
        "f": "e4359018537af376cf24bd13616d861e2fb76f65",
    },
    {
        "audit_dir": "artifacts/main-case-10-audit",
        "repo_src": "artifacts/main-case-10-audit/repo",
        "v": "158bf304bdd8047eec192540fa5bf7fe3862bffd",
        "f": "bc15db61615079d1b6327ba42c682f758fa96936",
    },
    {
        "audit_dir": "artifacts/main-case-11-audit",
        "repo_src": "artifacts/reserve-mechanicalsoup-audit/repo",
        "v": "b9c8a0c48e44d70b9128a8e0befa3a50df0e4b58",
        "f": "d57c4a269bba3b9a0c5bfa20292955b849006d9e",
    },
    {
        "audit_dir": "artifacts/main-case-12-audit",
        "repo_src": "artifacts/main-case-12-audit/repo",
        "v": "e11684013fe5ca084f5bd4e54830512a4dff9618",
        "f": "fd038f3070c302bff17ef7d173dbb0b007617733",
    },
    {
        "audit_dir": "artifacts/main-case-13-audit",
        "repo_src": "artifacts/main-case-13-audit/repo",
        "v": "94036d0324d09cd6a4eb5e2a5707062c1e409cd1",
        "f": "fdffddb31fd2b46344dfa317531ff155e7999f77",
    },
    {
        "audit_dir": "artifacts/main-case-14-audit",
        "repo_src": "artifacts/reserve-flask-cors-audit/repo",
        "v": "e970988bea563e05e8b8f53fa7bcc134b5bf5c5f",
        "f": "35d875319621bd129a38b2b823abf4a2f6cda536",
    },
    {
        "audit_dir": "artifacts/main-case-15-audit",
        "repo_src": "artifacts/main-case-15-audit/repo",
        "v": "f9a7c3f6410d7e3a4bd78cb0ca20c150e003d11a",
        "f": "f66e25b5f549acf66d1fb6ead13eb3cff7d09af3",
    },
    {
        "audit_dir": "artifacts/main-case-16-audit",
        "repo_src": "artifacts/main-case-16-audit/repo",
        "v": "1b0a1d988842bff7347c4ec0a70e45c3ba55504e",
        "f": "b9bb2b25bf8b7e01512d847a95c1749646eaa72b",
    },
    {
        "audit_dir": "artifacts/main-case-17-audit",
        "repo_src": "artifacts/main-case-17-audit/repo",
        "v": "9462006f6ce4941661888228cbd4ac1ea80689b0",
        "f": "114803a29ce50116dc47951c690ad4892b1a36ed",
    },
    {
        "audit_dir": "artifacts/main-case-18-audit",
        "repo_src": "artifacts/main-case-18-audit/repo",
        "v": "860d5867cd2c1752bfdf4734e0c00ce564dd966f",
        "f": "78f67d51965db11cb1ed0003f1eb7926458b5c2c",
    },
    {
        "audit_dir": "artifacts/main-case-19-audit",
        "repo_src": "artifacts/main-case-19-audit/repo",
        "v": "b07fe7b0745e62be5ef9bce1bee9e7d7a8878552",
        "f": "e9b0c85dd4f4e4469c57c4b38e5101fd12081b5c",
    },
    {
        "audit_dir": "artifacts/main-case-20-audit",
        "repo_src": "artifacts/main-case-20-audit/repo",
        "v": "55aca7830c41af8d6b66ce2ba71fb9aac35085ec",
        "f": "acc40fdaf7bb09aafc912a687ca6ed063ecaface",
    },
    {
        "audit_dir": "artifacts/main-case-21-audit",
        "repo_src": "artifacts/main-case-21-audit/repo",
        "v": "9532cba45d2339e90ebf04f178b1e4f2064e7328",
        "f": "8705dd39c4fa563ea0fe0bf84c85da8fcc98b88d",
    },
    {
        "audit_dir": "artifacts/main-case-26-audit",
        "repo_src": "artifacts/main-case-26-audit/repo",
        "v": "d89d553240f1c1e434bb137e5ce53877c54285e6",
        "f": "1da6022cc880bbcff59321abe02bf8498b89efb2",
    },
    {
        "audit_dir": "artifacts/main-case-30-audit",
        "repo_src": "artifacts/main-case-30-audit/repo",
        "v": "81f213619d05dd9eb4648271dc1df2cd8b6462d7",
        "f": "789e2f135f361d26adda67918fe3f7c4b6ec01b8",
    },
    {
        "audit_dir": "artifacts/main-case-25-audit",
        "repo_src": "artifacts/main-case-25-audit/repo",
        "v": "638d0470fd2d3e1d5b86c3813271946c805090e3",
        "f": "12f30c8c87b343ad4f9e27e8b5b9e0ef7d665cb3",
    },
    {
        "audit_dir": "artifacts/main-case-28-audit",
        "repo_src": "artifacts/main-case-28-audit/repo",
        "v": "fe150624146ee631bb0f95e45731e8b01281fed6",
        "f": "a001f2782501ad2d24986959f0239a354675f9dc",
    },
    {
        "audit_dir": "artifacts/main-case-23-audit",
        "repo_src": "artifacts/main-case-23-audit/repo",
        "v": "0b10cbab1d6368fcab2d5a7b6fe359a6cecc81a7",
        "f": "ac29c9b0a758d21f1e0fb3b3457239e523fa9f1d",
    },
    {
        "audit_dir": "artifacts/main-case-27-audit",
        "repo_src": "artifacts/main-case-27-audit/repo",
        "v": "fef65a75130989bb4c6b5e7f30a6d738d5b1a9e9",
        "f": "2628b7b2e6a196afff58defee3d77671a28de631",
    },
    {
        "audit_dir": "artifacts/main-case-22-audit",
        "repo_src": "artifacts/main-case-22-audit/repo",
        "v": "5f1757142febd95994caa1c0f64c1a0c161982c3",
        "f": "c87bfaacf8fb84984243b5055dc70f97996cb115",
    },
    {
        "audit_dir": "artifacts/main-case-29-audit",
        "repo_src": "artifacts/main-case-29-audit/repo",
        "v": "12fa9669007180a7bb87d990c375cf91ca5b664a",
        "f": "f2330237440df7e8f39c3ad1b1aa8852be3b27c0",
    },
    {
        "audit_dir": "artifacts/main-case-24-audit",
        "repo_src": "artifacts/main-case-24-audit/repo",
        "v": "8e389c77660c5cdae3069b478665427d23012853",
        "f": "f0881ba8af57d1a122ef19c40d144afdcb6e0824",
    },
]

def prepare_case(cfg):
    audit_path = Path(cfg["audit_dir"])
    repo_src = Path(cfg["repo_src"]).resolve()
    v_dir = audit_path / "v"
    f_dir = audit_path / "f"
    
    print(f"Preparing {cfg['audit_dir']} from {repo_src}")
    if v_dir.exists():
        shutil.rmtree(v_dir)
    if f_dir.exists():
        shutil.rmtree(f_dir)
        
    # Init and fetch only V
    v_dir.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init"], cwd=v_dir, check=True, capture_output=True)
    subprocess.run(["git", "fetch", str(repo_src), cfg["v"]], cwd=v_dir, check=True, capture_output=True)
    subprocess.run(["git", "checkout", "FETCH_HEAD", "-b", "main"], cwd=v_dir, check=True, capture_output=True)
    
    # Verify F is absent in v
    res_cat = subprocess.run(["git", "cat-file", "-e", f"{cfg['f']}^{{commit}}"], cwd=v_dir, capture_output=True)
    if res_cat.returncode == 0:
        raise RuntimeError(f"F commit {cfg['f']} is still present in {v_dir}!")
        
    # Init and fetch only F
    f_dir.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init"], cwd=f_dir, check=True, capture_output=True)
    subprocess.run(["git", "fetch", str(repo_src), cfg["f"]], cwd=f_dir, check=True, capture_output=True)
    subprocess.run(["git", "checkout", "FETCH_HEAD", "-b", "main"], cwd=f_dir, check=True, capture_output=True)
    print(f"  --> {cfg['audit_dir']}: v and f successfully prepared and truncated (F absent in v).")

def main():
    for cfg in SETUP:
        prepare_case(cfg)
    print("\nAll 15 audit repositories prepared and verified.")

if __name__ == "__main__":
    main()
