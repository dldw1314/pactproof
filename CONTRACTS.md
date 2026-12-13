# Interface

All five contracts expose verify(nonce, package, terms_json) and get_case(key). Supply a canonical lowercase PyPI package slug, a fresh lowercase alphanumeric nonce of 1-32 characters and a JSON array encoded as a string. The examples use requests. Versions must match registry spelling. Dates are inclusive UTC days. H below stands for the complete lowercase SHA-256 of the expected file.

| Contract | JSON input | Rule |
| --- | --- | --- |
| ReleaseProof | ["2.32.3","2024-05-29"] | Earliest non-yanked upload. ON_TIME or LATE. |
| OpenSourceProof | ["2.32.3","Apache-2.0"] | Active source archive plus exact license metadata. DECLARATION_MATCH, REVIEW_REQUIRED or NO_ACTIVE_SDIST. Accepts MIT, Apache-2.0, BSD-2-Clause, BSD-3-Clause and ISC. |
| RoadmapProof | [["2.32.2","2024-05-29"],["2.32.3","2024-05-29"]] | Two to four distinct milestones in deadline order. ALL_ON_TIME, ALL_LATE, MIXED or INCOMPLETE_EVIDENCE with per-version observations. |
| GrantProof | ["2.32.3","2024-05-29","H"] | Locate the promised digest, check withdrawal and deadline. DELIVERED, LATE, YANKED or HASH_NOT_LISTED. |
| DisputeResolver | ["2.32.3","H"] | Compare filenames, SHA-256 values and yanked flags across the version and project endpoints. CONFLICT takes precedence over CORROBORATED or NOT_ACTIVE. |

Example H for requests-2.32.3.tar.gz:

`55365417734eb18255590a9ff9eb97e9e1da868d4ccd6402399eaf68af20a760`

Invalid terms reject the write. Missing, malformed or unavailable evidence normally yields INSUFFICIENT_EVIDENCE or an unknown milestone. A failed transaction is not a verdict. Unknown case keys return {}. Each JSON receipt includes the deployment, write, read key, and observed output.
