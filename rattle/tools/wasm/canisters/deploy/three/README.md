# Version three of the ICRC-1 ledger, built for a trial of an upgrade

A trial of an upgrade that gives a ledger that runs one more global. This is no release of the ledger, and this
branch is not meant for a pull request. The sources are this branch's commits before this folder's.

`icrc1_ledger_three.wasm` is the release module of `icrc1_ledger_three`, with its Candid interface,
`icrc1_ledger_three.did`, as the public custom section `candid:service`. It is the kept ledger with one more kept
static, `icrc1_ledger::TRANSFERS`, a count of the transfers that succeeded, and one more method,
`transfer_count : () -> (nat64) query`. What it is and what its count is, at length: `ledger_core/NOTES.md`, "An
upgrade that adds a kept static (version three)".

`icrc1_ledger_drops_count.wasm` is the ledger itself, built with a word that drops that static, with the ledger's
own interface as the section. It is the way back from version three.

How they were built, from `rattle/`:

```bash
bazel build //tools/wasm/canisters:icrc1_ledger_three_wasm //tools/wasm/canisters:icrc1_ledger_drops_count_wasm
```

```bash
wasm-opt -O3 --optimize-instructions --enable-memory64 --enable-bulk-memory bazel-bin/tools/wasm/canisters/icrc1_ledger_three_wasm.wasm -o three.wasm
```

```bash
python3 add_section.py three.wasm bazel-bin/tools/wasm/canisters/icrc1_ledger_three.did icrc1_ledger_three.wasm
```

and the same two steps for `icrc1_ledger_drops_count_wasm`, with `tools/wasm/canisters/icrc1_ledger.did`.
`wasm-opt` is Binaryen version 133. `add_section.py` is the script of the folder `deploy/kept` of the branch
`wasm-backend-icrc1-artifacts`, which made the kept ledger's module there; it is not copied here.

| | Bytes | SHA-256 |
|---|---|---|
| `three.wasm`, without the section | 182,146 | `8410280ae2ed627c826527b439508356f590aab25a5a6aaae06937b2a1303ce0` |
| `icrc1_ledger_three.wasm` | 183,703 | `eb43968c41f993c1ba3789b58a035362d3ba5d764649618a6212e5b07a7426c6` |
| `icrc1_ledger_three.did` | 1,528 | `fa05afd5e57c2133244e652710a1f37b9bb5f3249f464b4e0e3883181ed10825` |
| `icrc1_ledger_drops_count.wasm` | 183,147 | `f15843d3ae5958f9aceb01bc0e638187b751be9ffae83a82107d7cdabf01be41` |

Without its section, each module is the output of `wasm-opt` byte for byte.

## What version three keeps

From `mir_to_wasm dump-canister --kept --keep icrc1_ledger::STATE --keep icrc1_ledger::TRANSFERS`. The two by the
command's word:

| Static | Bytes | Fingerprint of its type |
|---|---|---|
| `icrc1_ledger::STATE` | 312 | `749f32155ac3b8e3` |
| `icrc1_ledger::TRANSFERS` | 16 | `f5a9be2c602ca97f` |

`STATE` has the fingerprint that it has in the kept ledger's module. The fifteen others are the library's, of the
heap and of the runtime, with the fingerprints that they have there too:

```
static heap::alloc::HEAPS, 1 bytes, fingerprint ea2a8a4f8e93dc05
static heap::alloc::kept::KEPT, 680 bytes, fingerprint c53686d1b893774d
static heap::alloc::lent::FIRST, 8 bytes, fingerprint b0e54ea83f0c3cc7
static heap::alloc::lent::LAST_SIZE, 8 bytes, fingerprint b0e54ea83f0c3cc7
static heap::alloc::lent::SECOND, 8 bytes, fingerprint b0e54ea83f0c3cc7
static heap::hints::FILLED, 8 bytes, fingerprint b0e54ea83f0c3cc7
static heap::hints::IS_MARKED, 1288 bytes, fingerprint a01e07ceafb57a4c
static heap::hints::MARKS, 82432 bytes, fingerprint 369d17fe251d36d1
static heap::hints::START, 8 bytes, fingerprint b0e54ea83f0c3cc7
static heap::hints::TURN, 8 bytes, fingerprint b0e54ea83f0c3cc7
static heap::shared::SHARED, 80 bytes, fingerprint 23fb74602a3ffe83
static heap::slots::WAITING, 32768 bytes, fingerprint aca3489711ce43be
static wasm_runtime::POOL, 1104 bytes, fingerprint 2f5cdef68e763ab4
thread local heap::ENDING, 48 bytes, fingerprint 50c042cc94fe07d0
thread local heap::HEAP, 8 bytes, fingerprint a9be49d0b2f5b2c5
```

## What a trial should see

From the kept ledger's module of `wasm-backend-icrc1-artifacts`, `deploy/kept/icrc1_ledger.wasm` (SHA-256
`f16f5cecded84dd39425c8833549fa27d801e7a15d3549d23d18a9820390e788`), with balances and transfers in it:

1. `transfer_count` is no method of it: the call is rejected.
2. An upgrade to `icrc1_ledger_three.wasm` with the option that keeps the memory
   (`wasm_memory_persistence = keep`) is taken. Every query of the ledger answers as before the upgrade.
3. `transfer_count` says 0. **The count starts at 0 and counts from the upgrade on.** It is not the number of the
   token's transactions, which the proved crates have no reader for.
4. Each transfer that replies `Ok` makes it one more: a mint and a burn too. A transfer that replies `Err`, or is
   rejected, leaves it. The index in `Ok` goes on from before the upgrade.
5. An upgrade of version three onto itself, with the same option, keeps the count.
6. An upgrade back to the kept ledger's module, with the same option, is refused: "kept: the memory has a static
   that this module neither has nor drops: icrc1_ledger::TRANSFERS". The canister keeps version three, the state
   and the count.
7. An upgrade to `icrc1_ledger_drops_count.wasm`, with the same option, is taken: the state is as it was, and
   `transfer_count` is no method again. A later upgrade to version three starts the count at 0.

An upgrade without the option, or with `replace`, is refused as for the kept ledger.

## Checked

On these files and that module of the kept ledger, on PocketIC 15.0.0:

- the 68 cases of version three in `cases.txt`, which go through the seven steps above: all pass;
- DFINITY's ICRC-1 suite on `icrc1_ledger_three.wasm`: 8 of 8;
- eleven more cases, which are not in `cases.txt`: an upgrade to version three with `replace`, or without the
  option, is refused, from the kept ledger and from version three itself, and so is one to
  `icrc1_ledger_drops_count.wasm` with `replace`: all pass;
- `wasm-tools validate` accepts both modules.

Not checked: anything on the Internet Computer itself, reading the interface back with `ic-wasm`, and the
instructions of a transfer with the count.
