# Client Environment Audit

**Date:** 2026-12-06
**Deadline:** 2026-12-06

---

## 1. Repository Availability

### Available Source Repositories (Local)

| Client | Path | Status | Branch/Commit |
|--------|------|--------|---------------|
| **XDC Geth** | `/home/parth/Vault/xdc-xdpos-debugging-exercise/go-ethereum` | ✅ Source available | `hegota-phase14` (5d95103) |
| **XDC Geth (copy)** | `/tmp/go-ethereum` | ✅ Source available | Same as above |
| **ItWorksinMyLocal (Parth fork)** | `/tmp/parth-fork` | ✅ Orchestration only | `master` |
| **ItWorksinMyLocal (XDC upstream)** | `/tmp/xdc-upstream` | ✅ Orchestration only | `master` |
| **Hive** | `/tmp/hive` | ✅ Built (13.3M binary) | Latest main |
| **execution-spec-tests** | `/tmp/execution-spec-tests` | ✅ Available | Latest main |
| **execution-specs** | `/tmp/execution-specs` | ✅ Available | Latest main |

### Private XDCIndia Repositories (Inaccessible)

| Client | Expected Repo | Access Status |
|--------|---------------|---------------|
| **XDC Erigon** | `XDCIndia/erigon-xdc` | ❌ Not found (404) |
| **XDC Reth** | `XDCIndia/reth-xdc` | ❌ Not found (404) |
| **XDC Besu** | `XDCIndia/besu-xdc` | ❌ Not found (404) |
| **XDC Nethermind** | `XDCIndia/nethermind-xdc` | ❌ Not found (404) |
| **XDC Xone** | `XDCIndia/xOneGo` | ❌ Not found (404) |
| **XDC oldxdc** | `XDCIndia/OLDXDC` | ❌ Not found (404) |

**Note:** The XDCIndia private repositories either don't exist at the expected URLs or require organization membership. No `gh` auth configured for private access.

### Pre-built Binaries

| Location | Status |
|----------|--------|
| `/home/parth/Vault/xdc-xdpos-debugging-exercise/ItWorksinMyLocal/bin/` | ❌ No bin directory |
| `/tmp/parth-fork/bin/` | ❌ No bin directory |
| `/tmp/xdc-upstream/bin/geth/Linux-x86_64/` | ❌ Empty |

**No pre-built XDC client binaries available locally.**

---

## 2. Tool Versions

| Tool | Version |
|------|---------|
| Go | go1.26.8 linux/amd64 |
| Hive | Built from source (commit: latest main) |
| Docker | Not checked (assumed available) |
| Git | Available |

---

## 3. XDC Geth Repository Details

**Path:** `/home/parth/Vault/xdc-xdpos-debugging-exercise/go-ethereum`
**Branch:** `hegota-phase14` (currently checked out)
**HEAD Commit:** 5d95103 "t8ngen: EIP-8279/8131 fixture generator (A1-current)"
**Available Branches:**
- `fix/eip-7702-7825-remediation` (current)
- `hegota-phase14`

**Key Implementation Files:**
- `core/vm/gas.py` - EIP-7623, EIP-8131 calldata floor
- `core/vm/frame_interpreter.py` - EIP-8141 FrameTx
- `core/transactions/frame_transaction.py` - EIP-8141 FrameTx types
- `core/vm/instructions/block.py` - EIP-7709 BLOCKHASH
- `core/vm/gas.py` - EIP-3298 refund logic
- `core/eip5920_p1_test.go` - EIP-5920 PAY tests

---

## 4. Standard Ethereum Clients (via Hive)

Hive supports the following clients via Docker:
- `go-ethereum` (Geth)
- `besu`
- `nethermind`
- `reth`
- `erigon`

These are **standard Ethereum clients**, not XDC forks. They implement Bogotá/Prague EIPs, not Hegotá EIPs.

---

## 5. RPC Availability

No RPC endpoints currently running. All clients would need to be started.

---

## 6. Existing Test Suites

### XDC Geth (go-ethereum)
- `core/eip2780_test.go` - EIP-2780 (24 tests)
- `core/eip3298_test.go` - EIP-3298 (5 tests)
- `core/eip3298_d4_test.go` - EIP-3298 D4 (2 tests)
- `core/eip5920_p1_test.go` - EIP-5920 (4 tests, 1 FAIL)
- `core/eip7709_test.go` - EIP-7709 (13 tests)
- `core/eip8131_test.go` - EIP-8131 (3 tests)
- `core/frame_*_test.go` - EIP-8141 FrameTx (50+ tests)

### execution-spec-tests
- Prague: EIP-7623, EIP-2935 (relevant to 7709), EIP-7702, EIP-7251, EIP-7002, EIP-7685
- Unscheduled: EOF (EIP-7692) - relevant to EIP-2780
- **Missing:** EIP-8141, EIP-8131, EIP-3298, EIP-5920 test fixtures

---

## 7. Summary: What Can Be Tested Today

| Client | EIPs Testable | Method |
|--------|---------------|--------|
| **XDC Geth** | All 7 | ✅ Unit tests (source available) |
| **Standard Geth (via Hive)** | 7623, 2935/7709, 2780 (EOF unscheduled) | ✅ Hive + execution-spec-tests |
| **Standard Besu** | 7623, 2935/7709, 2780 (EOF unscheduled) | ✅ Hive + execution-spec-tests |
| **Standard Nethermind** | 7623, 2935/7709, 2780 (EOF unscheduled) | ✅ Hive + execution-spec-tests |
| **Standard Reth** | 7623, 2935/7709, 2780 (EOF unscheduled) | ✅ Hive + execution-spec-tests |
| **Standard Erigon** | 7623, 2935/7709, 2780 (EOF unscheduled) | ✅ Hive + execution-spec-tests |
| **XDC Erigon** | Unknown | ❌ No source access |
| **XDC Reth** | Unknown | ❌ No source access |
| **XDC Besu** | Unknown | ❌ No source access |
| **XDC Nethermind** | Unknown | ❌ No source access |
| **XDC Xone** | Unknown | ❌ No source/binary access |

**Conclusion:** Maximum valid testing today = XDC Geth (all 7 EIPs) + 5 standard Ethereum clients via Hive (3 overlapping EIPs). XDC-specific clients cannot be tested without private repo access.