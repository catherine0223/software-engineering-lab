def calculate_balances(items):
    """Compute member receivables and payables from selected entries."""
    balances = defaultdict(int)
    for item in items:
        entry = item["snapshot"]
        direction = -1 if entry["kind"] == "reversal" else 1
        if entry["entry_type"] == "income":
            direction *= -1
        balances[entry["fund_holder_id"]] += direction * entry["amount_cent"]
        for allocation in entry["allocations"]:
            balances[allocation["member_user_id"]] -= direction * allocation["amount_cent"]
    if sum(balances.values()) != 0:
        raise RuleError("结算明细金额不平衡")
    return tuple(sorted(balances.items()))
