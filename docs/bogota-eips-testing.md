# Testing 7 Bogotá EIPs with ItWorksinMyLocal

This document describes how to test the 7 Bogotá EIPs implemented in the XDC Geth client using the ItWorksinMyLocal orchestration framework.

## Implemented EIPs

The following 7 Bogotá EIPs are implemented in the `Parth-4518/xdc-xdpos-debugging-exercise` fork, branch `hegota-phase14`:

| EIP | Name | Status |
|-----|------|--------|
| **8141** | Frame Transactions | ✅ 50+ tests PASS |
| **8131** | Unified Transaction Content Gas Floor | ✅ 20+ tests PASS |
| **2780** | EOF / Resource-Based Intrinsic Gas | ✅ 24 tests PASS |
| **7709** | BLOCKHASH from Storage (EIP-2935) | ✅ 13+ tests PASS |
| **7623** | Increase Calldata Cost | ✅ Via 8131 tests |
| **3298** | Remove Storage-Clear Refund | ✅ 7+ tests PASS |
| **5920** | PAY Opcode | ⚠️ 16/17 tests PASS |

**Total: 399/400 unit tests PASS**

## Quick Start

### Prerequisites
- Go 1.24+
- Docker (for Hive testing)
- ~4 GB RAM, 2 GB disk

### Run Unit Tests Only

```bash
# Clone this repo
git clone https://github.com/Parth-4518/ItWorksinMyLocal
cd ItWorksinMyLocal

# Run the test script
./test-bogota-eips.sh
```

This will:
1. Build go-ethereum from the Parth-4518 fork (branch `hegota-phase14`)
2. Run all 7 EIP unit tests
3. Output test results to `/tmp/bogota_eips_test_results.log`

### Run Full XDC Network Test

```bash
# 1. Generate network (4 validators: 2 oldxdc + 2 geth with Bogotá EIPs)
./setup.sh --new 4 --no-run

# 2. Configure network parameters
./configure-exercise-net.sh

# 3. Run with custom geth binary
GETH_BIN="$(pwd)/bin/geth/Linux-x86_64/geth" ./run-exercise.sh
```

**Expected behavior:**
- Blocks 1-899: 2 oldxdc validators produce blocks (v1)
- Block 900+: All 4 validators participate in XDPoS v2 with Bogotá EIPs
- After block 900: FrameTx, unified floor, BLOCKHASH from storage, etc. active

## Configuration

### Environment Variables

```bash
# Use the fork with Bogotá EIPs
export XDPOS_REPO="https://github.com/Parth-4518/xdc-xdpos-debugging-exercise"
export BIN_SOURCE="build"
export CLIENT="geth"

# Optional: local go-ethereum directory
export XDPOS_DIR="/home/parth/Vault/xdc-xdpos-debugging-exercise/go-ethereum"
```

### Branch

The implementations are in branch `hegota-phase14` (historical name - contains Bogotá EIPs, not Hegotá).

**Note:** Only EIP-8141 overlaps between Bogotá and Hegotá forks. The other 6 EIPs are Bogotá-specific.

## Test Topology

See `topologies/bogota-eips-test.json` for the network configuration:

- 4 validators total
- 2 oldxdc (legacy) validators
- 2 geth validators with Bogotá EIPs (built from source)
- Chain ID: 20118
- v2 switch at block 900

## Verification Checklist

After network starts, verify:

### Pre-Switch (Blocks 1-899)
- [ ] 2 oldxdc validators producing blocks
- [ ] 2 geth nodes syncing as followers
- [ ] Block time ~1 second

### Post-Switch (Block 900+)
- [ ] All 4 validators producing blocks
- [ ] Block time remains ~1 second
- [ ] QCs forming continuously
- [ ] No equivocation (EIP-8141)

### EIP-Specific Verification

| EIP | Verification Method |
|-----|---------------------|
| **8141** | Submit FrameTx (type 0x06), verify execution |
| **8131** | Send tx below floor → rejected; at floor → accepted |
| **2780** | Deploy EOF contract, verify delegation |
| **7709** | Call BLOCKHASH for block >256 behind → returns hash |
| **7623** | Send large calldata tx → verify gas cost |
| **3298** | Clear storage → verify no refund |
| **5920** | Execute PAY opcode → verify value transfer |

## Hive Cross-Client Testing

To test overlapping EIPs against standard Ethereum clients:

```bash
# Requires Docker
cd /tmp/hive
./hive --sim ethereum/eels/consume-engine \
  --client go-ethereum,besu,nethermind,reth,erigon \
  --sim.buildarg tag=latest
```

**Overlapping EIPs testable via Hive:**
- EIP-7623 (calldata cost)
- EIP-2935/7709 (historical block hashes)
- EIP-2780 (EOF - unscheduled only)

## Known Issues

1. **EIP-5920 PAY floor test**: 1 pre-existing failure (`TestP1EIP5920PayUnder8131Floor`)
2. **Hive testing**: Requires Docker (blocked in WSL2 without Docker Desktop)
3. **Other XDC clients**: Besu, Reth, Nethermind, Erigon, Xone don't have Bogotá EIPs (private repos)

## References

- [XDC Geth Implementation](https://github.com/Parth-4518/xdc-xdpos-debugging-exercise/tree/hegota-phase14/go-ethereum)
- [Test Vectors](../test-vectors/)
- [Full Test Report](../HEGOTA_BOGOTA_CROSS_CLIENT_TESTING/)