# How we added PQ to the chain and made PQ transactions — full walkthrough

Date: 8 Dec 2026. Everything here is reproducible. Two chains are involved:

- **20210** — the PQ demo chain (XDPoS V2 from genesis, 1 masternode). PQ precompile active.
- **585** — the regular local test net (4 oldxdc sealers + followers). No PQ; used for normal ECDSA transfers.

All code lives on branch `xdc-pq-tx` in `~/blockchain/go-ethereum` (3 commits: precompile, tooling, miner fix). Nothing was pushed to GitHub.

---

## 1. Build the PQ branch

```bash
cd ~/blockchain/go-ethereum
git checkout xdc-pq-tx
make geth                              # builds with the PQ precompile
go build -o build/bin/pqkey ./cmd/pqkey
go test ./core/vm/ -run 'MLDSA|WithPQ' -count=1   # 6 precompile tests
```

What the branch adds:

- `core/vm/contracts_pq.go` — ML-DSA verify precompile at `0x0000000000000000000000000000000000005052`
  (input `u8(alg)‖pubkey‖message‖signature`; alg 2/3/4 = ML-DSA-44/65/87).
- `params/config.go` — `pqPrecompileBlock` chainspec field (nil = default-off).
- `eth/backend.go` — `XDC_DEVNET_FORCE_AT_TIP=1` override + retrying miner signFn (unlock race fix).
- `cmd/pqkey` — keygen / address derivation / digest signing.

---

## 2. Tooling

```bash
# solc (contract compiler)
cd ~/blockchain/pqdemo && curl -sL "https://binaries.soliditylang.org/linux-amd64/solc-linux-amd64-v0.8.39+commit.ce47f2c8" -o solc && chmod +x solc

# signtx — offline tx signer for .env accounts (fork deprecated --unlock for non-miners)
cd /tmp/signtx && go mod tidy && go build -o signtx .
```

---

## 3. Create the PQ demo chain (20210)

```bash
# 1. ECDSA account for miner/payer
mkdir -p /tmp/pqchain && echo "" > /tmp/pqchain/pw.txt
~/blockchain/go-ethereum/build/bin/geth account new --datadir /tmp/pqchain --password /tmp/pqchain/pw.txt
# -> 0xd840091697834b193f0a73495deb00dcf8f524ad

# 2. Genesis via the harness (1 signer, XDPoS V2 from genesis — this fork can't seal V1)
cd ~/blockchain/ItWorksinMyLocal
./gen-genesis.sh --chainid 20210 --signers d840091697834b193f0a73495deb00dcf8f524ad \
    --network pqtxdemo --v2block 0

# 3. Add the PQ flag + fund the payer, copy to the datadir
python3 - <<'EOF'
import json
g = json.load(open("/home/rudra/blockchain/ItWorksinMyLocal/genesis/genesis-20210.json"))
g["config"]["pqPrecompileBlock"] = 0
g["alloc"]["d840091697834b193f0a73495deb00dcf8f524ad"] = {"balance": "0x2000000000000000000000000000"}
json.dump(g, open("/tmp/pqchain/genesis.json","w"))
EOF

# 4. Init both nodes
~/blockchain/go-ethereum/build/bin/geth init --datadir /tmp/pqchain  /tmp/pqchain/genesis.json
mkdir -p /tmp/pqchain2 && cp /tmp/pqchain/genesis.json /tmp/pqchain2/
~/blockchain/go-ethereum/build/bin/geth init --datadir /tmp/pqchain2 /tmp/pqchain2/genesis.json
```

Genesis hash (needed for the PQ digest domain): `0xaa23517d34e56e058c884c883cb54efc46adf93eac04d004ccdd5886137e4078`

## 4. Start the nodes

```bash
# miner (8645) — override needed: peer-less devnets never leave FULL_SYNC
XDC_DEVNET_FORCE_AT_TIP=1 ~/blockchain/go-ethereum/build/bin/geth \
  --datadir /tmp/pqchain --mine --miner.etherbase d840091697834b193f0a73495deb00dcf8f524ad \
  --password /tmp/pqchain/pw.txt --allow-insecure-unlock \
  --http --http.addr 127.0.0.1 --http.port 8645 --http.api eth,net,web3 \
  --networkid 20210 --nodiscover --port 30399 --syncmode full --verbosity 3 \
  --ethstats pq20210-miner-n1:xdc_openscan_stats_2026@stats.xdcindia.com:443

# peer (8646)
~/blockchain/go-ethereum/build/bin/geth \
  --datadir /tmp/pqchain2 --http --http.addr 127.0.0.1 --http.port 8646 \
  --http.api eth,net,web3,admin --ws --ws.port 8656 --authrpc.port 8652 \
  --networkid 20210 --nodiscover --port 30400 --syncmode full --verbosity 3 \
  --ethstats pq20210-peer-n2:xdc_openscan_stats_2026@stats.xdcindia.com:443

# peer them (get the miner's enode from its log "Started P2P networking")
curl -s -X POST -H 'Content-Type: application/json' \
  --data '{"jsonrpc":"2.0","method":"admin_addPeer","params":["<miner-enode>"],"id":1}' http://127.0.0.1:8646
```

Verify sealing: `eth_blockNumber` on :8645 increases (~2 s blocks).

---

## 5. Generate the PQ key and address

```bash
~/blockchain/go-ethereum/build/bin/pqkey new --alg 65 --seed 0000000000000000000000000000000000000000000000000000000000000007
# alg 65 = ML-DSA-65. Deterministic from the seed (devnet convenience).
# -> pubkey (1952 B), address 0x4C2E3506ABF5eB28a31a89b543D69664805da2b9  (= keccak(pubkey)[12:])
~/blockchain/go-ethereum/build/bin/pqkey addr --alg 65 --seed 00…07   # also prints pkhash = keccak(pubkey)
```

## 6. Deploy + fund the PQ account

The contract (`~/blockchain/pqdemo/PQAccount.sol`) stores `keccak256(pubkey)` and
`genesisHash`, and `execute(...)` verifies the ML-DSA signature on-chain via the
0x5052 precompile before performing the call. Compile for Istanbul (chain has no
Shanghai PUSH0):

```bash
cd ~/blockchain/pqdemo
./solc --bin --via-ir --optimize --evm-version istanbul PQAccount.sol -o . --overwrite
python3 demo.py        # does deploy + fund + sign + execute + replay-check in one run
```

Manual deploy (what demo.py does): initcode = `PQAccount.bin` + abi(pkHash, genesisHash),
sent from the payer `0xd84009…f524ad` on :8645 (gasPrice ≥ 12.5 gwei). Then fund
the contract with a plain transfer.

## 7. Sign and execute a PQ-authorized transfer

```bash
PQKEY=~/blockchain/go-ethereum/build/bin/pqkey
SEED=0000000000000000000000000000000000000000000000000000000000000007

# genesis hash of the chain (domain binding)
GHASH=$(curl -s -X POST -H 'Content-Type: application/json' --data '{"jsonrpc":"2.0","method":"eth_getBlockByNumber","params":["0x0",false],"id":1}' http://127.0.0.1:8645 | python3 -c "import sys,json; print(json.load(sys.stdin)['result']['hash'])")

# sign the execute digest (nonce = the account's current nonce)
$PQKEY sign --alg 65 --seed $SEED --chain-id 20210 --genesis-hash $GHASH \
  --account <PQAccount-address> --nonce <n> --to <recipient> --value-wei <wei>
# prints digest + sig (3309 B)
```

The digest framing (checked byte-identical on-chain):
`keccak256("XDC-PQ-TX" ‖ uint256(chainid) ‖ genesis ‖ address ‖ uint64be(nonce) ‖ to ‖ uint256(value) ‖ keccak256(data))`

Then submit `execute(to, value, data, nonce, alg, pk, sig)` from the ECDSA
payer. Easiest path — the script (does sign + ABI encode + send + verify):

```bash
python3 pq_transfer.py <PQAccount-address> <nonce> <recipient> <value-wei>
# e.g. python3 pq_transfer.py 0x252c6310d9e999c13c588eae8481b4908fb3b74b 1 0x4C2E3506ABF5eB28a31a89b543D69664805da2b9 1000000000000000000
```

Rules: nonce starts at 0 and bumps by 1 per successful execute; wrong/replayed
nonce reverts ("PQAccount: nonce"). ECDSA account only pays gas — authorization
is entirely PQ.

## 8. Regular ECDSA transactions on chain 585

```bash
KEY=$(grep '^PREFUND_PRIVATE_KEY=' ~/blockchain/ItWorksinMyLocal/.env | cut -d= -f2 | sed 's/^0x//')
/tmp/signtx/signtx http://127.0.0.1:8657 \
  0xdb7a976feb736f855fc2fd22fe4eff6f2d3595a8 \
  <recipient> <valueWei> "$KEY" 585
```

Any 585 RPC works (8657, 8545–8548, 8744, 8754). Funded accounts: prefund
`0xdb7a976f…`, owner `0x4b70ad74…` (22.5k), foundation `0xee9b50bc…` (2.5k).
The 4 sealer signers are unfunded. Min gas price 12.5 gwei.

---

## 9. SkyNet

Nodes report with `--ethstats <name>:xdc_openscan_stats_2026@stats.xdcindia.com:443`.
Dashboards: `https://skynet.xdcindia.com/stats?net=20210` and `?net=585`.

---

## 10. Bugs we hit (so you don't)

| Bug | Fix |
|---|---|
| solc default emits PUSH0; chain has no Shanghai | compile `--evm-version istanbul` |
| `abi.encodePacked(uint64)` is 8 bytes, not 32 | pqkey digest uses uint64be |
| ABI padding `32 - len%32` fires when len%32 == 0 | use `(32 - len%32) % 32` |
| puppeth genesis doesn't fund generated signers | fund the payer in genesis alloc manually |
| fork only seals V2-era blocks | `--v2block 0` (V2 from genesis) |
| peer-less devnet never leaves FULL_SYNC | `XDC_DEVNET_FORCE_AT_TIP=1` |
| unlock race: first Seal fails before keystore unlock | retrying signFn (commit `987811a`) |
| XDC tier minimum | gasPrice ≥ 12.5 gwei |
| `genesis/genesis.json` overwritten by gen-genesis.sh | restore from `genesis-585.json` |

## 11. Proven transactions (evidence)

| What | Tx | Block |
|---|---|---|
| First PQ transfer (old account, nonce 0→1) | `0xdd52a23a8096…f46a5f0` | 449 |
| Second PQ transfer (old account, nonce 2→3) | `0x73ac4a245b16…c17d2f` | 2656 |
| New account second transfer (nonce 1→2) | `0xf026ce6a60ec…073d00` | 2711 |
| ECDSA transfer on 585 | `0x98f6f010bcff…a04d5` / `0x638f4dd5ae60…f86c` | 5842 / later |

Run record: `~/blockchain/pqdemo/RUN-RECORD.md`
