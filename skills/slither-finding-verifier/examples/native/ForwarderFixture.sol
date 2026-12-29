// SPDX-License-Identifier: MIT
pragma solidity 0.8.24;

/// @notice Tiny analyzer teaching fixture. Do not deploy.
contract SafeForwarder {
    function relay(address payable recipient) external payable {
        (bool ok, ) = recipient.call{value: msg.value}("");
        require(ok, "relay failed");
    }
}

/// @notice Intentionally defective control. Do not deploy.
contract BrokenForwarder {
    function relay(address payable recipient) external payable {
        recipient.call{value: msg.value}("");
    }
}
