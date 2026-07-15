# 🔍 Bug Hunting Portfolio

Smart contract security research and vulnerability discoveries.

## Projects

### [JustLend DAO](./justlend-dao/)
- **Chain**: TRON
- **Type**: Compound V2 fork — Lending protocol
- **TVL**: $500M+
- **Findings**: 9 vulnerabilities (3 with PoC)
- **Strongest**: Governance vote manipulation — `WJST.getPriorVotes()` ignores `blockNumber`, returns current balance instead of historical snapshot
- **On-chain proof**: Verified on TRON mainnet via TronGrid API

## Vulnerability Patterns Mastered

| Pattern | Severity | Applicable To |
|---------|----------|---------------|
| CEI Violation / Reentrancy | Critical | Lending, DEX, Vaults |
| First-Deposit Donation Attack | High | Vaults, Lending, ERC4626 |
| Governance Snapshot Missing | High | DAO, Governance tokens |
| Return Value Not Checked | Medium | All token handlers |
| Access Control Missing | Critical | Any contract |
| Oracle Manipulation | Critical | Lending, Derivatives |

## Tools & Methodology

- **On-chain verification**: Python scripts using TronGrid/Etherscan APIs
- **PoC development**: Solidity contracts demonstrating exploits
- **Pattern matching**: Systematic checklist-based audit approach
- **Reference**: [Bug Hunting Playbook](./BUG_HUNTING_PLAYBOOK.md)

## Contact

For responsible disclosure discussions, reach out via GitHub issues.

## Disclaimer

All findings are reported through responsible disclosure. No exploits were executed on mainnet. Code analysis and constant (read-only) calls only.
