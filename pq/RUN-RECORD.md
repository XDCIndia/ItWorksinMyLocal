# PQ account layer on chain 20210 — run record, 8 Dec 2026

Spike target: prove the PQ transaction layer of the XDPoS PQ plan on a local
devnet — a PQ address that authorises transactions with an ML-DSA signature,
verified on-chain. Everything below is reproducible from `pqdemo/demo.py`.

## Chain

- Chain id / network id: 20210, XDPoS V2 from genesis (`switchBlock: 0`), epoch 900,
  1 masternode (`0xd84009...f524ad`, also ECDSA gas payer).
- Genesis hash: `0xaa23517d34e56e058c884c883cb54efc46adf93eac04d004ccdd5886137e4078`
- Nodes: miner on :8645 (p2p 30399), peer on :8646 (p2p 30400).
- `pqPrecompileBlock: 0` — new chainspec field, default-off (nil = inert).

## Code (go-ethereum branch `xdc-pq-tx`, on top of ca253365)

1. `22df6e8` core/vm: ML-DSA verify precompile at `0x0000000000000000000000000000000000005052`
   (input `u8(alg)‖pk‖msg‖sig`, alg 2/3/4 = ML-DSA-44/65/87, stdlib `crypto/mldsa`,
   FIPS 204 exact sizes enforced before verification, gas 30,000 + 100/word).
   6 unit tests pass (roundtrip 44/65/87, bad sig → 0, message binding, shape
   bounds, address-is-free incl. reserved 0x88/0x89/0x92/0x5051, memoised set).
2. `a1087ab` cmd/pqkey: deterministic keygen, `keccak(pk)[12:]` address,
   execute-digest signer (uint64 packed as 8 B, matching `abi.encodePacked`).
   eth/backend.go: `XDC_DEVNET_FORCE_AT_TIP=1` devnet override (peer-less devnets
   never leave FULL_SYNC otherwise; never for shared networks).

## PQ identity (seed 0x…07, ML-DSA-65)

- pubkey 1952 B, pkHash `0x6ad3b766…05da2b9`, address `0x4C2E3506ABF5eB28a31a89b543D69664805da2b9`

## Demo verdicts (all PASSED, re-runnable)

| Step | Block | Tx | Result |
|---|---|---|---|
| deploy PQAccount | 447 | `0xdb7095b207bd…3aac5a` | status 1 |
| fund 5 XDC | 448 | `0x29e63286a0cb…742733` | status 1 |
| execute (1 XDC → PQ address) | 449 | `0xdd52a23a8096…f46a5f0` | status 1, gas 485,226 |
| replay same calldata | 450 | `0x62a6cf9a6eb2…189eb9` | status 0 (reverted, nonce) |

- Recipient balance: 0 → 1 XDC; contract nonce 0 → 1; replay rejected by nonce.
- Digest framing: `keccak("XDC-PQ-TX"‖uint256(chainid)‖genesis‖address‖uint64be(nonce)‖to‖uint256(value)‖keccak(data))`
  — EVM digest == Go digest, verified byte-identical on-chain.

## Numbers

- ML-DSA verify cost (stdlib, this host): 44 ≈ 174 µs, 65 ≈ 278 µs, 87 ≈ 452 µs.
  Precompile gas measured on-chain: 48,084 for a 5,294 B input (close to the
  46,600 fixed schedule; calibrate later).
- execute() total gas: 485,226 (dominated by ~5.3 kB calldata + precompile).
- Known footgun hit and fixed: ABI padding `32 - len%32` must be `% 32`-wrapped
  (pk is exactly 61 words); uint64 in `abi.encodePacked` is 8 bytes, not 32.

## Not built / next

- rotate(newPk, oldSig) — designed (digest binds new pkHash), not built.
- Gas calibration, multi-masternode PQ chain, ML-DSA-44 interop test vs circl
  (chain 20200 scheme), SkyNet reporting, harness integration
  (ItWorksinMyLocal-style one-command bring-up).
- Chain 585's launcher was killed by an output-limit guard mid-session; its
  detached nodes may need a restart (`./status.sh` to check).
