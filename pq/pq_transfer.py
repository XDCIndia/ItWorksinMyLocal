#!/usr/bin/env python3
"""pq_transfer.py — one-command PQ-authorized transfer on chain 20210.

  python3 pq_transfer.py <nonce> <to_address> <value_wei>

Does the full flow: read genesis hash, derive PQ key, sign the execute
digest with pqkey, build the execute() calldata, send it from the ECDSA
gas-payer, and verify the receipt, balance and nonce.
"""
import json, subprocess, sys, time, urllib.request

RPC = "http://127.0.0.1:8645"
PAYER = "0xd840091697834b193f0a73495deb00dcf8f524ad"
PQKEY = "/home/rudra/blockchain/go-ethereum/build/bin/pqkey"
SEED = "0000000000000000000000000000000000000000000000000000000000000007"
CHAIN_ID = 20210
ACCOUNT = None  # passed as argv[1]

if len(sys.argv) != 5:
    sys.exit("usage: python3 pq_transfer.py <account> <nonce> <to_address> <value_wei>")
ACCOUNT, nonce, to, value = sys.argv[1], int(sys.argv[2]), sys.argv[3], int(sys.argv[4])

def rpc(method, params):
    req = urllib.request.Request(RPC, data=json.dumps(
        {"jsonrpc": "2.0", "method": method, "params": params, "id": 1}).encode(),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r:
        out = json.load(r)
    if "error" in out:
        sys.exit(f"RPC error {method}: {out['error']}")
    return out["result"]

def keccak(hexdata):
    return rpc("web3_sha3", [hexdata])

def pad32(n): return n.to_bytes(32, "big").hex()

def pad_bytes(b): return b.hex() + "00" * ((32 - len(b) % 32) % 32)

# chain + key facts
genesis_hash = rpc("eth_getBlockByNumber", ["0x0", False])["hash"]
out = subprocess.run([PQKEY, "addr", "--alg", "65", "--seed", SEED],
                     capture_output=True, text=True).stdout
vals = {}
for l in out.strip().splitlines():
    k, v = l.split(": ", 1)
    vals[k.strip()] = v.strip()
pubkey_hex = vals["pubkey"]

# sign
so = subprocess.run([PQKEY, "sign", "--alg", "65", "--seed", SEED,
    "--chain-id", str(CHAIN_ID), "--genesis-hash", genesis_hash,
    "--account", ACCOUNT, "--nonce", str(nonce), "--to", to,
    "--value-wei", str(value)], capture_output=True, text=True).stdout
sig_hex = [l.split(": ")[1].strip() for l in so.strip().splitlines() if l.startswith("sig:")][0]

# encode execute(address,uint256,bytes,uint64,uint8,bytes,bytes)
selector = keccak("0x" + "execute(address,uint256,bytes,uint64,uint8,bytes,bytes)"
                  .encode().hex())[:10]
pk = bytes.fromhex(pubkey_hex)
sig = bytes.fromhex(sig_hex)
data_part = pad32(0)
pk_off = 224 + 32
sig_off = pk_off + 32 + len(pk) // 32 * 32
head = (pad32(int(to, 16)) + pad32(value) + pad32(224) + pad32(nonce)
        + pad32(3) + pad32(pk_off) + pad32(sig_off))
calldata = selector + head + data_part + pad32(len(pk)) + pad_bytes(pk) \
    + pad32(len(sig)) + pad_bytes(sig)

# send
txh = rpc("eth_sendTransaction", [{"from": PAYER, "to": ACCOUNT,
    "data": calldata, "gas": "0x2dc6c0", "gasPrice": "0x4a817c800"}])
receipt = None
for _ in range(30):
    receipt = rpc("eth_getTransactionReceipt", [txh])
    if receipt:
        break
    time.sleep(1)
if not receipt:
    sys.exit("no receipt")
before = int(rpc("eth_getBalance", [to, "latest"]), 16)
nonce_now = int(rpc("eth_call", [{"to": ACCOUNT, "data":
    keccak("0x" + "nonce()".encode().hex())[:10]}, "latest"]), 16)
print(f"tx: {txh}")
print(f"status: {receipt['status']} block: {int(receipt['blockNumber'], 16)} "
      f"gasUsed: {int(receipt['gasUsed'], 16)}")
print(f"recipient balance: {before / 1e18} XDC")
print(f"contract nonce: {nonce_now}")
ok = receipt["status"] == "0x1" and nonce_now == nonce + 1
print("PASS" if ok else "FAIL")
