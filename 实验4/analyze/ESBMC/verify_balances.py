# Formal verification of calculate_balances()
# Source: settlement.py, lines 58-71
# Monetary unit: cent

amount: int = __VERIFIER_nondet_int()
share_a: int = __VERIFIER_nondet_int()
share_b: int = __VERIFIER_nondet_int()

is_income: int = __VERIFIER_nondet_int()
is_reversal: int = __VERIFIER_nondet_int()

# Valid input constraints
if 1 <= amount <= 100000:
    if 0 <= share_a <= amount:
        if 0 <= share_b <= amount - share_a:
            if 0 <= is_income <= 1:
                if 0 <= is_reversal <= 1:

                    share_c: int = amount - share_a - share_b

                    # Original direction calculation
                    direction: int = 1

                    if is_reversal == 1:
                        direction = -1

                    if is_income == 1:
                        direction = direction * -1

                    # Initialize member balances
                    balance_a: int = 0
                    balance_b: int = 0
                    balance_c: int = 0

                    # Equivalent balance calculation
                    if direction == 1:
                        balance_a = balance_a + amount
                        balance_a = balance_a - share_a
                        balance_b = balance_b - share_b
                        balance_c = balance_c - share_c
                    else:
                        balance_a = balance_a - amount
                        balance_a = balance_a + share_a
                        balance_b = balance_b + share_b
                        balance_c = balance_c + share_c

                    # P1: Balance conservation
                    total: int = balance_a + balance_b + balance_c
                    assert total == 0

                    # P2 and P3: Direction correctness
                    if is_income == is_reversal:
                        assert balance_a == share_b + share_c
                        assert balance_b == -share_b
                        assert balance_c == -share_c
                    else:
                        assert balance_a == -(share_b + share_c)
                        assert balance_b == share_b
                        assert balance_c == share_c

                    # P4: Balance range
                    assert -amount <= balance_a <= amount
                    assert -amount <= balance_b <= amount
                    assert -amount <= balance_c <= amount
