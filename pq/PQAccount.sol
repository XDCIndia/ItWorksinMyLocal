// SPDX-License-Identifier: LGPL-3.0
pragma solidity ^0.8.39;

/// @title PQAccount — devnet PQ smart-account for the XDC PQ account layer.
/// @notice Funds are authorised by an ML-DSA signature, verified on-chain by
/// the devnet precompile at 0x5052. An ECDSA EOA only pays gas; the authorisation
/// is entirely post-quantum. The contract stores only keccak256(pubkey); the
/// full pubkey travels in calldata each call (cheaper than 61 cold SLOADs).
/// Digest framing follows chain 20200's "XDPoS2-<KIND>:<chainId>" convention,
/// adapted for transactions as "XDC-PQ-TX".
/// @dev Minimal build: the key is immutable (constructor pkHash), matching the
/// chain-20200 registry's no-rotation stance. A rotate(newPk, oldSig) function
/// is designed (digest binds chain id + genesis + nonce + new pkHash) but not
/// built — same status as the chain-20200 report's rotation item.
contract PQAccount {
    /// @notice The devnet ML-DSA verify precompile (contracts_pq.go).
    address constant PQ_PRECOMPILE = 0x0000000000000000000000000000000000005052;

    bytes32 public immutable pkHash;
    bytes32 public immutable genesisHash;
    uint64 public nonce;

    constructor(bytes32 _pkHash, bytes32 _genesisHash) {
        pkHash = _pkHash;
        genesisHash = _genesisHash;
    }

    /// @notice Plain transfers fund the account; authorisation only matters
    /// for execute(), not for receiving value.
    receive() external payable {}

    /// @notice Execute a call authorised by an ML-DSA signature over the
    /// domain digest.
    /// @param to target
    /// @param value wei to send
    /// @param data calldata for the call
    /// @param n the account nonce (anti-replay)
    /// @param alg 2=ML-DSA-44, 3=ML-DSA-65, 4=ML-DSA-87
    /// @param pk the ML-DSA public key (keccak(pk) must equal pkHash)
    /// @param sig ML-DSA signature over the domain digest
    function execute(
        address to,
        uint256 value,
        bytes calldata data,
        uint64 n,
        uint8 alg,
        bytes calldata pk,
        bytes calldata sig
    ) external returns (bytes memory) {
        require(n == nonce, "PQAccount: nonce");
        require(keccak256(pk) == pkHash, "PQAccount: pubkey");
        bytes32 digest = keccak256(abi.encodePacked(
            "XDC-PQ-TX", block.chainid, genesisHash, address(this),
            n, to, value, keccak256(data)
        ));
        bytes memory input = abi.encodePacked(alg, pk, digest, sig);
        (bool ok, bytes memory out) = PQ_PRECOMPILE.staticcall(input);
        require(ok && out.length == 32 && bytes32(out) == bytes32(uint256(1)),
            "PQAccount: signature");
        nonce = n + 1;
        (bool sent, bytes memory ret) = to.call{value: value}(data);
        require(sent, "PQAccount: call");
        return ret;
    }
}
