// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

/// @dev A deliberately small teaching contract. Not intended for production use.
contract TinyVault {
    mapping(address => uint256) public balanceOf;
    uint256 public totalAccounted;

    function deposit() external payable virtual {
        require(msg.value > 0, "zero deposit");
        balanceOf[msg.sender] += msg.value;
        totalAccounted += msg.value;
    }

    function withdraw(uint256 amount) external {
        uint256 userBalance = balanceOf[msg.sender];
        require(amount > 0 && amount <= userBalance, "invalid amount");

        balanceOf[msg.sender] = userBalance - amount;
        totalAccounted -= amount;

        (bool ok, ) = msg.sender.call{value: amount}("");
        require(ok, "transfer failed");
    }
}
