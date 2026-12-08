#!/usr/bin/env python3
"""PQ account-layer demo on chain 20210.

Flow: deploy PQAccount -> fund it -> sign a domain digest with ML-DSA-65 ->
submit execute() via an ECDSA gas-payer -> verify recipient balance, nonce,
and a replay attempt reverts. All through JSON-RPC on 127.0.0.1:8645.
"""
import json, subprocess, sys, urllib.request

RPC = "http://127.0.0.1:8645"
PAYER = "0xd840091697834b193f0a73495deb00dcf8f524ad"
PQKEY = "/home/rudra/blockchain/go-ethereum/build/bin/pqkey"
SEED = "0000000000000000000000000000000000000000000000000000000000000007"
CHAIN_ID = 20210
RECIPIENT = "0x4C2E3506ABF5eB28a31a89b543D69664805da2b9"  # the PQ identity address
BIN = open("/home/rudra/blockchain/pqdemo/PQAccount.bin").read().strip()
SOL = None

def rpc(method, params, nid=1):
    req = urllib.request.Request(RPC, data=json.dumps(
        {"jsonrpc": "2.0", "method": method, "params": params, "id": nid}).encode(),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r:
        out = json.load(r)
    if "error" in out:
        sys.exit(f"RPC error {method}: {out['error']}")
    return out["result"]

def keccak(hexdata):
    return rpc("web3_sha3", [hexdata])

def wait_receipt(txh):
    import time
    for _ in range(30):
        r = rpc("eth_getTransactionReceipt", [txh])
        if r:
            return r
        time.sleep(1)
    sys.exit("no receipt")

def send(data, to=None, value=0):
    tx = {"from": PAYER, "data": data, "gas": "0x2dc6c0", "gasPrice": "0x4a817c800"}  # 20 gwei >= XDC tier min (12.5 gwei)
    if to: tx["to"] = to
    if value: tx["value"] = hex(value)
    txh = rpc("eth_sendTransaction", [tx])
    return wait_receipt(txh)

def pad32(n): return n.to_bytes(32, "big").hex()

# ABI padding: only pad when the length is not already a multiple of 32.
def pad_bytes(b): return b.hex() + "00" * ((32 - len(b) % 32) % 32)

# --- 1. chain facts ---------------------------------------------------------
genesis_hash = rpc("eth_getBlockByNumber", ["0x0", False])["hash"]
tip = int(rpc("eth_blockNumber", []), 16)
print(f"chain 20210 tip={tip} genesis={genesis_hash}")

# --- 2. PQ key facts ---------------------------------------------------------
addr_out = subprocess.run([PQKEY, "addr", "--alg", "65", "--seed", SEED],
                          capture_output=True, text=True).stdout
vals = {}
for l in addr_out.strip().splitlines():
    k, v = l.split(": ", 1)
    vals[k.strip()] = v.strip()
pubkey_hex, pkhash, pq_address = vals["pubkey"], vals["pkhash"], vals["address"]
print(f"PQ identity: {pq_address} pkhash={pkhash[:18]}...")

# --- 3. deploy PQAccount(pkHash, genesisHash) -------------------------------
initcode = BIN + pkhash.replace("0x", "") + genesis_hash[2:]
receipt = send("0x" + initcode)
contract = receipt["contractAddress"]
print(f"PQAccount deployed at {contract} status={receipt['status']}")

# --- 4. fund it ---------------------------------------------------------------
fund_receipt = send("0x", to=contract, value=5 * 10**18)
print(f"funded 5 XDC status={fund_receipt['status']}")

# --- 5. sign the execute digest ---------------------------------------------
value = 10**18  # 1 XDC to the PQ address
nonce = 0
sign_out = subprocess.run([PQKEY, "sign", "--alg", "65", "--seed", SEED,
    "--chain-id", str(CHAIN_ID), "--genesis-hash", genesis_hash,
    "--account", contract, "--nonce", str(nonce),
    "--to", RECIPIENT, "--value-wei", str(value)],
    capture_output=True, text=True).stdout
sig_hex = [l.split(": ")[1] for l in sign_out.strip().splitlines() if l.startswith("sig:")][0]
print(f"signed digest: {[l for l in sign_out.splitlines() if 'digest' in l][0][:60]}")

# --- 6. build execute() calldata --------------------------------------------
selector = keccak("0x" + "execute(address,uint256,bytes,uint64,uint8,bytes,bytes)"
                  .encode().hex())[:10]
data_part = pad32(0)  # empty bytes
pk = bytes.fromhex(pubkey_hex)
pk_part = pad32(len(pk)) + pad_bytes(pk)
sig = bytes.fromhex(sig_hex)
sig_part = pad32(len(sig)) + pad_bytes(sig)
pk_off = 224 + 32
sig_off = pk_off + 32 + len(pk) // 32 * 32
head = (pad32(int(RECIPIENT, 16)) + pad32(value) + pad32(224)
        + pad32(nonce) + pad32(3) + pad32(pk_off) + pad32(sig_off))
calldata = selector + head + data_part + pk_part + sig_part

# --- 7. execute: the PQ-authorized transaction -------------------------------
before = int(rpc("eth_getBalance", [RECIPIENT, "latest"]), 16)
exec_receipt = send(calldata, to=contract)
after = int(rpc("eth_getBalance", [RECIPIENT, "latest"]), 16)
nonce_after = int(rpc("eth_call", [{"to": contract, "data":
    keccak("0x" + "nonce()".encode().hex())[:10]}, "latest"]), 16)
print(f"execute status={exec_receipt['status']} gasUsed={int(exec_receipt['gasUsed'],16)}")
print(f"recipient balance: {before} -> {after} wei (expect +{value})")
print(f"contract nonce: {nonce_after} (expect 1)")
assert exec_receipt["status"] == "0x1"
assert after - before == value
assert nonce_after == 1

# --- 8. replay must fail ------------------------------------------------------
replay = send(calldata, to=contract)
print(f"replay status={replay['status']} (expect 0x0 = reverted)")
assert replay["status"] == "0x0"
print("\nALL CHECKS PASSED: PQ address transacted via ML-DSA-65 authorization on chain 20210")
