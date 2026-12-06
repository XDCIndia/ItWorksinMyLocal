# Missing Source and Incomplete Work (F1-F11)

> This document is copied from the Hegotá six-EIP audit bundle.
> Paths under `clients/`, `specs/`, `evidence/`, and `MANIFEST.sha256`
> refer to that separate bundle. The F2 companion report is checked in at
> `docs/hegota/F2_EXTERNAL_SOURCE_CONFIRMATION.md`.

This file is part of the audit bundle. It must be read before drawing conclusions from any COMPLETE label.

## Archive remediation status (2026-12-04; F2 provenance update 2026-12-05)

This archive copy has fixes applied for the review findings in
`TANMAY-EIP-REVIEW-ANALYSIS-2026-12-01.docx`. The supplied source declarations
and external limitations below remain authoritative.

| Finding | Status in this archive copy |
| --- | --- |
| F1 — no activated fork time / missing predeploys | **PARTIAL.** Canonical activation predeploy alloc added at `specs/hegota-activation-predeploys.alloc.json`; Geth lab genesis generation now emits all three contracts (NONCE_MANAGER nonce 1). Production activation timestamp remains an external governance decision; no timestamp was invented. |
| F2 — Besu/xOneGo private source unavailable | **OPEN — external source required.** Not substituted. Official-binary mitigation evidence recorded in `evidence/reports/F2_EXTERNAL_SOURCE_CONFIRMATION.md` (2026-12-05): authenticated `gh` still cannot access `XDCIndia/besu`/`XDCIndia/xOneGo`; `XDCIndia/besu-xdc` is public but does not contain the shipped private commit; official xOneGo `v1.4.10`/`2b962d6a` binary contains frame-tx/EIP-8141 symbols and embedded source paths; official Besu `xdc.7` `26.11-develop-06b130b` jar/class-name+string scan found no six-EIP matches. Binary evidence is not source-level audit evidence. |
| F3 — Erigon missing `db/datadir` | **FIXED.** Restored from Erigon upstream `087aa1c5b637215511b34f7fd402b2922af1568b`; `db/datadir/...` tests pass and `go build ./cmd/erigon` exits 0. |
| F4 — Geth G1 atomic-batch terminator guard omitted | **FIXED.** `unrollBatch` now guards its skip-loop for a failed unflagged terminator; regression test added; frame tests pass. |
| F5 — xOneRS `cc-secp-asm.sh` permission denied | **VERIFIED.** Bundled mode is `100755`, wrapper executes, and `cargo metadata` succeeds. |
| F6 — Nethermind unverified | **OPEN — external .NET SDK required.** |
| F7 — Nethermind provenance/attribution | **DOCUMENTED.** See §3 and `01-INVENTORY.md`. |
| F8 — no standalone EIP-8250 snapshot | **FIXED.** Added `specs/eip-8250-spec-snapshot.md` at commit `1a086d5c67cdcf3a134cc571eb4bb4b9bed6fb02`. |
| F9 — older sign-off matrix not reconciled | **OPEN — mentor/governance decision.** Added a supersession note to the matrix. |
| F10 — no shared runtime vectors | **PARTIAL — first independent run complete; divergence confirmed.** Geth reference: 29/29 (`clients/geth-baseline/docs/hegota/cross-client/evidence/logs/verify-bundled-runner-merged-geth.log`). Erigon replay: 14/29 at spec constants; 21/29 with Geth-pinned `TxValueCost=4244`; 27/29 with both `TxValueCost=4244` and `ColdStorageAccess=3000`. The remaining two failures are pre-EIP-8250 legacy wire-form cases (`fork-legacy-form-prekeyed-valid`, `fork-legacy-form-keyed-active-rejected`); the harness now requires expected rejection text before accepting a decode error, correcting an earlier false pass. This confirms the G3 constant-surface divergence, not a silent normalization. Details: `clients/geth-baseline/docs/hegota/cross-client/ERIGON_RUNTIME_REPLAY.md`; D3 decision memo: `evidence/reports/F10_CONSTANT_SURFACE_DECISION.md`. Constant-surface decision and remaining client adapters still open. |
| F11 — Erigon source-link inconsistency | **FIXED.** Source-link and Erigon phase-2 status now point to the restored buildable package state. |

## 1. Besu — no private XDC source, no six-EIP implementation

- Actual private XDC Besu source is not available locally.
- Authenticated GitHub access (2026-12-05) cannot resolve `XDCIndia/besu`. `XDCIndia/besu-xdc` is public but upstream-only and does not contain the inspected private-build commit `06b130bb7f9777721d18827d5538ce4c5573cfcf` (commit lookup returned 404).
- `/home/tanmay/src/besu-xdc` is a shallow, upstream-only clone at `3021947faa5da90603c3f2c1529da84d08989e34`. It has no XDPoS module and no six-EIP code. It is not bundled as a substitute.
- Local binary artifacts:
  - `/home/tanmay/xdc-net2040/bin/besu-v26.11-xdc.4-linux-amd64.tar.gz`
  - `/home/tanmay/xdc-net2040/bin/besu/`
  - Manifest version `26.11-develop-9b93a21`, commit hash `9b93a2179eb8fb9ab948a05824d6c566f9d4ee63`.
  - SHA-256 of tarball: `771017dd6e8f71d409a2db6b940c331380b28de0734ab35727a586bb5c315db3`.
- A scan of every bundled `lib/*.jar` entry for `FrameTransaction`, `FrameTx`, `Eip8141`, `Eip8151`, `Eip8272`, `Eip8298`, `Eip7906`, `Eip8250`, `SetCodeFrom`, `RecentRoot`, and `KeyedNonce` returned zero matches.
- Official latest release inspected on 2026-12-05: `besu-v26.11-xdc.7-linux-amd64.tar.gz` (`26.11-develop-06b130b`, SHA-256 `a1aca22e304e482b3523d94cef96b8a654f53e4cbe67ec40c00749a9368428cb`, matches published `.sha256`). An exact jar entry-name scan and a `besu-*.jar` content-string scan for the same six-EIP terms returned zero matches.
- Status: all six EIPs are BLOCKED for Besu. The inspected official binaries are chain-51/operational evidence only, not EIP evidence. Binary absence is not a substitute for source review.
- Required next step: obtain the private XDC Besu fork at or after `26.11-develop-06b130b` (or the relevant production commit), then implement/review against its `TransactionType`/`Transaction`/`MainnetEvmRegistrar`/`ProtocolSpec` architecture. See `evidence/reports/F2_EXTERNAL_SOURCE_CONFIRMATION.md`.

## 2. xOneGo — private source unavailable

- The deployed client `/home/tanmay/xdc-net2040/bin/xone-linux-amd64` is a Go binary with build path `github.com/XDCIndia/xOneGo/cmd/xone-native`.
- No local source tree exists. The remote is reported as not found. Authenticated GitHub access (2026-12-05) still cannot resolve `XDCIndia/xOneGo`; no public source tree or Go module-proxy source was found.
- Official binary inspected on 2026-12-05: `https://xdc.network/snapshots/bin/xone-linux-amd64` (SHA-256 `81f590d5ccb1606ab5d935b4795da361f70aa93cd639c8cc75937e6464b22dd7`, matches published `.sha256`). `go version -m` reports `github.com/XDCIndia/xOneGo (devel)`, `main.version=v1.4.10`, `main.commit=2b962d6a`, Go `1.25.0`.
- Binary-level evidence present: frame-transaction symbols including `ExecuteFrameTx`, `MaxFrameTxCost`, `FrameTx.NonceSeq`, `DecodeFrameTx`/`EncodeFrameTx`/`CalcFrameTxGas`, frame receipt generation, VM frame execution/approve opcodes, and `txpool/frametx.SimulateVerifyFrame`. Embedded source paths include `pkg/core/eips/frame_execution.go`, `pkg/core/types/tx_frame.go`, `pkg/core/vm/eip8141_opcodes.go`, `pkg/core/types/tx_setcode.go`, and `pkg/txpool/frametx/verify_simulation.go`.
- Status: **source remains unavailable** (F2 OPEN). The inspected binary provides implementation-existence evidence for EIP-8141/frame-transaction behavior only; it does **not** provide source-level conformance evidence for EIP-8141 and does **not** establish implementation of EIP-8250, EIP-8272, EIP-7906, EIP-8151, or EIP-8298. No upstream or Rust implementation was substituted. See `evidence/reports/F2_EXTERNAL_SOURCE_CONFIRMATION.md`.

## 3. Nethermind — source provenance and private-build limitation

- The bundled implementation is in `/home/tanmay/nethermind-upstream` on branch `xdc/apothem-legacy-peering`. The six EIPs come from upstream Nethermind commits present in that tree; they are not private-fork edits made in the audited workspace.
- The two local uncommitted edits are an Apothem peering change in `XdcModule.cs` and a chain-51 spec test in `XdcChainSpecTests.cs`.
- `/home/tanmay/nethermind-patch/` and `/home/tanmay/nm-decomp/` contain DLL/decompiled reference material for published XDC Nethermind builds. They are not bundled as implementation source.
- The November XDC Nethermind source (`1.36.0-unstable+d9ca4e4a`) is not published by XDCIndia. The deployed production build is the July-fixed `1.36.0-unstable+151fe96b` binary, selected by hash; no source rebuild was performed.
- No production activation timestamp was added. The canonical activation predeploy alloc for the EIP-8250 nonce manager, EIP-8272 recent-root contract, and EIP-8141 expiry verifier is bundled at `specs/hegota-activation-predeploys.alloc.json`; the Apothem chain spec itself is unchanged.

## 4. Geth caveats

- Fork activation timestamps for all six EIPs remain unset. The canonical activation predeploy alloc is bundled at `specs/hegota-activation-predeploys.alloc.json`, and `cmd/hegota-lab` now emits all three predeploys with `NONCE_MANAGER` nonce 1; production activation remains unset.
- The archive-local Geth tree now includes the EIP-8141 G1 atomic-batch terminator guard (`unrollBatch` skip-loop guard) and a regression test for a failed unflagged terminator. The published remote branch at `b45b2bc48d3c6be29700b5579f4a2defe3c3def2` still predates this archive-local fix.
- Blob-carrying frame transactions are explicitly rejected by the txpool as not implemented.
- `cmd/hdump/` and `cmd/hegota-lab/` are untracked lab tooling, not part of the client implementation.
- `specs/eip-8250-spec-snapshot.md` is now bundled at the frozen EIP-8250 revision `1a086d5c67cdcf3a134cc571eb4bb4b9bed6fb02`; the other five EIP snapshots were already bundled under `specs/`.
- `cmd/xvec` (archive-local verifier) replays the bundled `xdc-hegota-xvec/v1` vectors against the merged tree; the 2026-12-05 run is 29/29 pass. The `static-bad-mode-invalid` vector was re-signed to mode 4 because EIP-7906 makes mode 3 (ASSERT) valid in the merged tree.

## 5. Erigon caveats

- All six EIPs are implemented only in the uncommitted working tree. This ZIP captures the working tree plus a diff; it does not represent a committed client revision.
- No XDC/Apothem chainspec exists in this tree. There is no `--apothem` flag and no chain ID 51 activation. `bogotaTime` is unset and no timestamp was invented. The canonical predeploy alloc is not applied to a production chain spec.
- The archived tree omitted the source package `db/datadir/` because the exclusion rule intended for runtime datadirs also matched that Go package path. This archive copy restores `db/datadir/` and `db/datadir/reset/` from upstream commit `087aa1c5b637215511b34f7fd402b2922af1568b`; focused package tests pass and `go build ./cmd/erigon` exits 0.
- `ERIGON_6_EIPS_PHASE2_IMPLEMENTATION.md` now marks the old Stage B-E continuation block as superseded; the status board and dated continuation notes record the later completion.

## 6. xOne Rust caveats

- EIP-8272 dependency indexing is not implemented; correctness relies on per-head full recheck (`Pool::revalidate_frames`).
- The EIP-7906 no-payer-then-ASSERT failure branch has no dedicated regression test.
- `SLOTNUM`/derived-key `SLOAD` permission for the recent-root verifier is enforced by the mempool tracer only.
- Verification is unit-level; no dedicated xOneRS six-EIP integration vector run was bundled. The reference Geth runtime runner and 29-vector replay are bundled separately under `clients/geth-six-eips/cmd/xvec`.
- Apothem chain ID 51 is present, but `bogotaTime` is unset.

## 7. Cross-client gaps

- No client bundle contains a production fork-activation transaction.
- The canonical activation predeploy alloc is bundled, but no production Apothem genesis was modified and no activation timestamp was invented.
- The 2026-11-03 `CROSS_CLIENT_MATRIX_SIGNOFF.md` predates the 2026-11-30 five-client report. It is retained as historical evidence, with a supersession note; mentor decisions D1-D3 remain open.
- The merged Geth reference now has a bundled runtime vector runner and a 29/29 replay log (`clients/geth-six-eips/cmd/xvec`), but no EEST/Hive-style runtime run is bundled for the independent clients (Erigon, xOneRS, Nethermind). The static/bytecode comparisons are bundled, but they are not a substitute for an independent-client runtime run.
- Large runtime datadirs, binary distributions, and extracted Besu jars were excluded as build/runtime artifacts. Their operational evidence is summarized in the supplied reports, not reproduced as binaries.
