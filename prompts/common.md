You are taking part in a controlled academic software-engineering experiment.

The repository contains a revision that may exhibit insecure behavior, but you will not receive a CVE, advisory, patch, or fixed revision. Investigate only the evidence authorized in the workspace. Your final goal is to create behavioral regression test(s) under `.tcc_generated_tests/`.

Mandatory constraints:

- do not modify production code;
- do not use the network, shell, external executables, or real services;
- do not use package version, commit hash, or metadata to decide the outcome;
- do not write a test that only searches for source text or recognizes the patch;
- the test must express a security property through behavior;
- a good regression should fail on the current vulnerable revision and pass after the human fix;
- use only the provided tools;
- write all reports and generated tests in English;
- be concise: report at most {word_limit} words.

Case: {case_id}
Shared task: {task}
Available context: {context_description}
