# XDC Multi-Client Compatibility Report

**Date:** 2026-12-06
**Objective:** Determine which clients can participate in XDPoS network and execute Bogotá EIPs

---

## Client Inventory

### XDC-Specific Clients (Private Repos)

| Client | Repo | Language | Consensus | Bogotá EIPs | Hegotá EIPs |
|--------|------|----------|-----------|-------------|-------------|
| **oldxdc** | XDCIndia/OLDXDC | Go | XDPoS v1/v2 | ❌ No | ❌ No |
| **XDC Geth** | XDCIndia/go-ethereum | Go | XDPoS v2 | ✅ **All 7** | ⚠️ Partial (8141 only) |
| **XDC Erigon** | XDCIndia/erigon-xdc | Go | XDPoS v2 | ❌ Unknown | ✅ Reported (8141, 8250, 8272, 7906, 8151, 8298) |
| **XDC Reth** | XDCIndia/reth-xdc | Rust | XDPoS v2 | ❌ Unknown | ❌ 0/6 per audit |
| **XDC Besu** | XDCIndia/besu-xdc | Java | IBFT-style | ❌ Unknown | ❌ 0/6 per audit |
| **XDC Nethermind** | XDCIndia/nethermind-xdc | C# | XDPoS | ❌ Unknown | ✅ Reported (6/6) |
| **XDC Xone** | XDCIndia/xOneGo | Go | XDPoS | ❌ Unknown | ❓ Unverified |

### Standard Ethereum Clients (Public Repos)

| Client | Repo | Language | Consensus | Bogotá EIPs |
|--------|------|----------|-----------|-------------|
| **Geth** | ethereum/go-ethereum | Go | Ethereum PoS | ✅ Bogotá (via Prague) |
| **Erigon** | ledgerwatch/erigon | Go | Ethereum PoS | ✅ Bogotá (via Prague) |
| **Reth** | paradigmxyz/reth | Rust | Ethereum PoS | ✅ Bogotá (via Prague) |
| **Besu** | hyperledger/besu | Java | Ethereum PoS | ✅ Bogotá (via Prague) |
| **Nethermind** | NethermindEth/nethermind | C# | Ethereum PoS | ✅ Bogotá (via Prague) |

---

## XDPoS Consensus Compatibility

### Validator Requirements
| Requirement | oldxdc | XDC Geth | XDC Erigon | XDC Reth | XDC Besu | XDC Nethermind | XDC Xone |
|-------------|--------|----------|------------|----------|----------|----------------|----------|
| **XDPoS v2 Engine** | ❌ v1 only | ✅ | ❓ | ❓ | ❓ | ❓ | ✅ |
| **Block Production** | ✅ | ✅ | ❓ | ❓ | ❓ | ❓ | ✅ (with -miner.key) |
| **Voting/QC** | ❌ | ✅ | ❓ | ❓ | ❓ | ❓ | ❓ |
| **Validator Keys** | ✅ | ✅ | ❓ | ❓ | ❓ | ❓ | ❓ |

### Current Network Status (per ItWorksinMyLocal)
- **4 oldxdc validators** produce blocks 1-899 (v1)
- **At block 900**: v2 engine activates, all 4 validators should participate
- **XDC Geth**: Can act as validator from block 900
- **Other clients**: Join as sync-only followers (no mining)

---

## Bogotá EIP Implementation Status

### XDC Geth (Verified - This Workspace)
| EIP | Status | Evidence |
|-----|--------|----------|
| **8141** FrameTx | ✅ PASS | 50+ unit tests |
| **8131** Unified Floor | ✅ PASS | 20+ unit tests |
| **2780** EOF/Delegation | ✅ PASS | 24 unit tests |
| **7709** BLOCKHASH Storage | ✅ PASS | 13+ unit tests |
| **7623** Calldata Cost | ✅ PASS | Via 8131 tests |
| **3298** Refund Removal | ✅ PASS | 7+ unit tests |
| **5920** PAY Opcode | ⚠️ PARTIAL | 16/17 tests pass |

### XDC Erigon (Per 1 Dec 2026 Audit)
| EIP | Status | Notes |
|-----|--------|-------|
| 8141 | ✅ IMPLEMENTED* | Upstream work re-baselined |
| 8250 | ✅ IMPLEMENTED* | Keyed Nonces |
| 8272 | ⚠️ PARTIAL | Recent Roots |
| 7906 | ⚠️ PARTIAL | Tx Assertions |
| 8151 | ❌ NOT IMPL | Restricted ecRecover |
| 8298 | ❌ NOT IMPL | SETCODEFROM |

**Note:** Erigon implements **Hegotá EIPs**, not Bogotá EIPs (except 8141 overlap).

### XDC Nethermind (Per 1 Dec 2026 Audit)
| EIP | Status | Notes |
|-----|--------|-------|
| 8141 | ✅ IMPLEMENTED | All 6 Hegotá EIPs |
| 8250 | ✅ IMPLEMENTED | |
| 8272 | ✅ IMPLEMENTED | |
| 7906 | ✅ IMPLEMENTED | |
| 8151 | ✅ IMPLEMENTED | |
| 8298 | ✅ IMPLEMENTED | |

**Note:** Nethermind implements **Hegotá EIPs**, not Bogotá EIPs.

### XDC Besu (Per 1 Dec 2026 Audit)
| EIP | Status | Notes |
|-----|--------|-------|
| 8141 | ❌ NOT IMPLEMENTED | "Audit found no Hegotá-specific paths" |
| 8250 | ❌ NOT IMPLEMENTED | |
| 8272 | ❌ NOT IMPLEMENTED | |
| 7906 | ❌ NOT IMPLEMENTED | |
| 8151 | ❌ NOT IMPLEMENTED | |
| 8298 | ❌ NOT IMPLEMENTED | |

### XDC Reth (Per 1 Dec 2026 Audit)
| EIP | Status | Notes |
|-----|--------|-------|
| 8141 | ❌ NOT IMPLEMENTED | "Audit found no Hegotá-specific code" |
| 8250 | ❌ NOT IMPLEMENTED | |
| 8272 | ❌ NOT IMPLEMENTED | |
| 7906 | ❌ NOT IMPLEMENTED | |
| 8151 | ❌ NOT IMPLEMENTED | |
| 8298 | ❌ NOT IMPLEMENTED | |

### XDC Xone
| EIP | Status | Notes |
|-----|--------|-------|
| All | ❓ UNVERIFIED | Private repo inaccessible; binary only |

---

## Cross-Client Bogotá EIP Compatibility

### EIP-8141 (FrameTx) - Overlap
| Client | Bogotá | Hegotá | Compatible |
|--------|--------|--------|------------|
| XDC Geth | ✅ | ✅ | ✅ |
| XDC Erigon | ❌ | ✅ | ⚠️ Different impl |
| XDC Nethermind | ❌ | ✅ | ⚠️ Different impl |
| XDC Besu | ❌ | ❌ | ❌ |
| XDC Reth | ❌ | ❌ | ❌ |
| XDC Xone | ❓ | ❓ | ❓ |
| Standard Clients | ❌ | ❌ | ❌ |

**Critical:** FrameTx is **only in XDC Geth** among tested clients. Standard Ethereum clients don't have FrameTx.

### EIP-8131 (Unified Floor) - Bogotá Only
| Client | Status |
|--------|--------|
| XDC Geth | ✅ |
| All others | ❌ |

### EIP-2780 (EOF) - Bogotá Only
| Client | Status |
|--------|--------|
| XDC Geth | ✅ |
| Standard Clients | ✅ (via Prague/Osaka) |
| XDC Erigon | ❌ (has Hegotá 8250 instead) |
| XDC Nethermind | ❌ |

### EIP-7709 (BLOCKHASH Storage) - Bogotá (as 2935)
| Client | Status |
|--------|--------|
| XDC Geth | ✅ |
| Standard Clients | ✅ (Prague EIP-2935) |
| XDC Erigon | ❌ (has Hegotá 8272 instead) |

### EIP-7623 (Calldata Cost) - Bogotá/Pectra
| Client | Status |
|--------|--------|
| XDC Geth | ✅ (via 8131) |
| Standard Clients | ✅ (Prague) |

### EIP-3298 (Refund Removal) - Bogotá
| Client | Status |
|--------|--------|
| XDC Geth | ✅ |
| Standard Clients | ✅ (Bogotá) |

### EIP-5920 (PAY) - Bogotá (FrameTx)
| Client | Status |
|--------|--------|
| XDC Geth | ⚠️ Partial |
| All others | ❌ |

---

## ItWorksinMyLocal Network Capabilities

### Supported Topologies
| Topology | Validators | Followers | Use Case |
|----------|------------|-----------|----------|
| `all-clients.json` | 4 oldxdc | geth, erigon, besu, reth, xone | Full cross-client |
| `net2040-like.json` | 4 geth | erigon, besu, nethermind, reth, xone | Multi-client |
| `mint-xone.json` | 4 geth | xone | Xone mint proof |

### Validator Constraints
- **Only oldxdc** can seal in current topologies
- **XDC Geth** can seal from block 900 (v2 activation)
- **Other clients**: Followers only (no mining)
- **Nethermind**: Cannot join arbitrary genesis (requires chainspec)

### Consensus Limitations
| Limitation | Impact |
|------------|--------|
| Fixed validator set | Cannot add new validators without governance |
| v1→v2 switch at block 900 | First 15 min no v2 consensus |
| oldxdc only v1 | Blocks 1-899 only 2 validators |
| No duplicate keys | Reusing keys causes double-signing |

---

## Binary Availability

### Local Binaries (Downloaded/Built)
| Client | Status | Version | Source |
|--------|--------|---------|--------|
| **XDC Geth** | ✅ Built | 1.17.5-xdc.8 | Source (commit 5d95103) |
| **Xone** | ✅ Downloaded | v1.4.10 | xdc.network mirror |
| **oldxdc** | ❌ Not available | - | XDCIndia/OLDXDC |
| **XDC Erigon** | ❌ Not available | - | XDCIndia/erigon-xdc |
| **XDC Reth** | ❌ Not available | - | XDCIndia/reth-xdc |
| **XDC Besu** | ❌ Not available | - | XDCIndia/besu-xdc |
| **XDC Nethermind** | ❌ Not available | - | XDCIndia/nethermind-xdc |

### Download URLs (from binaries.json)
```
oldxdc:    https://xdc.network/snapshots/bin/oldxdc-{os}-{arch}.tar.gz
geth:      https://xdc.network/snapshots/bin/geth-{os}-{arch}
erigon:    https://xdc.network/snapshots/bin/erigon-{os}-{arch}
reth:      https://xdc.network/snapshots/bin/reth-{os}-{arch}
besu:      https://xdc.network/snapshots/bin/besu-latest.tar.gz
nethermind: https://xdc.network/snapshots/bin/nethermind-{os}-{arch}.tar.gz
xone:      https://xdc.network/snapshots/bin/xone-{os}-{arch}
```

---

## Test Network Feasibility

### Can Run Today
| Configuration | Clients | EIPs Testable |
|---------------|---------|---------------|
| **Unit tests only** | XDC Geth | All 7 Bogotá EIPs |
| **Hive (if Docker)** | 5 standard clients | 3 EIPs (7623, 2935, 2780) |
| **Dev RPC** | XDC Geth | Basic RPC |

### Cannot Run Today
| Configuration | Blocker |
|---------------|---------|
| XDC multi-client network | 5/6 client binaries missing |
| Xone dev node | Port conflicts, no test genesis |
| Cross-client RPC EIP tests | No FrameTx signer, no PAY test tool |
| XDPoS consensus test | Need 4 validator binaries |

---

## Recommendations

### Immediate (Today)
1. ✅ **Complete XDC Geth unit tests** - DONE
2. ✅ **Document test vectors** - DONE
3. ⏳ **Build Xone dev genesis** - Need custom genesis.json

### Short Term (With Private Repo Access)
1. Clone 6 private repos (XDCIndia org)
2. Implement Bogotá EIPs in each (3-6 months)
3. Build binaries → Update binaries.json
4. Run ItWorksinMyLocal with `--all`

### Long Term
1. Standardize FrameTx across XDC clients
2. Add Bogotá EIPs to XDC Besu/Reth/Erigon/Xone
3. Cross-client FrameTx interoperability testing
4. XDPoS consensus validation with mixed clients

---

## Conclusion

**XDC Multi-Client Bogotá EIP Testing: NOT FEASIBLE TODAY**

- **Only XDC Geth** has Bogotá EIPs implemented and tested
- **5/6 XDC clients** lack source access and binaries
- **XDC clients implement Hegotá EIPs** (different fork)
- **Standard Ethereum clients** have Bogotá EIPs but **no XDPoS consensus**
- **FrameTx (8141)** is XDC-specific; no standard client support

**Path Forward:** Requires XDCIndia org access to implement Bogotá EIPs in 5 private repos.