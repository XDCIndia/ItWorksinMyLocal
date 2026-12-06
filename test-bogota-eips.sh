#!/bin/bash
# Test script for 7 Bogotá EIPs using ItWorksinMyLocal
# This script runs the XDC Geth client with the 7 Bogotá EIPs implemented
# by building from the Parth-4518/xdc-xdpos-debugging-exercise fork.

set -e

# Configuration for testing 7 Bogotá EIPs
export XDPOS_REPO="https://github.com/Parth-4518/xdc-xdpos-debugging-exercise"
export XDPOS_DIR="${XDPOS_DIR:-$_LIB_DIR/../go-ethereum}"
export BIN_SOURCE="build"
export CLIENT="geth"

# Bogotá EIPs implemented:
# 1. EIP-8141  - Frame Transactions
# 2. EIP-8131  - Unified Transaction Content Gas Floor
# 3. EIP-2780  - EOF / Resource-Based Intrinsic Gas
# 4. EIP-7709  - BLOCKHASH from Storage (EIP-2935)
# 5. EIP-7623  - Increase Calldata Cost
# 6. EIP-3298  - Remove Storage-Clear Refund
# 7. EIP-5920  - PAY Opcode

# Branch with implementations: hegota-phase14 (contains Bogotá EIPs)
# Note: Branch name is historical - contains Bogotá EIPs, not Hegotá

echo "=== Testing 7 Bogotá EIPs with ItWorksinMyLocal ==="
echo "Repository: $XDPOS_REPO"
echo "Branch: hegota-phase14"
echo "EIPs: 8141, 8131, 2780, 7709, 7623, 3298, 5920"
echo ""

# Build go-ethereum from source with Bogotá EIPs
echo "Building go-ethereum with Bogotá EIPs..."
source ./lib.sh
ensure_bins

# Get the built binary
GETH_BIN="$_LIB_DIR/bin/geth/$PLATFORM/geth"
echo "Built binary: $GETH_BIN"
$GETH_BIN version

# Run unit tests for all 7 EIPs
echo ""
echo "=== Running unit tests for 7 Bogotá EIPs ==="
cd "$XDPOS_DIR"
go clean -testcache
go test ./core/... -run "EIP|Frame" -count=1 -v 2>&1 | tee /tmp/bogota_eips_test_results.log

# Summary
echo ""
echo "=== Test Summary ==="
grep -E "^(ok|FAIL)" /tmp/bogota_eips_test_results.log
echo ""
echo "Full logs: /tmp/bogota_eips_test_results.log"
echo ""
echo "To run the XDC network with these EIPs:"
echo "  1. ./setup.sh --new 4 --no-run"
echo "  2. ./configure-exercise-net.sh"
echo "  3. GETH_BIN=\"$GETH_BIN\" ./run-exercise.sh"
echo ""
echo "Then observe block production after block 900 (v2 switch)"
echo "Verify EIP-8141 FrameTx, EIP-8131 floor, EIP-7709 BLOCKHASH, etc."