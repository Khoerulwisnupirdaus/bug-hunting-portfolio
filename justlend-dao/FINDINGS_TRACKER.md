# 🔍 JustLend DAO — Bug Bounty Findings Tracker
## Target: JustLend DAO (Immunefi) | Chain: TRON | Max Reward: $50,000

---

## 📌 Status: ALL PHASES COMPLETE — READY TO SUBMIT
- Phase 1: Core contracts (CToken, CErc20, CErc20Delegate) ✅
- Phase 2: Comptroller, Oracle, Distribution Logic ✅
- Phase 3: PoC Development + Report Writing ✅
- Phase 4: Governance Deep Dive → **JACKPOT** ✅
- Phase 5: Final sweep + Immunefi report draft ✅

---

## 🏗️ Architecture
- Compound V2 fork on TRON (Solidity 0.5.12)
- Proxy: CErc20Delegator → CErc20Delegate → CErc20 → CToken
- Comptroller via Unitroller proxy
- Oracle: PriceOracleProxy → PriceOracleV1 (poster + anchor)
- Governance: GovernorBravo → WJST (voting wrapper for JST)
- TWO CToken versions: CToken.sol (deployed, vulnerable) vs CTokenERC777.sol (fixed, unused)
- 17 active markets, 6 legacy markets

---

## 📊 ALL FINDINGS (9 total, sorted by strength)

### 🔴 #9 HIGH — GOVERNANCE VOTE MANIPULATION (STRONGEST) ⭐⭐⭐⭐⭐
- WJST.getPriorVotes() IGNORES blockNumber, returns CURRENT balance
- Breaks snapshot-based voting → acquire tokens AFTER proposal, still vote
- Fix exists in their own Comp.sol (has checkpoints) but WJST doesn't
- Exploitable NOW with current deployment
- Cost to attack: ~$1,000 in JST borrowing interest
- Value at risk: Protocol governance over $500M+ TVL
- PoC: poc/GovernanceManipulationPoC.sol ✅
- Immunefi report: READY ✅

### 🟠 #7 HIGH — FIRST-DEPOSITOR DONATION ATTACK ⭐⭐⭐⭐
- exchangeRateStoredInternal uses getCashPrior (balanceOf)
- Direct transfer inflates rate → subsequent mints truncated to 0
- Affects ALL new market listings
- PoC: poc/DonationAttackPoC.sol ✅
- Immunefi report: READY ✅

### 🟡 #1 MEDIUM — CEI VIOLATION + CROSS-CONTRACT REENTRANCY ⭐⭐⭐
- CToken.sol: doTransferOut BEFORE state update
- Cross-contract path valid but NO callback tokens on TRON currently
- CTokenERC777 separation may be intentional design
- Downgraded from Critical after honest analysis
- PoC: poc/CrossContractReentrancyPoC.sol ✅
- Immunefi report: READY ✅

### 🟡 #8 MEDIUM — refreshCompSpeeds() PUBLIC ⭐⭐⭐
- Anyone can call → gas griefing + flash loan reward manipulation

### 🟡 #3 MEDIUM — USDT doTransferOut SKIP ⭐⭐
- Skips return value check for USDT → accounting risk if silent fail
- TRON USDT reverts on failure → limited practical impact

### ℹ️ #2 INFO — DUAL CTOKEN CODEBASE ⭐⭐
- CErc20Delegate inherits CToken (vulnerable), NOT CTokenERC777 (fixed)
- Supporting evidence for Finding #1

### ℹ️ #5 INFO — MISSING JST DISTRIBUTION ⭐⭐
- Comptroller.sol has no distribution hooks, ComptrollerLegacy does

### ℹ️ #6 INFO — STALE EXCHANGERATE IN LIQUIDATION ⭐
- liquidateCalculateSeizeTokens uses exchangeRateStored

### ℹ️ #4 INFO — HARDCODED USDT ADDRESS ⭐
- Confirmed correct for mainnet

---

## 📂 DELIVERABLES
- FINDINGS_TRACKER.md (this file) ✅
- poc/GovernanceManipulationPoC.sol ✅
- poc/DonationAttackPoC.sol ✅
- poc/CrossContractReentrancyPoC.sol ✅
- Immunefi report draft (3 reports, artifacts) ✅
- Findings report (comprehensive, artifacts) ✅

## 🔍 AUDIT COVERAGE
- ~40 contracts, ~10,000+ lines Solidity
- CToken, CErc20, CErc20Delegate, CErc20Delegator ✅
- Comptroller, ComptrollerLegacy, ComptrollerG1/G2 ✅
- PriceOracleV1, PriceOracleProxy ✅
- WJST, GovernorBravo, GovernorAlpha, Comp ✅
- Timelock, Reservoir, CDaiDelegate ✅
- Interest rate models, Maximillion, Lens ✅

## 🎯 SUBMIT PRIORITY
1. **Report #1: Governance manipulation (#9)** → $10k-20k target
2. **Report #2: Donation attack (#7)** → $10k target
3. **Report #3: CEI violation (#1)** → $10k target
