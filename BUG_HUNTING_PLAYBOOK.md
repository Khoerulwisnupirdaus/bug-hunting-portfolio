# Bug Bounty Hunting — Lessons & Patterns
## Dari pengalaman audit JustLend DAO (Compound V2 fork)

---

## Vulnerability Patterns yang Sudah Dikuasai

### 1. CEI Violation (Checks-Effects-Interactions)
- **Pattern**: External call sebelum state update
- **Cari**: `doTransferOut` / `transfer` / `call` SEBELUM storage write
- **Impact**: Reentrancy (same-contract atau cross-contract)
- **Common di**: Lending protocols, DEX, vaults

### 2. First-Depositor / Donation Attack (ERC4626 Inflation)
- **Pattern**: Exchange rate pakai `balanceOf(address(this))`
- **Cari**: `balanceOf` di fungsi exchange rate/share calculation
- **Impact**: Steal deposits dari user berikutnya
- **Common di**: Vaults, lending markets, staking pools, ERC4626

### 3. Governance Snapshot Missing
- **Pattern**: `getPriorVotes()` return current balance, bukan historical
- **Cari**: Voting power tanpa checkpoint system
- **Impact**: Vote manipulation, governance takeover
- **Common di**: Governance tokens, DAO voting

### 4. Return Value Not Checked
- **Pattern**: ERC20 `transfer`/`approve` return value diabaikan
- **Cari**: `token.transfer()` tanpa `require()` atau SafeERC20
- **Impact**: Silent failures, accounting mismatch
- **Common di**: Semua contract yang handle token transfers

### 5. Hardcoded Addresses
- **Pattern**: Address di-hardcode langsung di code
- **Cari**: `address constant` atau literal hex addresses
- **Impact**: Tidak bisa upgrade, single point of failure

---

## Checklist Audit Cepat (30 menit)

### Phase 1: Recon (5 min)
- [ ] Identify: Fork dari apa? (Compound, Aave, Uniswap, dll)
- [ ] Check: Sudah di-audit? Oleh siapa?
- [ ] Read: README, docs, architecture overview
- [ ] Count: Berapa contract? Berapa lines?

### Phase 2: High-Value Targets (15 min)
- [ ] Token handling: CEI violations, reentrancy
- [ ] Share/rate calculation: Donation attacks, precision loss
- [ ] Access control: Missing modifiers, centralization
- [ ] External calls: Untrusted calls, callback attacks
- [ ] Math: Overflow, underflow, division by zero, rounding

### Phase 3: Governance & Admin (10 min)
- [ ] Voting: Snapshot mechanism, flash vote
- [ ] Timelock: Proper delays, bypass vectors
- [ ] Admin powers: What can admin do? Single key?
- [ ] Upgrade: Proxy pattern, initialization, storage collision

---

## Tools & API yang Sudah Tested

### TRON
- TronGrid API: `api.trongrid.io/wallet/triggerconstantcontract`
- Tronscan API: `apilist.tronscanapi.com/api/`
- Constant calls = simulate tanpa transaction

### EVM (Ethereum, BSC, Arbitrum, Base, etc)
- Etherscan API: Contract ABI, verified source
- eth_call: Read-only simulation
- Foundry `cast call`: CLI tool
- Tenderly: Transaction simulation

---

## Strategy untuk Alpha/Baru Projects

### Where to Find Targets
1. DeFiLlama — filter by "recently launched", sort by TVL
2. Twitter/X — search "#newlaunch #defi #audit"
3. GitHub — search recent Solidity repos with activity
4. Chain explorers — check recently deployed contracts
5. Hats Finance — alternative bounty platform (no KYC)
6. Code4rena — contest-based (tapi perlu wallet saja)
7. Discord/Telegram project — langsung contact dev

### Red Flags = Bug Goldmine
- "Unaudited" atau "audit pending"
- Fork dari protocol terkenal tapi modified
- Baru launch < 3 bulan
- TVL growing tapi team kecil
- Custom math/logic (bukan library standar)

### Reporting Template (Langsung ke Dev)
```
Subject: Security Vulnerability Found - [Severity] - [Short Title]

Hi team,

I found a [Critical/High/Medium] vulnerability in your [contract name].

**Bug**: [1-2 sentence description]
**Impact**: [What attacker can do]
**Proof**: [Code reference + explanation]
**Fix**: [Suggested fix]

I'd appreciate a bounty for this responsible disclosure.
My address: [wallet]

Thanks,
[name]
```
