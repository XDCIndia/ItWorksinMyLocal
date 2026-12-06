# F2 — External Source Confirmation and Official-Binary Evidence

**Date:** 2026-12-05  
**Status:** **OPEN — private source still unavailable.** Not substituted.  
**Scope:** Record what could and could not be established from authenticated
GitHub access and the official XDC release artifacts. This memo does not close
F2 and does not convert binary inspection into a source-level audit.

## 1. Finding

The private XDC Besu and xOneGo source trees are still not accessible. The
official xOneGo binary does contain clear EIP-8141/frame-transaction symbols,
so the earlier statement "xOneGo binary-only, with no six-EIP evidence" is too
broad. The correct status is:

- **xOneGo:** binary-level evidence exists for an EIP-8141/frame-transaction
  implementation. No source is available, and the binary does not establish
  conformance for EIPs 8250, 8272, 7906, 8151, or 8298.
- **Besu:** the latest inspected official binary (`xdc.7`) has no exact
  six-EIP class-name or string matches. Its private source remains unavailable.
- **Both:** source-level review, compilation, and focused tests remain blocked.
  F2 stays **OPEN**.

## 2. GitHub access checks

Authenticated `gh` access (account `Aryan-17008`, `repo` scope) cannot resolve
either private repository:

```
XDCIndia/besu    -> Could not resolve to a Repository
XDCIndia/xOneGo  -> Could not resolve to a Repository
```

`XDCIndia/besu-xdc` is public, but its `main` branch is upstream-only. The
inspected private-build commit is not present:

```
GET /repos/XDCIndia/besu/commits/06b130bb7f9777721d18827d5538ce4c5573cfcf
-> 404 Not Found
```

No public xOneGo source tree or module-proxy source was found. No upstream or
Rust implementation was substituted.

## 3. Official artifacts inspected

Source: `https://xdc.network/snapshots/bin/`

| Artifact | Version / commit | SHA-256 | Published hash check |
|---|---|---|---|
| `besu-v26.11-xdc.4-linux-amd64.tar.gz` | `26.11-develop-9b93a21` / `9b93a2179eb8fb9ab948a05824d6c566f9d4ee63` | `771017dd6e8f71d409a2db6b940c331380b28de0734ab35727a586bb5c315db3` | matches `.sha256` |
| `besu-v26.11-xdc.7-linux-amd64.tar.gz` | `26.11-develop-06b130b` / `06b130bb7f9777721d18827d5538ce4c5573cfcf` | `a1aca22e304e482b3523d94cef96b8a654f53e4cbe67ec40c00749a9368428cb` | matches `.sha256` |
| `xone-linux-amd64` | `v1.4.10` / `2b962d6a` (build metadata) | `81f590d5ccb1606ab5d935b4795da361f70aa93cd639c8cc75937e6464b22dd7` | matches `.sha256` |

### xOneGo build metadata

```
path  github.com/XDCIndia/xOneGo/cmd/xone-native
mod   github.com/XDCIndia/xOneGo  (devel)
build -ldflags="-X main.version=v1.4.10 -X main.commit=2b962d6a"
build CGO_ENABLED=1
build GOARCH=amd64
build GOOS=linux
```

The binary is not a source substitute. The `(devel)` module marker and the
ldflags-injected release values show that the source revision cannot be
independently reconstructed from the binary alone.

## 4. xOneGo binary evidence

Filtered `go tool nm` output contains the following project symbols:

```
core/eips.ExecuteFrameTx
core/eips.MaxFrameTxCost
core/eips.(*FrameExecutionContext).processApprove
core/types.(*FrameTx).NonceSeq
core/types.DecodeFrameTx
core/types.EncodeFrameTx
core/types.ComputeFrameSigHash
core/types.CalcFrameTxGas
core/types.(*FrameTxReceipt).ToReceipt
core/execution.(*ReceiptGenerator).generateFrameReceipt
core/vm.(*EVM).runFrame
core/vm.(*EVM).createFramePreCheckA
core/vm.opApprove
core/vm.memoryApprove
core/vm.ReplaceValidationFrames
txpool/frametx.SimulateVerifyFrame
```

The same binary contains frame-related error/state symbols including
`ErrFrameInvalidMode`, `ErrFrameNonceMismatch`, `ErrFramePayerNotApproved`,
`ErrFrameSenderNotApproved`, `ErrFrameVerifyNoApprove`, `ErrInvalidApproveScope`,
and `ErrAlreadyApproved`.

`go tool objdump` source paths:

```
github.com/XDCIndia/xOneGo/core/eips.ExecuteFrameTx
  /mnt/data/xonego-rel/pkg/core/eips/frame_execution.go:48
github.com/XDCIndia/xOneGo/core/types.(*FrameTx).NonceSeq
  /mnt/data/xonego-rel/pkg/core/types/tx_frame.go:74
```

Additional source paths observed in symbols/strings include
`pkg/core/vm/eip8141_opcodes.go`, `pkg/core/types/tx_setcode.go`, and
`pkg/txpool/frametx/verify_simulation.go`.

**Interpretation:** this is credible binary-level evidence that an
EIP-8141/frame-transaction execution path exists in the shipped xOneGo client.
It is not proof of spec conformance, activation, gas-constant correctness, or
coverage of the other five EIPs. `NonceSeq` is consistent with keyed/sequence
nonce handling but is not by itself classified here as EIP-8250 evidence.

## 5. Besu xdc.7 binary scan

The xdc.7 distribution contains 277 jars and `besu-*` application jars built at
`26.11-develop-06b130b`.

Two scans were run:

1. **Exact class-name scan across all jars** for:
   `FrameTransaction`, `FrameTx`, `Eip8141`, `Eip8151`, `Eip8272`, `Eip8298`,
   `Eip7906`, `Eip8250`, `SetCodeFrom`, `RecentRoot`, `KeyedNonce`
   -> **zero matches**.
2. **Class-content string scan across every `besu-*.jar`** for the same
   patterns plus human-readable phrases (`frame transaction`, `keyed nonce`,
   `recent root`) -> **zero matches**.

This is consistent with the earlier xdc.4 result and strengthens the
conclusion that the inspected Besu releases do not ship an obvious six-EIP
implementation. It is not proof that the private source lacks one, and it is
not a substitute for source review.

## 6. Conclusion

F2 remains **OPEN — external source required**. The official xOneGo artifact
provides implementation-existence evidence for EIP-8141 only; the official
Besu artifacts provide none of the six EIPs at the class/string level. Neither
artifact permits the source-level audit, build verification, or focused tests
required by the bundle's COMPLETE definition.

Closure requires one of:

- read access to the private XDC Besu and xOneGo repositories at the shipped
  commits; or
- an official source tarball for those exact commits; or
- a project/mentor decision that binary-level evidence is sufficient for a
  reduced-scope F2 disposition, recorded as such rather than as a COMPLETE
  source audit.

## 7. Reproduction

```sh
# Access checks
gh repo view XDCIndia/besu
gh repo view XDCIndia/xOneGo
gh api repos/XDCIndia/besu/commits/06b130bb7f9777721d18827d5538ce4c5573cfcf

# Official artifacts
curl -fsSLO https://xdc.network/snapshots/bin/xone-linux-amd64
curl -fsSLO https://xdc.network/snapshots/bin/xone-linux-amd64.sha256
sha256sum -c xone-linux-amd64.sha256
go version -m xone-linux-amd64
go tool nm xone-linux-amd64 | grep 'github.com/XDCIndia/xOneGo'

# Besu exact class/string scan
find besu-26.11-develop-06b130b/lib -name '*.jar' -print0 \
  | xargs -0 -n1 unzip -Z1 2>/dev/null \
  | grep -E 'FrameTransaction|FrameTx|Eip8141|Eip8151|Eip8272|Eip8298|Eip7906|Eip8250|SetCodeFrom|RecentRoot|KeyedNonce'
for j in besu-26.11-develop-06b130b/lib/besu-*.jar; do
  unzip -p "$j" 2>/dev/null | strings -a \
    | grep -iE 'FrameTransaction|FrameTx|EIP-?8141|EIP-?8151|EIP-?8272|EIP-?8298|EIP-?7906|EIP-?8250|SetCodeFrom|RecentRoot|KeyedNonce'
done
```
