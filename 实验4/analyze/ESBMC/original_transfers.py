def calculate_transfers(balances):
    """Generate transfers between members with opposite net balances."""
    payers = [[member, -amount] for member, amount in balances if amount < 0]
    payees = [[member, amount] for member, amount in balances if amount > 0]
    payer_index = payee_index = 0
    transfers = []
    while payer_index < len(payers) and payee_index < len(payees):
        payer, debt = payers[payer_index]
        payee, credit = payees[payee_index]
        amount = min(debt, credit)
        transfers.append((payer, payee, amount))
        payers[payer_index][1] -= amount
        payees[payee_index][1] -= amount
        if debt == amount:
            payer_index += 1
        if credit == amount:
            payee_index += 1
    return tuple(transfers)

