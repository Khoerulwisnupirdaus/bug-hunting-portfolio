# On-Chain Verification Output

## Test Date: 2026-07-15
## Network: TRON Mainnet
## Tool: TronGrid API (constant contract calls)

---

## Test 1: WJST Contract Status

```
Contract: TXk9LnTnLN7oH96H3sKxJayMxLxR9M4ZD6
totalSupply():   100,011,941.38 WJST
totalLocked():   600,005,442.75 WJST (locked in votes)
```

**Result**: WJST is LIVE with 700M+ total tokens

---

## Test 2: GovernorBravo Connection

```
GovernorBravo: TEqiF5JbhDPD77yjEfnEMncGRZNDt2uogD
GovernorBravo.wjst(): 0x...eeda4dfab78d92917f11df192f9b460715d7f67b
Expected WJST:        0x...eeda4dfab78d92917f11df192f9b460715d7f67b
Match: YES
proposalCount: 41
votingPeriod: 86400 blocks (~72.0 hours)
proposalThreshold: 200,000,000 WJST
```

**Result**: GovernorBravo confirmed using WJST for voting

---

## Test 3: getPriorVotes Bug Verification (CRITICAL)

```
Holder: 0x5072cd16e5618d69384a480c2d6d1b2ad01e62d9
balanceOf(holder):                  9.00 WJST
lockOf(holder):                     1.00 WJST

getPriorVotes(holder,          0) = 9.00 WJST <-- SAME AS balanceOf
getPriorVotes(holder,          1) = 9.00 WJST <-- SAME AS balanceOf
getPriorVotes(holder,        100) = 9.00 WJST <-- SAME AS balanceOf
getPriorVotes(holder,    1000000) = 9.00 WJST <-- SAME AS balanceOf
getPriorVotes(holder,   10000000) = 9.00 WJST <-- SAME AS balanceOf
getPriorVotes(holder,   50000000) = 9.00 WJST <-- SAME AS balanceOf
getPriorVotes(holder,   99999999) = 9.00 WJST <-- SAME AS balanceOf
```

**Result**: BUG CONFIRMED — blockNumber parameter is COMPLETELY IGNORED. 
All 7 calls with different block numbers return the identical value (current balance).
At block 0 (TRON genesis), this address did NOT exist, yet getPriorVotes returns 9.00.

---

## Test 4: Governance Vote History

```
ID     State       forVotes(M)   againstVotes(M)  Margin
22     Executed         700.0M           0.0M      700.0M (100%)
23     Executed         600.0M           0.0M      600.0M (100%)
24     Executed         600.0M           0.0M      600.0M (100%)
...
36     Executed         700.0M           0.9M      699.1M (100%)
...
41     Executed         600.0M           0.0M      600.0M (100%)

Average margin: 100.0%
Close votes (<30% margin): 0/20
```

**Result**: Governance is centralized — one whale controls all outcomes.
No contested votes in history. Bug exploitability is moderate given current structure.

---

## Conclusion

- getPriorVotes bug: **CONFIRMED ON-CHAIN**
- Governance actively used: **YES (41 proposals, 600M locked)**
- Practical exploitability: **MODERATE** (centralized governance reduces impact)
- Should be fixed: **YES** (Comp.sol in same repo has correct implementation)
