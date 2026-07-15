# JustLend DAO — Security Research

## Target
- **Protocol**: JustLend DAO (Compound V2 fork on TRON)
- **Chain**: TRON Mainnet
- **TVL**: $500M+
- **Contracts**: ~40 files, ~10,000+ lines Solidity 0.5.12

## Key Finding: Governance Vote Manipulation

### WJST.getPriorVotes() Ignores blockNumber

**Contract**: `WJST.sol` (TXk9LnTnLN7oH96H3sKxJayMxLxR9M4ZD6)

```solidity
// THE BUG — blockNumber completely ignored
function getPriorVotes(address account, uint256 blockNumber) public view returns (uint256){
    blockNumber;                    // ← IGNORED
    return balanceOf_[account];     // ← Returns CURRENT balance
}
```

**On-chain proof** (verified via TronGrid API):
```
Holder: 0x5072cd16e5618d69384a480c2d6d1b2ad01e62d9

balanceOf(holder):                  9.00 WJST

getPriorVotes(holder,          0) = 9.00 WJST  <-- SAME (should be 0 at genesis!)
getPriorVotes(holder,          1) = 9.00 WJST  <-- SAME
getPriorVotes(holder,        100) = 9.00 WJST  <-- SAME
getPriorVotes(holder,    1000000) = 9.00 WJST  <-- SAME
getPriorVotes(holder,   10000000) = 9.00 WJST  <-- SAME
getPriorVotes(holder,   50000000) = 9.00 WJST  <-- SAME
getPriorVotes(holder,   99999999) = 9.00 WJST  <-- SAME

VERDICT: blockNumber is COMPLETELY IGNORED
```

**Impact**: Anyone can acquire JST tokens AFTER a governance proposal is created and still vote on it. The correct checkpoint implementation exists in JustLend's own `Comp.sol` but was not replicated in `WJST.sol`.

**Mitigating factor**: WJST has a locking mechanism (`voteFresh`) that prevents flash loan voting. However, borrow-and-vote attacks remain possible.

## All Findings (9 total)

| # | Severity | Finding | PoC |
|---|----------|---------|-----|
| 9 | HIGH | Governance: getPriorVotes ignores blockNumber | ✅ |
| 7 | HIGH | First-depositor donation attack | ✅ |
| 1 | MEDIUM | CEI violation + cross-contract reentrancy | ✅ |
| 8 | MEDIUM | refreshCompSpeeds() public griefing | — |
| 3 | MEDIUM | USDT doTransferOut skip return validation | — |
| 2 | INFO | Dual CToken codebase (vuln vs fixed) | — |
| 5 | INFO | Missing JST distribution logic | — |
| 6 | INFO | Stale exchangeRate in liquidation | — |
| 4 | INFO | Hardcoded USDT address | — |

## Directory Structure

```
justlend-dao/
├── README.md              # This file
├── FINDINGS_TRACKER.md    # Detailed findings log
├── poc/                   # Proof of Concept contracts
│   ├── GovernanceManipulationPoC.sol
│   ├── DonationAttackPoC.sol
│   └── CrossContractReentrancyPoC.sol
├── scripts/               # On-chain verification scripts
│   ├── verify_onchain_v2.py
│   ├── honest_analysis.py
│   └── attack_simulation.py
└── evidence/              # On-chain evidence & screenshots
    └── onchain_verification_output.md
```

## Honest Assessment

The governance bug is **real and verified on-chain**, but current practical exploitability is **moderate** because:
- One whale controls ~85% of voting power (600M/700M WJST)
- All 41 proposals passed with 100% margin (0 against votes)
- Swinging votes against the dominant whale requires 600M+ WJST

The bug IS a legitimate design flaw (Comp.sol in the same repo has proper checkpoints) and would become critical if governance decentralizes.
