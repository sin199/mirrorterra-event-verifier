# MirrorTerra Event Verifier
A standalone, read-only receipt verifier for public simulation event h:366499.
No account or wallet is required. This is not proof of identity, paid work, or independent truth.

- Finalized transaction: https://ccdexplorer.io/testnet/transaction/2a4e37d97dea565f5d96d7eb83b62ae85db78b506d00d7bb0ca8d028fe89d981
- Registered UTC: 2026-12-06T13:34:48.604+00:00; contract 2481,0; digest `36ea10ea387b47f6f86db681bafa60b8426254350c7b602f178a7449a9be0cbb`.
- To run the browser verifier locally: unzip, run `python -m http.server 8000`, and open http://localhost:8000/.
- Or run `python verify.py --file samples/example-public-completion.json` and repeat with `example-public-completion-edited.json`. The Python CLI uses only standard libraries.
- Exact registration event and state lookup evidence are included in anchor.json. The edited file's digest returned no record. Hashes are of exact UTF-8 file bytes, including the terminal newline if present.
- The HTML sends only the digest to the Concordium testnet node; uploads are hashed locally.
