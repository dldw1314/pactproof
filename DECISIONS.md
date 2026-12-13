# Design decisions

## Agreement

Each validator retrieves registry data inside a nondeterministic block. The policy checks project and version identity, reduces records to relevant fields, and produces sorted JSON. GenLayer strict equality applies to that result. It does not require agreement on volatile page fields. No LLM is used. A change during consensus can prevent agreement. Inspect both the lifecycle and execution result before trusting a read.

## What the record proves

The key is scoped to the caller and cannot be overwritten. A recheck creates a separate observation with a new nonce. The caller supplies the terms. Reviewers must compare them against the original commitment, including the package identity and any pre-agreed digest. This toolkit does not prove the terms were agreed before delivery or that the caller is the publisher.

## Limits

Both dispute endpoints belong to PyPI. Agreement checks internal consistency, not independent provenance. Registry data can change. A yanked file can affect later deadline checks. Hashes are registry declarations, not local recomputations. License metadata and archive presence cannot establish legal compliance or source completeness. No funds are transferred.

The request host is fixed. Source size, temporary outages or execution limits can block large projects. A missing release cannot prove non-delivery. Consumers should route missing evidence and conflicts to review and avoid automatic payouts.
