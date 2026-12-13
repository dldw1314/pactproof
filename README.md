# PactProof

Five standalone GenVM v0.4 contracts for checking software delivery commitments against public PyPI records. A maintainer, grant reviewer or DAO can compare an agreed version, date or artifact digest with what the registry reports and cite the resulting StudioNet case.

## Example

Did requests 2.32.3 ship by May 29, 2024 UTC? Open ReleaseProof in Studio, select `verify` and enter these three strings separately.

- nonce: `review01` (change for each new observation)
- package: `requests`
- terms_json: `["2.32.3","2024-05-29"]`

Approve the estimated testnet fee. Once finalized, call `get_case` with the lowercase sender address, a hyphen and your nonce. An ON_TIME result means at least one currently active file was uploaded by that day. The evidence files below include read keys for existing cases, so a reviewer can inspect them without writing a transaction.

## Verify the implementation

- [Contract interfaces and example inputs](CONTRACTS.md)
- [Consensus and limitations](DECISIONS.md)
- [Source files](contracts/) and [test receipts](evidence/)
- Run offline policy tests with `python -m unittest discover -s tests -v` using Python 3.12.
- Install `genlayer-py==0.19.0` and run `python studio.py` from the repository root to recheck saved receipts and read state. To run fresh deployments, use a separate clean copy with an empty evidence directory. This consumes StudioNet test fees. The script uses disposable accounts and never stores keys. Changed source hashes trigger new deployments.

## StudioNet deployments

- DisputeResolver · [Explorer](https://explorer-studio.genlayer.com/address/0xC0904e8aB9615eC2CA12B8639672f18EBEBdCd88) · [Studio](https://studio.genlayer.com/?import-contract=0xC0904e8aB9615eC2CA12B8639672f18EBEBdCd88) · [Evidence](evidence/DisputeResolver.json)
- GrantProof · [Explorer](https://explorer-studio.genlayer.com/address/0xf6f1D0F6d343F9EF4Cecff020463B3BB2EEFBf71) · [Studio](https://studio.genlayer.com/?import-contract=0xf6f1D0F6d343F9EF4Cecff020463B3BB2EEFBf71) · [Evidence](evidence/GrantProof.json)
- OpenSourceProof · [Explorer](https://explorer-studio.genlayer.com/address/0x2015BD70872CfC7ad3a9f216c67931ad4c58Db93) · [Studio](https://studio.genlayer.com/?import-contract=0x2015BD70872CfC7ad3a9f216c67931ad4c58Db93) · [Evidence](evidence/OpenSourceProof.json)
- ReleaseProof · [Explorer](https://explorer-studio.genlayer.com/address/0x8B34570707bF1d7B369D14301e3edB7D6410CEe4) · [Studio](https://studio.genlayer.com/?import-contract=0x8B34570707bF1d7B369D14301e3edB7D6410CEe4) · [Evidence](evidence/ReleaseProof.json)
- RoadmapProof · [Explorer](https://explorer-studio.genlayer.com/address/0xd72f03CeF43451373AD345429a8a72957564Bb32) · [Studio](https://studio.genlayer.com/?import-contract=0xd72f03CeF43451373AD345429a8a72957564Bb32) · [Evidence](evidence/RoadmapProof.json)
