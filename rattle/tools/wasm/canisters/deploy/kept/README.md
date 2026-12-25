# The kept ICRC-1 ledger, built for a test deploy

`icrc1_ledger.wasm` is the release module of `icrc1_ledger` at commit 7d3f5a9d7 of `wasm-backend-icrc1-proved`, with
its Candid interface, `icrc1_ledger.did`, as the public custom section `candid:service`. It is a kept module: an
upgrade that keeps the memory keeps the ledger's state. The sources in this branch are older; use that commit's.

How it was built, from `rattle/` at 7d3f5a9d7:

```bash
bazel build //tools/wasm/canisters:icrc1_ledger_wasm
```

```bash
wasm-opt -O3 --optimize-instructions --enable-memory64 --enable-bulk-memory bazel-bin/tools/wasm/canisters/icrc1_ledger_wasm.wasm -o release.wasm
```

```bash
python3 add_section.py release.wasm tools/wasm/canisters/icrc1_ledger.did icrc1_ledger.wasm
```

`wasm-opt` is Binaryen version 133, and `add_section.py` is beside this file.

| | Bytes | SHA-256 |
|---|---|---|
| `release.wasm` | 181,453 | `53b24f2b0f6b1041f8a9dfb6ad00fb14b793d81b145459f3dde930e0a58541dc` |
| `icrc1_ledger.wasm`, with the section | 182,970 | `f16f5cecded84dd39425c8833549fa27d801e7a15d3549d23d18a9820390e788` |

The section is appended by a script and not by `ic-wasm`, which writes the whole module again: its output is
185,147 bytes, with other bytes of code. Without the section, `icrc1_ledger.wasm` is `release.wasm` byte for byte.

Checked on `icrc1_ledger.wasm` itself, on PocketIC 15.0.0:
- the 276 cases of `cases.txt` at 7d3f5a9d7 for the ledger's canisters, the upgrades among them: all pass;
- DFINITY's ICRC-1 suite: 8 of 8;
- `wasm-tools validate` accepts it, and `ic-wasm` 1.0.0 reads the interface back.

Before deploying:
- **Install it new.** A ledger from an earlier build without kept memory, such as the one in the folder above, can't
  be upgraded to it. A reinstall loses all its balances.
- **Upgrade it with the option that keeps the memory** (`wasm_memory_persistence = keep`). What is refused, and which
  upgrades lose the state, is in `NOTES-deploy.md` at 7d3f5a9d7, "Upgrades".
- The state's name and type are for good once it is installed: a later module has to have both.
- The minting account can't have an initial balance. Install with `initial_balances = vec {}` and mint by a transfer
  from the minting account.

The install argument is the one in the README of the folder above.
