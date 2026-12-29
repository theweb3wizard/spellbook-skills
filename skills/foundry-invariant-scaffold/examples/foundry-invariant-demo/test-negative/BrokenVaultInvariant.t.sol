// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "forge-std/Test.sol";
import "forge-std/StdInvariant.sol";
import "../src/TinyVault.sol";
import "../test/TinyVaultInvariant.t.sol";

/// @dev Deliberate mutation, never deploy. The same invariant must expose this defect.
contract BrokenTinyVault is TinyVault {
    function deposit() external payable override {
        require(msg.value > 0, "zero deposit");
        balanceOf[msg.sender] += msg.value;
        // Deliberately omit totalAccounted += msg.value.
    }
}

contract BrokenVaultInvariantTest is StdInvariant, Test {
    TinyVault internal vault;
    TinyVaultHandler internal handler;

    function setUp() public {
        vault = new BrokenTinyVault();
        handler = new TinyVaultHandler(vault);
        targetContract(address(handler));
    }

    function invariant_accountingMustDetectOmittedDepositAccounting() public view {
        assertEq(vault.totalAccounted(), handler.ghostDeposited() - handler.ghostWithdrawn());
        assertEq(address(vault).balance, vault.totalAccounted());
    }
}
