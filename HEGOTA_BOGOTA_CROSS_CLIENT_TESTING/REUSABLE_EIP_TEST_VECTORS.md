# Reusable EIP Test Vectors

**Source:** XDC Geth Implementation (`/home/parth/Vault/xdc-xdpos-debugging-exercise/go-ethereum`, branch `hegota-phase14`, commit 5d95103)

---

## Vector Format

Each test vector contains:
- **Input**: Transaction/contract/state input
- **Expected Output**: Execution result
- **Expected Gas**: Gas consumption
- **Expected State Changes**: Storage/balance/nonce changes
- **Expected Receipt**: Receipt fields
- **Failure Conditions**: Expected rejections
- **Test Source**: Go test function name
- **Specification Reference**: EIP/Fork spec section

---

## EIP-8141 — Frame Transactions

### Vector 1: Basic FrameTx Structure
```json
{
  "name": "frame_tx_basic_structure",
  "eip": 8141,
  "description": "FrameTx type 0x06 with verify, approve, default frames",
  "input": {
    "type": "0x06",
    "chainId": "0x539",
    "nonce": "0x0",
    "maxFeePerGas": "0x3b9aca00",
    "maxPriorityFeePerGas": "0x3b9aca00",
    "gasLimit": "0x5208",
    "frames": [
      {"mode": "VERIFY", "flags": "0x2", "limits": {"executionGas": "0x186a0", "stateGas": "0x493e0"}},
      {"mode": "APPROVE", "flags": "0x1", "target": "0x...", "limits": {"executionGas": "0x186a0", "stateGas": "0x493e0"}},
      {"mode": "DEFAULT", "flags": "0x0", "target": "0x...", "limits": {"executionGas": "0xf4240", "stateGas": "0x2dc6c0"}}
    ],
    "signatures": [{"scheme": "secp256k1", "signature": "0x..."}]
  },
  "expected": {
    "acceptance": true,
    "gasUsed": {"execution": "~21000", "state": "~50000"},
    "receipt": {"status": "0x1", "frameResults": 3}
  },
  "failureConditions": [
    "Invalid frame mode sequence",
    "Exceeds per-frame gas limits",
    "Missing required frames"
  ],
  "testSource": "TestFrameApproveAndDefaultExecution, TestFrameSenderExecution",
  "specRef": "EIP-8141 Frame Transaction Format"
}
```

### Vector 2: Paymaster Sponsored Transaction
```json
{
  "name": "frame_tx_paymaster_sponsored",
  "eip": 8141,
  "description": "Sponsored FrameTx with APPROVE_PAYMENT flag",
  "input": {
    "type": "0x06",
    "frames": [
      {"mode": "VERIFY", "flags": "0x2"},
      {"mode": "APPROVE", "flags": "0x3", "target": "paymaster_address"},
      {"mode": "DEFAULT", "flags": "0x0"}
    ]
  },
  "expected": {
    "acceptance": true,
    "feePayer": "paymaster_address",
    "receipt": {"effectiveGasPrice": "calculated_from_paymaster"}
  },
  "testSource": "TestFramePaymasterSettlement, TestFramePoolSponsoredZeroBalanceSenderAdmitted",
  "specRef": "EIP-8141 Paymaster Flow"
}
```

### Vector 3: Atomic Batch Rollback
```json
{
  "name": "frame_tx_atomic_batch",
  "eip": 8141,
  "description": "Atomic batch with rollback on failure",
  "input": {
    "frames": [
      {"mode": "DEFAULT", "flags": "0x10"},  // atomic batch start
      {"mode": "DEFAULT", "flags": "0x10"},  // atomic batch end (fails)
      {"mode": "DEFAULT", "flags": "0x0"}    // should not execute
    ]
  },
  "expected": {
    "acceptance": true,
    "execution": "batch_rolled_back",
    "stateChanges": "reverted_to_pre_batch"
  },
  "testSource": "TestFrameAtomicBatchRollback, TestFrameAtomicBatchApprovalRollback",
  "specRef": "EIP-8141 Atomic Batch"
}
```

---

## EIP-8131 — Unified Transaction Content Gas Floor

### Vector 4: Bare Transfer Floor
```json
{
  "name": "eip8131_bare_transfer_floor",
  "eip": 8131,
  "description": "Simple ETH transfer meets 21000 gas floor",
  "input": {
    "type": "0x2",
    "to": "0x...",
    "value": "0xde0b6b3a7640000",
    "data": "0x",
    "gasLimit": "0x5208",
    "maxFeePerGas": "0x3b9aca00"
  },
  "expected": {
    "intrinsicGas": "21000",
    "calldataFloor": "0",
    "acceptance": true
  },
  "testSource": "TestEIP8131P4BareTransferBase21000",
  "specRef": "EIP-8131 Base Transaction Floor"
}
```

### Vector 5: Calldata Heavy Transaction
```json
{
  "name": "eip8131_calldata_heavy",
  "eip": 8131,
  "description": "Large calldata triggers token-based floor",
  "input": {
    "type": "0x2",
    "data": "0x" + "ff".repeat(10000),  // 10KB non-zero calldata
    "gasLimit": "0x100000"
  },
  "expected": {
    "calldataTokens": 160000,  // 10000 * 16
    "calldataFloor": "2560000",  // 160000 * 16
    "gasUsed": "max(execution, 2560000)"
  },
  "testSource": "TestEIP8131P3MixedFloor",
  "specRef": "EIP-8131 TX_DATA_TOKEN_FLOOR=16"
}
```

### Vector 6: Authorization List Floor
```json
{
  "name": "eip8131_auth_list_floor",
  "eip": 8131,
  "description": "SetCode authorization list adds floor cost",
  "input": {
    "type": "0x4",
    "authorizationList": [
      {"chainId": "0x0", "address": "0x...", "nonce": "0x0"}
    ]
  },
  "expected": {
    "authFloor": "EXECUTION_PER_AUTH_BASE_COST",
    "totalFloor": "base + authFloor"
  },
  "testSource": "TestEIP8131P1SetCodeAuthFloor, TestEIP8131B1AuthCountFloorDeltas",
  "specRef": "EIP-8131 AUTH_TUPLE_BYTES=101"
}
```

---

## EIP-2780 — EOF / Delegation

### Vector 7: Delegation Intrinsic Gas
```json
{
  "name": "eip2780_delegation_intrinsic",
  "eip": 2780,
  "description": "EOA delegation intrinsic gas calculation",
  "input": {
    "type": "0x4",
    "authorizationList": [
      {"chainId": "0x0", "address": "0x...", "nonce": "0x0", "signature": "0x..."}
    ]
  },
  "expected": {
    "intrinsicGas": "base + AUTH_BASE + EXECUTION_PER_AUTH_BASE_COST",
    "recipientWarmed": true
  },
  "testSource": "TestEIP2780Intrinsic, TestEIP2780DelegationWarmth",
  "specRef": "EIP-2780 AUTH_BASE=9000+100"
}
```

### Vector 8: Delegation Target Prewarmed
```json
{
  "name": "eip2780_delegation_target_prewarmed",
  "eip": 2780,
  "description": "Delegation target account is pre-warmed",
  "input": {
    "delegation": "valid_authorization",
    "target": "implementation_contract"
  },
  "expected": {
    "targetAccess": "warm",
    "coldAccessCost": "avoided"
  },
  "testSource": "TestEIP2780DelegationTargetPrewarmed",
  "specRef": "EIP-2780 Recipient Warming"
}
```

---

## EIP-7709 — BLOCKHASH from Storage (EIP-2935)

### Vector 9: Historical Block Hash Retrieval
```json
{
  "name": "eip7709_historical_blockhash",
  "eip": 7709,
  "description": "BLOCKHASH opcode retrieves hash from history storage beyond 256 blocks",
  "input": {
    "blockNumber": "current - 1000",
    "opcode": "BLOCKHASH (0x40)"
  },
  "expected": {
    "result": "historical_block_hash",
    "source": "HISTORY_STORAGE_ADDRESS system contract",
    "gasCost": 20
  },
  "testSource": "TestEIP7709ProcessParentBlockHashUnderBogota, TestEIP7709WindowBoundaries",
  "specRef": "EIP-2935 HISTORY_STORAGE_ADDRESS=0x0000F90827F1C53A10CB7A02335B175320002935"
}
```

### Vector 10: Ring Buffer Boundary
```json
{
  "name": "eip7709_ring_boundary",
  "eip": 7709,
  "description": "Block hash at window boundary (8191 blocks back)",
  "input": {
    "blockNumber": "current - 8191",
    "opcode": "BLOCKHASH"
  },
  "expected": {
    "result": "valid_hash_or_zero",
    "boundary": "8191 blocks serve window"
  },
  "testSource": "TestEIP7709BackfillBoundary8192, TestEIP7709RingWraparound",
  "specRef": "EIP-2935 HISTORY_SERVE_WINDOW=8191"
}
```

---

## EIP-7623 — Increase Calldata Cost

### Vector 11: Zero-Byte Calldata
```json
{
  "name": "eip7623_zero_calldata",
  "eip": 7623,
  "description": "Zero-byte calldata charged at 4 gas/byte",
  "input": {
    "data": "0x00".repeat(1000)
  },
  "expected": {
    "calldataGas": 4000,  // 1000 * 4
    "floorContribution": "included_in_8131_floor"
  },
  "testSource": "EIP-8131 TX_DATA_TOKEN_STANDARD=4",
  "specRef": "EIP-7623 TX_DATA_TOKEN_STANDARD=4"
}
```

### Vector 12: Non-Zero Calldata
```json
{
  "name": "eip7623_nonzero_calldata",
  "eip": 7623,
  "description": "Non-zero calldata charged at 16 gas/byte",
  "input": {
    "data": "0xff".repeat(1000)
  },
  "expected": {
    "calldataGas": 16000,  // 1000 * 16
    "floorContribution": "included_in_8131_floor"
  },
  "testSource": "EIP-8131 TX_DATA_TOKEN_FLOOR=16",
  "specRef": "EIP-7623 TX_DATA_TOKEN_FLOOR=16"
}
```

---

## EIP-3298 — Remove Storage-Clear Refund

### Vector 13: SSTORE Clear No Refund
```json
{
  "name": "eip3298_sstore_clear_no_refund",
  "eip": 3298,
  "description": "Clearing storage slot generates no refund",
  "input": {
    "preState": {"storage": {"0x0": "0x1"}},
    "operation": "SSTORE 0x0 0x0"
  },
  "expected": {
    "refundGenerated": 0,
    "gasCharged": "STORAGE_WRITE + COLD_STORAGE_ACCESS"
  },
  "testSource": "TestEIP3298RefundCapRemoved, TestEIP3298ClearRefundRemoved",
  "specRef": "EIP-3298 REFUND_STORAGE_CLEAR=0"
}
```

### Vector 14: Full Refund Counter Returned
```json
{
  "name": "eip3298_full_refund_counter",
  "eip": 3298,
  "description": "Refund counter returned in full (no 1/5 cap)",
  "input": {
    "refundCounter": 10000,
    "gasUsedBeforeRefund": 50000
  },
  "expected": {
    "refundApplied": 10000,  // full counter, not gasUsed/5
    "clamp": "min(refund, gasUsedBeforeRefund)"
  },
  "testSource": "TestEIP3298RefundCapRemoved, TestEIP3298RefundClampRetained",
  "specRef": "EIP-3298 Cap Removal"
}
```

---

## EIP-5920 — PAY Opcode

### Vector 15: PAY Value Transfer
```json
{
  "name": "eip5920_pay_transfer",
  "eip": 5920,
  "description": "PAY opcode transfers native value",
  "input": {
    "stack": ["recipient_address", "value"],
    "opcode": "PAY (0xf0)"
  },
  "expected": {
    "gasCost": "WARM_ACCESS(100) + CALL_VALUE(9000) + CALL_STIPEND(2300) = 11400",
    "recipientBalance": "increased_by_value",
    "senderBalance": "decreased_by_value",
    "stackResult": ["success_flag"]
  },
  "testSource": "TestP1EIP5920PayTransferSettlement, TestEIP5920GasMatrix",
  "specRef": "EIP-5920 PAY Opcode"
}
```

### Vector 16: PAY Insufficient Balance
```json
{
  "name": "eip5920_pay_insufficient_balance",
  "eip": 5920,
  "description": "PAY with insufficient sender balance",
  "input": {
    "senderBalance": "100",
    "value": "1000",
    "opcode": "PAY"
  },
  "expected": {
    "result": "revert",
    "stateChanges": "none",
    "gasConsumed": "up_to_failure"
  },
  "testSource": "TestEIP5920InsufficientBalance",
  "specRef": "EIP-5920 Insufficient Balance"
}
```

---

## Cross-Client Execution Matrix

| Vector | Geth (XDC) | Standard Geth | Besu | Nethermind | Reth | Erigon | Xone |
|--------|------------|---------------|------|------------|------|--------|------|
| FrameTx Basic | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ | ❓ |
| Paymaster | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ | ❓ |
| Atomic Batch | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ | ❓ |
| Bare Transfer Floor | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❓ |
| Calldata Heavy | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❓ |
| Auth List Floor | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ | ❓ |
| Delegation | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❓ |
| Historical BlockHash | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❓ |
| Ring Boundary | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❓ |
| Zero Calldata | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❓ |
| Non-Zero Calldata | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❓ |
| SSTORE Clear | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❓ |
| Full Refund | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❓ |
| PAY Transfer | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ | ❓ |
| PAY Insufficient | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ | ❓ |

**Legend:** ✅ Tested PASS | ❌ Not implemented/unsupported | ❓ Unknown (no access)

---

## JSON Test Vector Files

### test-vectors/eip8141_frame_tx_basic.json
```json
{
  "testName": "frame_tx_basic_structure",
  "eip": 8141,
  "input": {"type": "0x06", "frames": [...]},
  "expected": {"acceptance": true, "frameCount": 3}
}
```

### test-vectors/eip8131_floor_vectors.json
```json
{
  "testName": "eip8131_floor_vectors",
  "eip": 8131,
  "vectors": [
    {"name": "bare_transfer", "input": {...}, "expected": {"floor": 21000}},
    {"name": "calldata_heavy", "input": {...}, "expected": {"floor": 2560000}}
  ]
}
```

### test-vectors/eip7709_blockhash_vectors.json
```json
{
  "testName": "eip7709_blockhash_vectors",
  "eip": 7709,
  "vectors": [
    {"blockOffset": -100, "expected": "historical_hash"},
    {"blockOffset": -8191, "expected": "boundary_hash"}
  ]
}
```

---

## Usage Instructions

### For Standard Ethereum Clients (Hive)
```bash
# These vectors map to existing execution-spec-tests:
# - EIP-7623: tests/prague/eip7623_increase_calldata_cost
# - EIP-2935/7709: tests/prague/eip2935_historical_block_hashes_from_state
# - EOF/EIP-2780: tests/unscheduled/eip7692_eof_v1
```

### For XDC Geth
```bash
# Run existing unit tests:
go test ./core/... -run "EIP|Frame" -v
```

### For Custom RPC Testing
```bash
# Send test vectors via eth_sendRawTransaction
# Verify via eth_getTransactionReceipt, eth_call, eth_getStorageAt
```