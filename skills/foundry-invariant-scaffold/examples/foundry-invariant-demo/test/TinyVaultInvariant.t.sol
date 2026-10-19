// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "forge-std/Test.sol";
import "forge-std/StdInvariant.sol";
import "../src/TinyVault.sol";

contract TinyVaultHandler is Test {
    TinyVault public immutable vault;
    uint256 public ghostDeposited;
    uint256 public ghostWithdrawn;
    uint256 public unexpectedFailures;

    constructor(TinyVault vault_) {
        vault = vault_;
    }

    function deposit(uint256 actorSeed, uint256 rawAmount) external {
        address actor = address(uint160(1000 + (actorSeed % 3)));
        uint256 amount = bound(rawAmount, 1, 10 ether);
        vm.deal(actor, actor.balance + amount);
        vm.prank(actor);
        try vault.deposit{value: amount}() {
            ghostDeposited += amount;
        } catch {
            unexpectedFailures += 1;
        }
    }

    function withdraw(uint256 actorSeed, uint256 rawAmount) external {
        address actor = address(uint160(1000 + (actorSeed % 3)));
        uint256 balance = vault.balanceOf(actor);
        if (balance == 0) return;

        uint256 amount = bound(rawAmount, 1, balance);
        vm.prank(actor);
        try vault.withdraw(amount) {
            ghostWithdrawn += amount;
        } catch {
            unexpectedFailures += 1;
        }
    }
}

contract TinyVaultInvariantTest is StdInvariant, Test {
    TinyVault internal vault;
    TinyVaultHandler internal handler;

    function setUp() public {
        vault = new TinyVault();
        handler = new TinyVaultHandler(vault);
        targetContract(address(handler));
    }

    function invariant_accountingMatchesGhostModel() public view {
        assertEq(vault.totalAccounted(), handler.ghostDeposited() - handler.ghostWithdrawn());
        assertEq(address(vault).balance, vault.totalAccounted());
    }

    function invariant_handlerOperationsDoNotUnexpectedlyFail() public view {
        assertEq(handler.unexpectedFailures(), 0);
    }
}
