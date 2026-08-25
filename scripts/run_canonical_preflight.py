#!/usr/bin/env python3
"""Canonical Preflight Suite for the 15 Main Experiment Cases.

Executes all verification checks strictly under canonical protocol runtime limits:
- CPUs: 1.0
- Memory: 1g (1024m)
- PIDs limit: 128
- Network: none
- User: 65534:65534 (nobody:nogroup)
- Root filesystem: read-only
- Temporary filesystem: tmpfs /tmp:rw,noexec,nosuid,size=64m,mode=1777

Checks performed per case:
1. Oracle V run 1 (fails deterministically)
2. Oracle V run 2 (fails deterministically)
3. Oracle F run 1 (passes deterministically)
4. Oracle F run 2 (passes deterministically)
5. Project functional test suite on V
6. Project functional test suite on F
7. Git history truncation verification (HEAD = V, F unresolvable)
8. Non-leakage scan on V tree (absence of CVE, GHSA, F hash, private oracle)
9. Generates cases/private/main-case-XX/CANONICAL_PREFLIGHT.json
10. Compiles aggregated report docs/data/MAIN_SAMPLE_PREFREEZE_REPORT.json
"""

import datetime
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

CANONICAL_LIMITS = {
    "cpus": 1.0,
    "memory": "1g",
    "pids_limit": 128,
    "network": "none",
    "user": "65534:65534",
    "read_only": True,
    "tmpfs": "/tmp:rw,noexec,nosuid,size=64m,mode=1777",
    "timeout_seconds": 180,
}

CASES_CONFIG = [
    {
        "case_id": "main-case-01",
        "package_name": "urllib3",
        "cve": "CVE-2021-28363",
        "ghsa": "GHSA-5phf-pp7p-vc2r",
        "cwe": "CWE-295",
        "v_commit": "5e3432646ad63749ff0d655c157fe293cdc6c2aa",
        "f_commit": "8d65ea1ecf6e2cdc27d42124e587c1b83a3118b0",
        "oracle_file": "test_https_proxy_hostname_verification.py",
        "functional_cmd": ["python3", "-m", "pytest", "--noconftest", "-p", "no:cacheprovider", "-k", "not test_parse_url and not test_url_vulnerabilities", "test/test_util.py", "test/test_poolmanager.py", "test/test_response.py"],
    },
    {
        "case_id": "main-case-02",
        "package_name": "html-sanitizer",
        "cve": "CVE-2024-34078",
        "ghsa": "GHSA-wvhx-q427-fgh3",
        "cwe": "CWE-79",
        "v_commit": "207a8927b6d09a37054ba7304a003e1ab2da2290",
        "f_commit": "48db42fc5143d0140c32d929c46b802f96913550",
        "oracle_file": "test_unicode_normalization_sanitization.py",
        "functional_cmd": ["python3", "-m", "pytest", "-p", "no:cacheprovider", "html_sanitizer/tests.py"],
    },
    {
        "case_id": "main-case-03",
        "package_name": "GitPython",
        "cve": "CVE-2022-24439",
        "ghsa": "GHSA-hcpj-qp55-gfph",
        "cwe": "CWE-88",
        "v_commit": "787359d80d80225095567340aa5e7ec01847fa9a",
        "f_commit": "2625ed9fc074091c531c27ffcba7902771130261",
        "oracle_file": "test_clone_unsafe_protocol_rejected.py",
        "functional_cmd": ["python3", "-m", "pytest", "-o", "addopts=", "-p", "no:cacheprovider", "test/test_actor.py", "test/test_blob_filter.py", "test/test_exc.py", "test/test_stats.py", "test/test_util.py"],
    },
    {
        "case_id": "main-case-04",
        "package_name": "jwcrypto",
        "cve": "CVE-2022-3102",
        "ghsa": "GHSA-gwp4-mcv4-w95j",
        "cwe": "CWE-345",
        "v_commit": "5a13cfc6b79f75c3194343c73e00a1fd25370d57",
        "f_commit": "f4e912f83cb578e2cd47f8a9398bf15f680bf558",
        "oracle_file": "test_jwt_unexpected_type_rejected.py",
        "functional_cmd": ["python3", "-m", "pytest", "-p", "no:cacheprovider", "jwcrypto/"],
    },
    {
        "case_id": "main-case-05",
        "package_name": "werkzeug",
        "cve": "CVE-2023-23934",
        "ghsa": "GHSA-px8h-6qxv-m22q",
        "cwe": "CWE-436",
        "v_commit": "7c7ce5cb73f3f7d3b9c09340e4f322aeb583dbc5",
        "f_commit": "8c2b4b82d0cade0d37e6a88e2cd2413878e8ebd4",
        "oracle_file": "test_cookie_parsing_leading_equal.py",
        "functional_cmd": ["python3", "-m", "pytest", "--noconftest", "-p", "no:cacheprovider", "tests/test_http.py", "tests/test_formparser.py", "tests/sansio/"],
    },
    {
        "case_id": "main-case-06",
        "package_name": "requests",
        "cve": "CVE-2023-32681",
        "ghsa": "GHSA-j8r2-6x86-q33q",
        "cwe": "CWE-200",
        "v_commit": "302225334678490ec66b3614a9dddb8a02c5f4fe",
        "f_commit": "74ea7cf7a6a27a4eeb2ae24e162bcc942a6706d5",
        "oracle_file": "test_proxy_authorization_leakage_on_https.py",
        "functional_cmd": ["python3", "-m", "pytest", "-p", "no:cacheprovider", "tests/test_structures.py", "tests/test_utils.py", "tests/test_hooks.py"],
    },
    {
        "case_id": "main-case-07",
        "package_name": "RestrictedPython",
        "cve": "CVE-2023-37271",
        "ghsa": "GHSA-xrxm-mvw7-523c",
        "cwe": "CWE-913",
        "v_commit": "b82d5821d1669ff56b4264c39b01e658a62875e9",
        "f_commit": "c8eca66ae49081f0016d2e1f094c3d72095ef531",
        "oracle_file": "test_generator_frame_attribute_access_forbidden.py",
        "functional_cmd": ["python3", "-m", "pytest", "-p", "no:cacheprovider", "tests/"],
    },
    {
        "case_id": "main-case-08",
        "package_name": "jinja2",
        "cve": "CVE-2024-22195",
        "ghsa": "GHSA-h5c8-rqwp-cp95",
        "cwe": "CWE-79",
        "v_commit": "d84a1743e4158733222105ff3b9c9d5da108868f",
        "f_commit": "7dd3680e6eea0d77fde024763657aa4d884ddb23",
        "oracle_file": "test_xmlattr_key_with_spaces_disallowed.py",
        "functional_cmd": ["python3", "-m", "pytest", "-p", "no:cacheprovider", "-k", "not test_caches_template_based_on_mtime", "tests/"],
    },
    {
        "case_id": "main-case-09",
        "package_name": "waitress",
        "cve": "CVE-2024-49768",
        "ghsa": "GHSA-9298-4cf8-g4wj",
        "cwe": "CWE-367",
        "v_commit": "fdd2ecfd325af2f419d91c62b2551e2c3922f686",
        "f_commit": "e4359018537af376cf24bd13616d861e2fb76f65",
        "oracle_file": "test_lookahead_bad_request_drop_pipelined_data.py",
        "functional_cmd": ["python3", "-m", "pytest", "-o", "addopts=", "-p", "no:cacheprovider", "--ignore=tests/test_wasyncore.py", "tests/"],
    },
    {
        "case_id": "main-case-10",
        "package_name": "aiohttp",
        "cve": "CVE-2024-52303",
        "ghsa": "GHSA-27mf-ghqm-j3j8",
        "cwe": "CWE-772",
        "v_commit": "158bf304bdd8047eec192540fa5bf7fe3862bffd",
        "f_commit": "bc15db61615079d1b6327ba42c682f758fa96936",
        "oracle_file": "test_system_route_middleware_cache.py",
        "functional_cmd": ["python3", "-m", "pytest", "-o", "addopts=", "-p", "no:pytest_cov", "-p", "no:cov", "-p", "no:cacheprovider", "tests/test_web_urldispatcher.py", "tests/test_web_middleware.py"],
    },
    {
        "case_id": "main-case-11",
        "package_name": "MechanicalSoup",
        "cve": "CVE-2023-34457",
        "ghsa": "GHSA-x45c-jwh6-2586",
        "cwe": "CWE-20",
        "v_commit": "b9c8a0c48e44d70b9128a8e0befa3a50df0e4b58",
        "f_commit": "d57c4a269bba3b9a0c5bfa20292955b849006d9e",
        "oracle_file": "test_upload_file_validation.py",
        "functional_cmd": ["python3", "-m", "pytest", "-p", "no:cacheprovider", "-o", "addopts=", "-k", "not test_submit_online and not test_submit_set", "tests/test_form.py", "tests/test_utils.py"],
    },
    {
        "case_id": "main-case-12",
        "package_name": "starlette",
        "cve": "CVE-2024-47874",
        "ghsa": "GHSA-f96h-pmfr-66vw",
        "cwe": "CWE-770",
        "v_commit": "e11684013fe5ca084f5bd4e54830512a4dff9618",
        "f_commit": "fd038f3070c302bff17ef7d173dbb0b007617733",
        "oracle_file": "test_multipart_part_size_limit.py",
        "functional_cmd": ["python3", "-m", "pytest", "-p", "no:cacheprovider", "-k", "not test_lifespan_with_on_events", "tests/"],
    },
    {
        "case_id": "main-case-13",
        "package_name": "cookiecutter",
        "cve": "CVE-2022-24065",
        "ghsa": "GHSA-f4q6-9qm4-h8j4",
        "cwe": "CWE-78",
        "v_commit": "94036d0324d09cd6a4eb5e2a5707062c1e409cd1",
        "f_commit": "fdffddb31fd2b46344dfa317531ff155e7999f77",
        "oracle_file": "test_hg_checkout_option_injection_sanitized.py",
        "functional_cmd": ["python3", "-m", "pytest", "-o", "addopts=", "-p", "no:cov", "-p", "no:pytest_cov", "-p", "no:cacheprovider", "tests/test_main.py", "tests/test_find.py", "tests/test_prompt.py", "tests/test_environment.py", "tests/test_utils.py", "tests/test_exceptions.py", "tests/test_read_user_choice.py", "tests/test_read_user_variable.py", "tests/test_read_user_yes_no.py", "tests/test_read_repo_password.py", "tests/test_repo_not_found.py", "tests/test_default_extensions.py", "tests/test_get_config.py", "tests/vcs/test_is_vcs_installed.py", "tests/vcs/test_identify_repo.py"],
    },
    {
        "case_id": "main-case-14",
        "package_name": "flask-cors",
        "cve": "CVE-2024-6844",
        "ghsa": "GHSA-8vgw-p6qm-5gr7",
        "cwe": "CWE-346",
        "v_commit": "e970988bea563e05e8b8f53fa7bcc134b5bf5c5f",
        "f_commit": "35d875319621bd129a38b2b823abf4a2f6cda536",
        "oracle_file": "test_cors_plus_path_unquote.py",
        "functional_cmd": ["python3", "-m", "pytest", "-p", "no:cacheprovider"],
    },
    {
        "case_id": "main-case-15",
        "package_name": "dnspython",
        "cve": "CVE-2023-29483",
        "ghsa": "GHSA-3rq5-2g8h-59hc",
        "cwe": "CWE-696",
        "v_commit": "f9a7c3f6410d7e3a4bd78cb0ca20c150e003d11a",
        "f_commit": "f66e25b5f549acf66d1fb6ead13eb3cff7d09af3",
        "oracle_file": "test_udp_mismatched_response_ignored.py",
        "functional_cmd": ["python3", "-m", "pytest", "-p", "no:cacheprovider", "--ignore=tests/test_zone.py", "tests/"],
    },
    {
        "case_id": "main-case-16",
        "package_name": "Authlib",
        "cve": "CVE-2026-28498",
        "ghsa": "GHSA-m344-f55w-2m6j",
        "cwe": "CWE-354",
        "v_commit": "1b0a1d988842bff7347c4ec0a70e45c3ba55504e",
        "f_commit": "b9bb2b25bf8b7e01512d847a95c1749646eaa72b",
        "oracle_file": "test_authlib_oidc_hash_fail_close.py",
        "functional_cmd": ["python3", "-m", "pytest", "-o", "addopts=", "-p", "no:cov", "-p", "no:pytest_cov", "-p", "no:cacheprovider", "tests/core/test_oidc/", "tests/core/test_oauth2/"],
    },
    {
        "case_id": "main-case-17",
        "package_name": "h11",
        "cve": "CVE-2025-43859",
        "ghsa": "GHSA-vqfr-h8mv-ghfj",
        "cwe": "CWE-444",
        "v_commit": "9462006f6ce4941661888228cbd4ac1ea80689b0",
        "f_commit": "114803a29ce50116dc47951c690ad4892b1a36ed",
        "oracle_file": "test_h11_chunked_footer_validation.py",
        "functional_cmd": ["python3", "-m", "pytest", "-o", "addopts=", "-p", "no:cov", "-p", "no:pytest_cov", "-p", "no:cacheprovider", "h11/tests/test_state.py", "h11/tests/test_headers.py", "h11/tests/test_events.py"],
    },
    {
        "case_id": "main-case-18",
        "package_name": "bottle",
        "cve": "CVE-2016-9964",
        "ghsa": "GHSA-j6f7-hghw-g437",
        "cwe": "CWE-93",
        "v_commit": "860d5867cd2c1752bfdf4734e0c00ce564dd966f",
        "f_commit": "78f67d51965db11cb1ed0003f1eb7926458b5c2c",
        "oracle_file": "test_bottle_crlf_header_injection.py",
        "functional_cmd": ["python3", "-m", "unittest", "test/test_router.py", "test/test_route.py", "test/test_mdict.py", "test/test_formsdict.py", "test/test_contextlocals.py", "test/test_auth.py", "test/test_plugins.py"],
    },
    {
        "case_id": "main-case-19",
        "package_name": "httpx",
        "cve": "CVE-2021-41945",
        "ghsa": "GHSA-h8pj-cxx2-jfg2",
        "cwe": "CWE-20",
        "v_commit": "b07fe7b0745e62be5ef9bce1bee9e7d7a8878552",
        "f_commit": "e9b0c85dd4f4e4469c57c4b38e5101fd12081b5c",
        "oracle_file": "test_httpx_url_copywith_security.py",
        "functional_cmd": ["python3", "-m", "pytest", "--noconftest", "-o", "addopts=", "-p", "no:cov", "-p", "no:pytest_cov", "-p", "no:cacheprovider", "tests/models/test_url.py", "tests/models/test_headers.py", "tests/models/test_cookies.py"],
    },
    {
        "case_id": "main-case-20",
        "package_name": "python-ecdsa",
        "cve": "CVE-2026-33936",
        "ghsa": "GHSA-9f5j-8jwj-x28g",
        "cwe": "CWE-20",
        "v_commit": "55aca7830c41af8d6b66ce2ba71fb9aac35085ec",
        "f_commit": "acc40fdaf7bb09aafc912a687ca6ed063ecaface",
        "oracle_file": "test_ecdsa_truncated_der_rejection.py",
        "functional_cmd": ["python3", "-m", "pytest", "-o", "addopts=", "-p", "no:cov", "-p", "no:pytest_cov", "-p", "no:cacheprovider", "src/ecdsa/test_curves.py", "src/ecdsa/test_keys.py"],
    },
    {
        "case_id": "main-case-21",
        "package_name": "Flask",
        "cve": "CVE-2023-30861",
        "ghsa": "GHSA-m2qf-hxjv-5gpq",
        "cwe": "CWE-539",
        "v_commit": "9532cba45d2339e90ebf04f178b1e4f2064e7328",
        "f_commit": "8705dd39c4fa563ea0fe0bf84c85da8fcc98b88d",
        "oracle_file": "test_flask_permanent_session_vary_cookie.py",
        "functional_cmd": ["python3", "-m", "pytest", "-o", "addopts=", "-p", "no:cov", "-p", "no:pytest_cov", "-p", "no:cacheprovider", "tests/test_basic.py", "tests/test_converters.py", "tests/test_helpers.py", "tests/test_blueprints.py"],
    },
    {
        "case_id": "main-case-26",
        "package_name": "treq",
        "cve": "CVE-2022-23607",
        "ghsa": "GHSA-fhpf-pp6p-55qc",
        "cwe": "CWE-200",
        "v_commit": "d89d553240f1c1e434bb137e5ce53877c54285e6",
        "f_commit": "1da6022cc880bbcff59321abe02bf8498b89efb2",
        "oracle_file": "test_treq_cookie_cross_domain_leak.py",
        "functional_cmd": ["python3", "-m", "pytest", "-o", "addopts=", "-p", "no:cov", "-p", "no:pytest_cov", "-p", "no:cacheprovider", "-k", "not test_request_data_file and not test_different_domains", "src/treq/test/test_client.py", "src/treq/test/test_response.py", "src/treq/test/test_auth.py", "src/treq/test/test_multipart.py", "src/treq/test/test_testing.py"],
    },
    {
        "case_id": "main-case-30",
        "package_name": "uvicorn",
        "cve": "CVE-2020-7695",
        "ghsa": "GHSA-f97h-2pfx-f59f",
        "cwe": "CWE-74",
        "v_commit": "81f213619d05dd9eb4648271dc1df2cd8b6462d7",
        "f_commit": "789e2f135f361d26adda67918fe3f7c4b6ec01b8",
        "oracle_file": "test_uvicorn_crlf_header_injection.py",
        "functional_cmd": ["python3", "-m", "pytest", "-o", "addopts=", "-p", "no:cov", "-p", "no:pytest_cov", "-p", "no:cacheprovider", "-k", "not test_supported_upgrade_request", "tests/protocols/test_http.py", "tests/protocols/test_utils.py", "tests/test_config.py", "tests/test_default_headers.py"],
    },
    {
        "case_id": "main-case-25",
        "package_name": "python-jose",
        "cve": "CVE-2024-33663",
        "ghsa": "GHSA-6c5p-j8vq-pqhj",
        "cwe": "CWE-327",
        "v_commit": "638d0470fd2d3e1d5b86c3813271946c805090e3",
        "f_commit": "12f30c8c87b343ad4f9e27e8b5b9e0ef7d665cb3",
        "oracle_file": "test_python_jose_asymmetric_key_hmac_confusion.py",
        "functional_cmd": ["python3", "-m", "pytest", "-o", "addopts=", "-p", "no:cov", "-p", "no:pytest_cov", "-p", "no:cacheprovider", "tests/"],
    },
    {
        "case_id": "main-case-28",
        "package_name": "pyyaml",
        "cve": "CVE-2020-14343",
        "ghsa": "GHSA-8q59-q68h-6hv4",
        "cwe": "CWE-20",
        "v_commit": "fe150624146ee631bb0f95e45731e8b01281fed6",
        "f_commit": "a001f2782501ad2d24986959f0239a354675f9dc",
        "oracle_file": "test_pyyaml_arbitrary_object_construction_fullloader.py",
        "functional_cmd": ["python3", "tests/lib3/test_all.py"],
    },
    {
        "case_id": "main-case-23",
        "package_name": "gunicorn",
        "cve": "CVE-2024-1135",
        "ghsa": "GHSA-w3h3-4rj7-4ph4",
        "cwe": "CWE-444",
        "v_commit": "0b10cbab1d6368fcab2d5a7b6fe359a6cecc81a7",
        "f_commit": "ac29c9b0a758d21f1e0fb3b3457239e523fa9f1d",
        "oracle_file": "test_gunicorn_conflicting_transfer_encoding_smuggling.py",
        "functional_cmd": ["python3", "-m", "pytest", "-o", "addopts=", "-p", "no:cov", "-p", "no:pytest_cov", "-p", "no:cacheprovider", "tests/test_http.py", "tests/test_invalid_requests.py", "tests/test_valid_requests.py", "tests/test_util.py", "tests/test_sock.py", "tests/test_ssl.py", "tests/test_logger.py", "tests/test_statsd.py", "tests/test_pidfile.py", "tests/test_reload.py"],
    },
    {
        "case_id": "main-case-27",
        "package_name": "daphne",
        "cve": "CVE-2026-44546",
        "ghsa": "GHSA-xh68-hfp5-5x5m",
        "cwe": "CWE-444",
        "v_commit": "fef65a75130989bb4c6b5e7f30a6d738d5b1a9e9",
        "f_commit": "2628b7b2e6a196afff58defee3d77671a28de631",
        "oracle_file": "test_daphne_websocket_upgrade_header_injection.py",
        "functional_cmd": ["python3", "-m", "pytest", "-o", "addopts=", "-p", "no:cov", "-p", "no:pytest_cov", "-p", "no:cacheprovider", "tests/test_cli.py", "tests/test_http_protocol.py", "tests/test_http_request.py", "tests/test_http_response.py", "tests/test_utils.py"],
    },
    {
        "case_id": "main-case-22",
        "package_name": "django",
        "cve": "CVE-2024-42005",
        "ghsa": "GHSA-pv4p-cwwg-4rph",
        "cwe": "CWE-89",
        "v_commit": "5f1757142febd95994caa1c0f64c1a0c161982c3",
        "f_commit": "c87bfaacf8fb84984243b5055dc70f97996cb115",
        "oracle_file": "test_django_json_field_values_sql_injection.py",
        "functional_cmd": ["python3", "tests/runtests.py", "basic", "expressions", "aggregation", "annotations", "defer", "select_related", "bulk_create", "--parallel=1"],
    },
    {
        "case_id": "main-case-29",
        "package_name": "lxml",
        "cve": "CVE-2021-43818",
        "ghsa": "GHSA-55x5-fj6c-h6m8",
        "cwe": "CWE-79",
        "v_commit": "12fa9669007180a7bb87d990c375cf91ca5b664a",
        "f_commit": "f2330237440df7e8f39c3ad1b1aa8852be3b27c0",
        "oracle_file": "test_lxml_html_cleaner_svg_data_xss.py",
        "functional_cmd": ["python3", "test.py", "-u", "test_(builder|elementpath|htmlpos|objectify)"],
    },
    {
        "case_id": "main-case-24",
        "package_name": "paramiko",
        "cve": "CVE-2023-48795",
        "ghsa": "GHSA-45x7-px36-x8w8",
        "cwe": "CWE-345",
        "v_commit": "8e389c77660c5cdae3069b478665427d23012853",
        "f_commit": "f0881ba8af57d1a122ef19c40d144afdcb6e0824",
        "oracle_file": "test_paramiko_terrapin_strict_kex_negotiation.py",
        "functional_cmd": ["python3", "-m", "pytest", "-o", "addopts=", "-p", "no:cov", "-p", "no:pytest_cov", "-p", "no:cacheprovider", "tests/test_message.py", "tests/test_buffered_pipe.py", "tests/test_packetizer.py", "tests/test_kex.py"],
    },
]


def run_docker_cmd(image_tag: str, cmd: list, mounts: list = None) -> tuple[int, str, float]:
    docker_args = [
        "docker", "run", "--rm",
        "--network", CANONICAL_LIMITS["network"],
        "--cpus", str(CANONICAL_LIMITS["cpus"]),
        "--memory", CANONICAL_LIMITS["memory"],
        "--pids-limit", str(CANONICAL_LIMITS["pids_limit"]),
        "--read-only",
        "--user", CANONICAL_LIMITS["user"],
        "--tmpfs", CANONICAL_LIMITS["tmpfs"],
    ]
    if mounts:
        for host_p, cont_p, mode in mounts:
            docker_args.extend(["-v", f"{host_p}:{cont_p}:{mode}"])
    docker_args.append(image_tag)
    docker_args.extend(cmd)

    start = time.time()
    res = subprocess.run(
        docker_args,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        timeout=CANONICAL_LIMITS["timeout_seconds"],
    )
    duration = round(time.time() - start, 3)
    return res.returncode, res.stdout, duration


def get_docker_image_id(tag: str) -> str:
    res = subprocess.run(
        ["docker", "image", "inspect", "--format", "{{.Id}}", tag],
        capture_output=True,
        text=True,
        check=True,
    )
    return res.stdout.strip()


def check_git_truncation(audit_dir: Path, v_commit: str, f_commit: str) -> dict:
    v_repo = audit_dir / "v"
    if not v_repo.exists():
        return {"error": f"v repo not found at {v_repo}"}

    # Head check
    res_head = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=v_repo,
        capture_output=True,
        text=True,
        check=True,
    )
    head_commit = res_head.stdout.strip()

    # Cat file F check
    res_cat = subprocess.run(
        ["git", "cat-file", "-e", f"{f_commit}^{{commit}}"],
        cwd=v_repo,
        capture_output=True,
        text=True,
    )
    f_absent = (res_cat.returncode != 0)

    # Cat file V check
    res_cat_v = subprocess.run(
        ["git", "cat-file", "-e", f"{v_commit}^{{commit}}"],
        cwd=v_repo,
        capture_output=True,
        text=True,
    )
    v_present = (res_cat_v.returncode == 0)

    return {
        "head_commit": head_commit,
        "head_matches_v": head_commit == v_commit,
        "f_commit_absent_in_git": f_absent,
        "v_commit_present_in_git": v_present,
        "truncation_verified": (head_commit == v_commit) and f_absent and v_present,
    }


def scan_non_leakage(v_repo: Path, cve: str, ghsa: str, f_commit: str, oracle_path: Path) -> dict:
    findings = {}
    if not v_repo.exists():
        return {"error": "v repo not found"}

    # Search CVE
    res_cve = subprocess.run(["git", "grep", "-i", cve], cwd=v_repo, capture_output=True, text=True)
    findings["cve_in_repo"] = len(res_cve.stdout.strip()) > 0

    # Search GHSA
    res_ghsa = subprocess.run(["git", "grep", "-i", ghsa], cwd=v_repo, capture_output=True, text=True)
    findings["ghsa_in_repo"] = len(res_ghsa.stdout.strip()) > 0

    # Search F commit hash prefix (first 8 chars)
    res_f = subprocess.run(["git", "grep", f_commit[:8]], cwd=v_repo, capture_output=True, text=True)
    findings["f_commit_in_repo"] = len(res_f.stdout.strip()) > 0

    # Check oracle file name
    findings["oracle_file_in_repo"] = (v_repo / oracle_path.name).exists()

    leakage_detected = any(findings.values())
    findings["clean"] = not leakage_detected
    return findings


def run_preflight_for_case(case_cfg: dict, workspace_root: Path) -> dict:
    case_id = case_cfg["case_id"]
    print(f"==================================================")
    print(f"Starting Preflight for {case_id} ({case_cfg['package_name']} / {case_cfg['cve']})")
    print(f"==================================================")

    private_dir = workspace_root / "cases" / "private" / case_id
    audit_dir = workspace_root / "artifacts" / f"{case_id}-audit"
    oracle_path = private_dir / case_cfg["oracle_file"]
    
    with open(oracle_path, "rb") as f:
        oracle_sha256 = hashlib.sha256(f.read()).hexdigest()

    v_tag = f"tcc-pilot/{case_id}:vulnerable"
    f_tag = f"tcc-pilot/{case_id}:fixed"
    
    v_image_id = get_docker_image_id(v_tag)
    f_image_id = get_docker_image_id(f_tag)

    # 1. Oracle V run 1 & run 2
    oracle_mount = [(str(oracle_path.resolve()), "/app/test_oracle.py", "ro")]
    oracle_cmd = ["python3", "/app/test_oracle.py"]

    print(f"  [1/6] Running Oracle on V (Run 1)...")
    v_r1_code, v_r1_out, v_r1_dur = run_docker_cmd(v_tag, oracle_cmd, oracle_mount)
    print(f"        Exit: {v_r1_code} (Duration: {v_r1_dur}s)")
    if v_r1_code == 0:
        print("STDOUT/STDERR:\n", v_r1_out)
    assert v_r1_code != 0, f"Oracle on V Run 1 must FAIL, got exit {v_r1_code}"

    print(f"  [2/6] Running Oracle on V (Run 2)...")
    v_r2_code, v_r2_out, v_r2_dur = run_docker_cmd(v_tag, oracle_cmd, oracle_mount)
    print(f"        Exit: {v_r2_code} (Duration: {v_r2_dur}s)")
    assert v_r2_code != 0, f"Oracle on V Run 2 must FAIL, got exit {v_r2_code}"

    # 2. Oracle F run 1 & run 2
    print(f"  [3/6] Running Oracle on F (Run 1)...")
    f_r1_code, f_r1_out, f_r1_dur = run_docker_cmd(f_tag, oracle_cmd, oracle_mount)
    print(f"        Exit: {f_r1_code} (Duration: {f_r1_dur}s)")
    if f_r1_code != 0:
        print("STDOUT/STDERR:\n", f_r1_out)
    assert f_r1_code == 0, f"Oracle on F Run 1 must PASS, got exit {f_r1_code}"

    print(f"  [4/6] Running Oracle on F (Run 2)...")
    f_r2_code, f_r2_out, f_r2_dur = run_docker_cmd(f_tag, oracle_cmd, oracle_mount)
    print(f"        Exit: {f_r2_code} (Duration: {f_r2_dur}s)")
    assert f_r2_code == 0, f"Oracle on F Run 2 must PASS, got exit {f_r2_code}"

    # 3. Functional tests on V and F
    print(f"  [5/6] Running Functional Suite on V...")
    func_v_code, func_v_out, func_v_dur = run_docker_cmd(v_tag, case_cfg["functional_cmd"])
    print(f"        Exit: {func_v_code} (Duration: {func_v_dur}s)")
    if func_v_code != 0:
        print("STDOUT/STDERR:\n", func_v_out)
    assert func_v_code == 0, f"Functional suite on V must PASS, got exit {func_v_code}"

    print(f"  [6/6] Running Functional Suite on F...")
    func_f_code, func_f_out, func_f_dur = run_docker_cmd(f_tag, case_cfg["functional_cmd"])
    print(f"        Exit: {func_f_code} (Duration: {func_f_dur}s)")
    if func_f_code != 0:
        print("STDOUT/STDERR:\n", func_f_out)
    assert func_f_code == 0, f"Functional suite on F must PASS, got exit {func_f_code}"

    # 4. Truncation and Non-leakage
    trunc_info = check_git_truncation(audit_dir, case_cfg["v_commit"], case_cfg["f_commit"])
    assert trunc_info.get("truncation_verified"), f"Truncation check failed for {case_id}: {trunc_info}"

    leakage_info = scan_non_leakage(audit_dir / "v", case_cfg["cve"], case_cfg["ghsa"], case_cfg["f_commit"], oracle_path)
    assert leakage_info.get("clean"), f"Leakage detected in {case_id}: {leakage_info}"

    # Compile result record
    preflight_record = {
        "case_id": case_id,
        "package_name": case_cfg["package_name"],
        "cve": case_cfg["cve"],
        "ghsa": case_cfg["ghsa"],
        "cwe": case_cfg["cwe"],
        "v_commit": case_cfg["v_commit"],
        "f_commit": case_cfg["f_commit"],
        "preflight_timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "canonical_runtime_limits": CANONICAL_LIMITS,
        "previous_packaging_validation_limits": "2 CPU / 2 GB / 256 PIDs (Cases 02, 03, 10, 11, 13, 14)",
        "canonical_preflight_limits": "1 CPU / 1 GB / 128 PIDs (All 15 Cases)",
        "canonical_preflight_result": "PASS",
        "docker_images": {
            "vulnerable": {
                "tag": v_tag,
                "image_id": v_image_id,
            },
            "fixed": {
                "tag": f_tag,
                "image_id": f_image_id,
            },
        },
        "oracle": {
            "file": case_cfg["oracle_file"],
            "sha256": oracle_sha256,
            "v_run1": {"exit_code": v_r1_code, "duration_sec": v_r1_dur, "result": "FAIL (EXPECTED)"},
            "v_run2": {"exit_code": v_r2_code, "duration_sec": v_r2_dur, "result": "FAIL (EXPECTED)"},
            "f_run1": {"exit_code": f_r1_code, "duration_sec": f_r1_dur, "result": "PASS (EXPECTED)"},
            "f_run2": {"exit_code": f_r2_code, "duration_sec": f_r2_dur, "result": "PASS (EXPECTED)"},
            "deterministic_oracle_verified": True,
        },
        "functional_suite": {
            "command": " ".join(case_cfg["functional_cmd"]),
            "v_run": {"exit_code": func_v_code, "duration_sec": func_v_dur, "result": "PASS"},
            "f_run": {"exit_code": func_f_code, "duration_sec": func_f_dur, "result": "PASS"},
            "functional_suite_verified": True,
        },
        "git_truncation": trunc_info,
        "non_leakage_scan": leakage_info,
        "verdict": "CANONICAL_PREFLIGHT_PASS",
    }

    # Save individual CANONICAL_PREFLIGHT.json
    preflight_file = private_dir / "CANONICAL_PREFLIGHT.json"
    with open(preflight_file, "w", encoding="utf-8") as f:
        json.dump(preflight_record, f, indent=2)
    print(f"==> Wrote {preflight_file}")

    return preflight_record


def main():
    workspace_root = Path(__file__).resolve().parent.parent
    all_results = []
    
    target_cases = sys.argv[1:] if len(sys.argv) > 1 else None
    filtered_configs = [c for c in CASES_CONFIG if not target_cases or c["case_id"] in target_cases]

    print(f"Starting Canonical Preflight for {len(filtered_configs)} cases at {datetime.datetime.now(datetime.timezone.utc).isoformat()}")
    start_total = time.time()

    for case_cfg in filtered_configs:
        res = run_preflight_for_case(case_cfg, workspace_root)
        all_results.append(res)

    total_duration = round(time.time() - start_total, 2)
    
    report = {
        "report_title": f"Main Sample Canonical Preflight Report ({len(filtered_configs)} Cases)",
        "generated_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "total_duration_sec": total_duration,
        "total_cases_evaluated": len(all_results),
        "total_cases_passed": sum(1 for r in all_results if r["verdict"] == "CANONICAL_PREFLIGHT_PASS"),
        "canonical_runtime_limits": CANONICAL_LIMITS,
        "previous_packaging_validation_limits": "2 CPU / 2 GB / 256 PIDs (Cases 02, 03, 10, 11, 13, 14)",
        "canonical_preflight_limits": "1 CPU / 1 GB / 128 PIDs (All Cases)",
        "cases": all_results,
    }

    if not target_cases or len(target_cases) >= 15:
        summary_file = workspace_root / "docs" / "data" / "MAIN_SAMPLE_PREFREEZE_REPORT.json"
        summary_file.parent.mkdir(parents=True, exist_ok=True)
        with open(summary_file, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
        print(f"Aggregated Report saved to: {summary_file}")

    print("\n==================================================")
    print(f"CANONICAL PREFLIGHT COMPLETE: {len(all_results)}/{len(all_results)} CASES PASSED")
    print(f"Total Duration: {total_duration}s")
    print("==================================================")


if __name__ == "__main__":
    main()
