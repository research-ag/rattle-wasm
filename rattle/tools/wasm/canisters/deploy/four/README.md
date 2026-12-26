# Version four of the ICRC-1 ledger, built for an upgrade from version three

This is no release of the ledger, and this branch is not meant for a pull request. The sources are the ledger
branch `wasm-backend-icrc1-proved` at `7688520a2`, which this branch is cut from.

`icrc1_ledger_four.wasm` is the release module of `icrc1_ledger_four`, with its Candid interface,
`icrc1_ledger_four.did`, as the public custom section `candid:service`. It is version three's ledger with the count
of transfers under the proofs: the same two kept statics, the same methods and the same interface. The `.did` file
is version three's, byte for byte, under version four's name. What version four is and what its contracts say, at
length: `ledger_core/NOTES.md`, "The count under the proofs (version four)".

How it was built, from `rattle/`:

```bash
bazel build //tools/wasm/canisters:icrc1_ledger_four_wasm //tools/wasm/canisters:icrc1_ledger_three.did
```

```bash
wasm-opt -O3 --optimize-instructions --enable-memory64 --enable-bulk-memory bazel-bin/tools/wasm/canisters/icrc1_ledger_four_wasm.wasm -o four.wasm
```

```bash
python3 add_section.py four.wasm bazel-bin/tools/wasm/canisters/icrc1_ledger_three.did icrc1_ledger_four.wasm
```

`wasm-opt` is Binaryen version 133. `add_section.py` is the script of the folder `deploy/kept` of the branch
`wasm-backend-icrc1-artifacts`; it is not copied here.

| | Bytes | SHA-256 |
|---|---|---|
| `four.wasm`, without the section | 182,873 | `31126602eba829224e3a5409623458fd92525ce8d687d97a627f7f1f323b1072` |
| `icrc1_ledger_four.wasm` | 184,430 | `b96d7b9cfd8a158a3bb4bb61c07301aa32479209794a6bc2e54c1c53f195919c` |
| `icrc1_ledger_four.did` | 1,528 | `fa05afd5e57c2133244e652710a1f37b9bb5f3249f464b4e0e3883181ed10825` |

Without its section the file is the output of `wasm-opt` byte for byte, and the section holds the bytes of the
`.did` file.

The same tree and the same tools give the three earlier files again, byte for byte. They are not copied here.

| Earlier file | Where it is | SHA-256 |
|---|---|---|
| The kept ledger, `icrc1_ledger.wasm` | `deploy/kept` of `wasm-backend-icrc1-artifacts` | `f16f5cecded84dd39425c8833549fa27d801e7a15d3549d23d18a9820390e788` |
| Version three, `icrc1_ledger_three.wasm` | `deploy/three` of `wasm-backend-icrc1-shell-counter-artifact` | `eb43968c41f993c1ba3789b58a035362d3ba5d764649618a6212e5b07a7426c6` |
| The way back, `icrc1_ledger_drops_count.wasm` | the same folder | `f15843d3ae5958f9aceb01bc0e638187b751be9ffae83a82107d7cdabf01be41` |

## What version four keeps

From `mir_to_wasm dump-canister --kept --keep icrc1_ledger::STATE --keep icrc1_ledger::TRANSFERS`. The two by the
command's word:

| Static | Bytes | Fingerprint of its type |
|---|---|---|
| `icrc1_ledger::STATE` | 312 | `749f32155ac3b8e3` |
| `icrc1_ledger::TRANSFERS` | 16 | `f5a9be2c602ca97f` |

Both are as in version three's file. The fifteen others are the library's, of the heap and of the runtime, each
with the size and the fingerprint that it has there too:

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

## What an upgrade should see

From version three's file, with balances, transfers and a count in it:

1. An upgrade to `icrc1_ledger_four.wasm` with the option that keeps the memory
   (`wasm_memory_persistence = keep`) is taken. Every query of the ledger answers as before the upgrade, and
   `transfer_count` says what it said before: the same number in the same bytes.
2. Each transfer that replies `Ok` makes the count one more: a mint and a burn too. A transfer that replies `Err`,
   or is rejected, leaves it. The index in `Ok` goes on from before the upgrade.
3. An upgrade of version four onto itself, with the same option, keeps the count.
4. An upgrade back to version three's file, with the same option, is taken: version three has the state and the
   count, and counts on. Version four takes that memory again.
5. An upgrade to the kept ledger's module, with the same option, is refused: "kept: the memory has a static that
   this module neither has nor drops: icrc1_ledger::TRANSFERS". The canister keeps version four, the state and
   the count.
6. An upgrade to `icrc1_ledger_drops_count.wasm`, with the same option, is taken: the state is as it was, and
   `transfer_count` is no method again. A later upgrade to version four starts the count at 0.
7. An upgrade without the option, or with `replace`, is refused, to version four and from it.

A kept ledger that never ran version three is upgraded to version four in the same way, and its count starts at 0.

The count after an upgrade from version three is the count that version three left. Version three is not proved,
so nothing is proved of that number; version four's contracts say what each call does to it from there.

## Checked

On this file, with the three earlier files above, on PocketIC 15.0.0:

- the 87 cases of version four in `cases.txt`, which go through the steps above: all pass. Version two, which has
  no published file, was the tree's release module in them;
- DFINITY's ICRC-1 suite on `icrc1_ledger_four.wasm`: 8 of 8;
- 24 more cases, which are not in `cases.txt`: from version three, an upgrade to version four with `replace`, or
  without the option, is refused and changes nothing, and with `keep` it is taken; from version four, an upgrade
  with `replace` onto itself, to version three and to `icrc1_ledger_drops_count.wasm` is refused, and so is one
  onto itself without the option: all pass;
- `wasm-tools validate` accepts the module.

Not checked: anything on the Internet Computer itself, and reading the interface back with `ic-wasm`.
