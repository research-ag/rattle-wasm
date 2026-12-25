# The ICRC-1 ledger, built for a test deploy

A later build, a kept module whose state survives upgrades, is in [`kept`](kept/README.md).

`icrc1_ledger.wasm` is the release module of `icrc1_ledger` (`../icrc1_ledger.rt`) at commit c712dae20, the tip of
`wasm-backend-icrc1-proved`. `icrc1_ledger.did` is its Candid interface, copied from the header comment of
`icrc1_ledger.rt`, with the install argument on the service. `SHA256SUMS` has the checksums of both.

How it was built, from `rattle/` at c712dae20:

```bash
bazel build //tools/wasm/canisters:icrc1_ledger_wasm
```

```bash
wasm-opt -O3 --optimize-instructions --enable-memory64 --enable-bulk-memory bazel-bin/tools/wasm/canisters/icrc1_ledger_wasm.wasm -o icrc1_ledger.wasm
```

The Bazel target runs the MIR optimizer and the tool. `wasm-opt` is Binaryen version 133. The module is 137,084
bytes and has a 64-bit memory; `wasm-tools validate` accepts it. These are the same bytes that the 143 ledger lines of
`../cases.txt` ran on, on PocketIC 15.0.0. It has no metadata section: `ic-wasm` hasn't been run on it.

Before deploying:
- The ledger has no stable memory yet. An upgrade or a reinstall starts from an empty ledger, and all balances are
  lost.
- The minting account can't have an initial balance: the install traps with `init: the minting account can't have
  an initial balance`. With the minting account as the controller, install with `initial_balances = vec {}` and
  mint by a transfer from the minting account.
- A mint has no fee and no upper bound but the 64-bit supply. Amounts, balances and the supply are `u64`s.

An install argument, with the minting account's principal in place of `MINTER`:

```candid
(record { token_name = "Test Token"; token_symbol = "TT"; decimals = 8 : nat8; transfer_fee = 10_000 : nat; minting_account = record { owner = principal "MINTER" }; initial_balances = vec {} })
```
