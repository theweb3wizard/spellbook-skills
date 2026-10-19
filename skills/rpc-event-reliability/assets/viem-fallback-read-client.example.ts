/**
 * Example read-only viem transport configuration.
 * Pin and check the installed viem version before copying options into a project.
 * This client is for reads; it does not sign or send transactions.
 */
import { createPublicClient, fallback, http } from 'viem';
import { mainnet } from 'viem/chains';

const primary = process.env.ETH_RPC_PRIMARY;
const secondary = process.env.ETH_RPC_SECONDARY;
if (!primary || !secondary) {
  throw new Error('Set ETH_RPC_PRIMARY and ETH_RPC_SECONDARY in the environment.');
}

export const publicClient = createPublicClient({
  chain: mainnet,
  transport: fallback(
    [http(primary), http(secondary)],
    {
      // Confirm these options against the exact viem version in package-lock.
      retryCount: 2,
      retryDelay: 200,
      rank: true,
    },
  ),
});

// At startup, check publicClient.getChainId() against the configured chain.
// Keep credentials redacted from all diagnostic logs. Do not reuse this fallback
// configuration as a blanket retry wrapper around state-changing broadcasts.
