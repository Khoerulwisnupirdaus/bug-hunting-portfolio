import requests, time, json

TRONGRID_API = "https://api.trongrid.io"
WJST_HEX = "41eeda4dfab78d92917f11df192f9b460715d7f67b"
CALLER_HEX = "410000000000000000000000000000000000000000"

def call_constant(contract_hex, func_sel, param=""):
    url = f"{TRONGRID_API}/wallet/triggerconstantcontract"
    payload = {"owner_address": CALLER_HEX, "contract_address": contract_hex,
               "function_selector": func_sel, "parameter": param, "visible": False}
    resp = requests.post(url, json=payload, timeout=15)
    data = resp.json()
    if "constant_result" in data and data["constant_result"]:
        return data["constant_result"][0]
    return "ERROR"

def pad_addr(a): return a.zfill(64)
def pad_uint(v): return hex(v)[2:].zfill(64)

print("=== Step 1: Finding WJST holders via events ===")
found_holder = None

# Get Deposit events
try:
    url = f"{TRONGRID_API}/v1/contracts/TXk9LnTnLN7oH96H3sKxJayMxLxR9M4ZD6/events?event_name=Deposit&limit=10&order_by=block_timestamp,desc"
    resp = requests.get(url, timeout=15)
    data = resp.json()
    if "data" in data:
        for ev in data["data"]:
            result = ev.get("result", {})
            depositor = result.get("dst", result.get("0", ""))
            amount = result.get("sad", result.get("1", "0"))
            if depositor and len(depositor) >= 40:
                dhex = depositor[-40:]
                # Check their current balance
                param = pad_addr(dhex)
                bal_r = call_constant(WJST_HEX, "balanceOf(address)", param)
                bal_v = int(bal_r, 16) if bal_r != "ERROR" else 0
                print(f"  Depositor 0x{dhex[:8]}... balance: {bal_v/1e18:,.2f} WJST")
                if bal_v > 0:
                    found_holder = dhex
                    print(f"  >>> FOUND holder with balance!")
                    break
                time.sleep(0.3)
    else:
        print(f"  No Deposit events found")
except Exception as e:
    print(f"  Error: {e}")

# Fallback: try known addresses from contractMap
if not found_holder:
    print()
    print("=== Step 1b: Checking known addresses ===")
    known = [
        "TCdKttqkTNUpWkkUaUJCLNZkhQtiMZULNK",
        "TT2T17KZhoDu47i2E4FWxfG79zdkEWkU9N",
        "TWdADLZv6QsrbghpPHcPPErKLLKYgsAU6h",
        "TSXTHxi4HEmCSjhRkZaHkJD1oj13pYJSPU",
        "TJGXVZUwTZWt2YKssZ1MhQaVCYYosbyipR",
    ]
    for addr_b58 in known:
        try:
            resp = requests.get(f"{TRONGRID_API}/v1/accounts/{addr_b58}", timeout=10)
            adata = resp.json()
            if "data" in adata and len(adata["data"]) > 0:
                addr_hex = adata["data"][0].get("address", "")
                if addr_hex:
                    param = pad_addr(addr_hex[-40:])
                    bal_r = call_constant(WJST_HEX, "balanceOf(address)", param)
                    bal_v = int(bal_r, 16) if bal_r != "ERROR" else 0
                    if bal_v > 0:
                        print(f"  FOUND: {addr_b58} = 0x{addr_hex[-40:]} has {bal_v/1e18:,.2f} WJST")
                        found_holder = addr_hex[-40:]
                        break
                    else:
                        print(f"  {addr_b58}: 0 WJST")
            time.sleep(0.3)
        except Exception as e:
            print(f"  Error: {e}")

# Fallback 2: Try WithdrawVote events (holders who unlocked votes = have balance)
if not found_holder:
    print()
    print("=== Step 1c: Checking WithdrawVote events ===")
    try:
        url = f"{TRONGRID_API}/v1/contracts/TXk9LnTnLN7oH96H3sKxJayMxLxR9M4ZD6/events?event_name=WithdrawVote&limit=10&order_by=block_timestamp,desc"
        resp = requests.get(url, timeout=15)
        data = resp.json()
        if "data" in data:
            for ev in data["data"]:
                result = ev.get("result", {})
                voter = result.get("src", result.get("0", ""))
                if voter and len(voter) >= 40:
                    vhex = voter[-40:]
                    param = pad_addr(vhex)
                    bal_r = call_constant(WJST_HEX, "balanceOf(address)", param)
                    bal_v = int(bal_r, 16) if bal_r != "ERROR" else 0
                    print(f"  Voter 0x{vhex[:8]}... balance: {bal_v/1e18:,.2f} WJST")
                    if bal_v > 0:
                        found_holder = vhex
                        print(f"  >>> FOUND holder with balance!")
                        break
                    time.sleep(0.3)
    except Exception as e:
        print(f"  Error: {e}")

# Fallback 3: Try Transfer events with nonzero destination
if not found_holder:
    print()
    print("=== Step 1d: Transfer events to find recipients ===")
    try:
        url = f"{TRONGRID_API}/v1/contracts/TXk9LnTnLN7oH96H3sKxJayMxLxR9M4ZD6/events?event_name=Transfer&limit=20&order_by=block_timestamp,desc"
        resp = requests.get(url, timeout=15)
        data = resp.json()
        if "data" in data:
            seen = set()
            for ev in data["data"]:
                result = ev.get("result", {})
                # Transfer(src, dst, sad)
                dst = result.get("dst", result.get("1", ""))
                src = result.get("src", result.get("0", ""))
                for addr in [dst, src]:
                    if addr and len(addr) >= 40 and addr != "0x" + "0" * 40:
                        ahex = addr[-40:]
                        if ahex in seen or ahex == "0" * 40:
                            continue
                        seen.add(ahex)
                        param = pad_addr(ahex)
                        bal_r = call_constant(WJST_HEX, "balanceOf(address)", param)
                        bal_v = int(bal_r, 16) if bal_r != "ERROR" else 0
                        if bal_v > 0:
                            print(f"  FOUND: 0x{ahex} has {bal_v/1e18:,.2f} WJST")
                            found_holder = ahex
                            break
                        time.sleep(0.2)
                if found_holder:
                    break
    except Exception as e:
        print(f"  Error: {e}")

# ===== THE CRITICAL TEST =====
print()
print("=" * 60)
print("CRITICAL BUG VERIFICATION: getPriorVotes()")
print("=" * 60)

if found_holder:
    holder = found_holder
    print(f"Holder: 0x{holder}")
    print()
    
    # Get balanceOf
    param = pad_addr(holder)
    bal_r = call_constant(WJST_HEX, "balanceOf(address)", param)
    bal_v = int(bal_r, 16) if bal_r != "ERROR" else 0
    print(f"balanceOf(holder):                  {bal_v/1e18:,.2f} WJST")
    
    # Get lockOf
    lock_r = call_constant(WJST_HEX, "lockOf(address)", param)
    lock_v = int(lock_r, 16) if lock_r != "ERROR" else 0
    print(f"lockOf(holder):                     {lock_v/1e18:,.2f} WJST")
    print()
    
    # THE TEST: getPriorVotes at wildly different block numbers
    print("--- getPriorVotes at different blockNumbers ---")
    test_blocks = [0, 1, 100, 1000000, 10000000, 50000000, 99999999]
    results = []
    
    for block in test_blocks:
        param2 = pad_addr(holder) + pad_uint(block)
        r = call_constant(WJST_HEX, "getPriorVotes(address,uint256)", param2)
        v = int(r, 16) if r != "ERROR" else -1
        results.append(v)
        if v >= 0:
            match = " <-- SAME AS balanceOf" if v == bal_v else ""
            print(f"getPriorVotes(holder, {block:>10})  = {v/1e18:,.2f} WJST{match}")
        else:
            print(f"getPriorVotes(holder, {block:>10})  = ERROR")
        time.sleep(0.3)
    
    # VERDICT
    print()
    print("=" * 60)
    print("VERDICT")
    print("=" * 60)
    
    int_results = [r for r in results if r >= 0]
    if len(int_results) >= 2:
        unique_vals = set(int_results)
        if len(unique_vals) == 1 and int_results[0] == bal_v:
            print("BUG CONFIRMED ON TRON MAINNET!")
            print()
            print(f"  getPriorVotes returns {bal_v/1e18:,.2f} for ALL blockNumbers")
            print(f"  balanceOf also returns {bal_v/1e18:,.2f}")
            print(f"  They are IDENTICAL - blockNumber is COMPLETELY IGNORED")
            print()
            print("  PROOF: At block 0 (TRON genesis), this address did NOT exist.")
            print("  A correct implementation MUST return 0 for block 0.")
            print(f"  Instead it returns {int_results[0]/1e18:,.2f} = current balance.")
            print()
            print("  This means ANYONE can:")
            print("  1. Buy/borrow JST tokens AFTER a proposal is created")
            print("  2. Wrap to WJST")
            print("  3. Vote on active proposals with post-creation tokens")
            print("  4. Manipulate governance outcomes")
        elif len(unique_vals) == 1 and int_results[0] == 0:
            print("All returns 0 (holder might have 0 balance). Need holder with balance.")
        elif len(unique_vals) > 1:
            print("DIFFERENT values for different blocks - bug NOT confirmed on-chain")
            for i, block in enumerate(test_blocks[:len(int_results)]):
                print(f"  block {block}: {int_results[i]}")
        else:
            print(f"All same ({int_results[0]}) but doesnt match balance ({bal_v}) - investigate")
else:
    print("Could not find any WJST holder with non-zero balance.")
    print("The 600M locked in votes means most holders have their WJST locked.")
    print("We can still prove the bug by reading the source code bytecode.")
    print()
    print("Alternative proof: Decompile the on-chain bytecode and show")
    print("that getPriorVotes() function ignores the blockNumber parameter.")
