# Hive Cross-Client Testing Report

**Date:** 2026-12-06
**Status:** BLOCKED - Docker unavailable in WSL2

---

## Hive Setup

### Repository
- **Path:** `/tmp/hive`
- **Version:** Built from source (commit: latest main)
- **Binary:** `/tmp/hive/hive` (13.3M)

### Execution-Spec-Tests
- **Path:** `/tmp/execution-spec-tests`
- **Version:** Latest main

### Execution-Specs
- **Path:** `/tmp/execution-specs`
- **Version:** Latest main

---

## Available Simulators

| Simulator | Description | Fork Coverage |
|-----------|-------------|---------------|
| `ethereum/eels/consume-engine` | Blockchain engine tests | Prague, Glamsterdam devnets |
| `ethereum/eels/consume-enginex` | Extended engine tests | Prague |
| `ethereum/eels/consume-rlp` | RLP blockchain tests | All forks |
| `ethereum/eels/consume-wirex` | Wire protocol tests | Engine API |
| `ethereum/eels/consume-sync` | Sync tests | All forks |
| `ethereum/eels/consume-reorg` | Reorg tests | Engine API |
| `ethereum/eels/execute-blobs` | Blob/EOF execution | Unscheduled (Osaka) |

### Supported Clients (via Docker)
| Client | Docker Image | Fork Support |
|--------|--------------|--------------|
| `go-ethereum` | ethereum/client-go | Prague, devnets |
| `besu` | hyperledger/besu | Prague, devnets |
| `nethermind` | nethermindeth/hive | Prague, devnets |
| `reth` | ghcr.io/paradigmxyz/reth | Prague, devnets |
| `erigon` | erigon/erigon | Prague, devnets |

---

## EIP Coverage in Execution-Spec-Tests

### EIP-7623 (Calldata Cost) ✅ AVAILABLE
**Location:** `tests/prague/eip7623_increase_calldata_cost/`
**Test Types:** Calldata gas calculation, zero/non-zero byte pricing, floor interaction

### EIP-2935 / EIP-7709 (Historical Block Hashes) ✅ AVAILABLE
**Location:** `tests/prague/eip2935_historical_block_hashes_from_state/`
**Test Types:** History storage contract, BLOCKHASH opcode, serve window, ring buffer

### EIP-2780 (EOF) ⚠️ UNSCHEDULED ONLY
**Location:** `tests/unscheduled/eip7692_eof_v1/`
**Test Types:** EOF validation, relative jumps, functions, EXTCALL, gas
**Note:** Not in mainline Prague fork; only in unscheduled

### Missing EIPs ❌ NOT IN EXECUTION-SPEC-TESTS
| EIP | Name | Status |
|-----|------|--------|
| 8141 | Frame Transactions | ❌ No test fixtures |
| 8131 | Unified Transaction Floor | ❌ No test fixtures |
| 3298 | Remove Storage-Clear Refund | ❌ No test fixtures |
| 5920 | PAY Opcode | ❌ No test fixtures |

---

## Intended Test Plan (Blocked)

### Phase 1: Prague EIPs (7623, 2935/7709)
```bash
./hive --sim ethereum/eels/consume-engine \
  --client go-ethereum,besu,nethermind,reth,erigon \
  --sim.buildarg tag=latest \
  --docker.pull
```
**Expected:** Cross-client validation of calldata pricing and historical block hashes

### Phase 2: EOF (EIP-2780)
```bash
./hive --sim ethereum/eels/execute-blobs \
  --client go-ethereum,besu,nethermind,reth,erigon \
  --sim.buildarg fork=osaka
```
**Expected:** EOF validation and execution cross-client

### Phase 3: Glamsterdam Devnet
```bash
./hive --sim ethereum/eels/consume-engine \
  --client go-ethereum,besu,nethermind,reth,erigon \
  --sim.buildarg tag=glamsterdam-devnet-8
```
**Expected:** Devnet-8 fork compatibility

---

## Blocker Details

### Docker Unavailable in WSL2
```
can't get docker version: Get "http://unix.sock/v1.44/version": 
dial unix /var/run/docker.sock: connect: no such file or directory
```

**Root Cause:** Docker Desktop WSL2 integration not enabled or Docker not installed in WSL2 distro.

**Resolution Options:**
1. Enable WSL2 integration in Docker Desktop settings (Windows host)
2. Install Docker Engine directly in WSL2: `sudo apt install docker.io`
3. Use native Linux environment for Hive testing

---

## Alternative: Direct Execution-Spec-Tests

Since Hive requires Docker, but execution-spec-tests can run pytest directly:

### Prerequisites
```bash
cd /tmp/execution-spec-tests
pip install -e .[dev]
```

### Run Specific EIP Tests
```bash
# EIP-7623 Calldata Cost
pytest tests/prague/eip7623_increase_calldata_cost/ -v

# EIP-2935 Historical Block Hashes
pytest tests/prague/eip2935_historical_block_hashes_from_state/ -v

# EOF (unscheduled)
pytest tests/unscheduled/eip7692_eof_v1/ -v
```

**Note:** These tests validate the **specification**, not client implementations. They generate test fixtures that Hive would then run against clients.

---

## What Could Be Tested Without Docker

### 1. Specification Validation
- Verify test fixtures generate correctly
- Confirm EIP semantics in spec

### 2. XDC Geth Unit Tests (Already Done)
- All 7 EIPs validated via Go tests

### 3. Static Analysis
- Compare XDC Geth implementation against spec
- Identify deviations

---

## Recommendation

**For immediate cross-client validation of overlapping EIPs (7623, 2935, 2780):**

1. **Enable Docker in WSL2** (fastest if on Windows with Docker Desktop)
2. **Or** use a native Linux environment (VM, cloud instance, or native Linux)
3. **Or** run execution-spec-tests pytest directly for spec validation

**For XDC-specific EIPs (8141, 8131, 3298, 5920):**
- No execution-spec-tests fixtures exist
- Must rely on XDC Geth unit tests
- Need custom cross-client test vectors when XDC clients available

---

## Conclusion

**Hive cross-client testing was not executed due to Docker unavailability.**

However, the test infrastructure is ready:
- Hive binary built successfully
- Execution-spec-tests available with Prague EIP fixtures
- 5 standard Ethereum clients supported
- 3 of 7 EIPs have test fixtures (7623, 2935/7709, 2780-unscheduled)

**Once Docker is available, the cross-client testing can be completed in ~30 minutes per simulator run.**