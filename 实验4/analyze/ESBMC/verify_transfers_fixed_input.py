# Formal verification of calculate_transfers()
# Source: settlement.py, lines 74-92
# Monetary unit: cent

debt_a: int = 28672
debt_b: int = 21492
credit_c: int = 16384

# Input constraints
if 1 <= debt_a <= 100000:
    if 1 <= debt_b <= 100000:

        initial_total: int = debt_a + debt_b

        if 1 <= credit_c < initial_total:

            credit_d: int = initial_total - credit_c

            payer_index: int = 0
            payee_index: int = 0

            total_transferred: int = 0
            transfer_count: int = 0

            debt: int = 0
            credit: int = 0
            amount: int = 0

            while payer_index < 2 and payee_index < 2:

                # Select current payer
                if payer_index == 0:
                    debt = debt_a
                else:
                    debt = debt_b

                # Select current payee
                if payee_index == 0:
                    credit = credit_c
                else:
                    credit = credit_d

                # Equivalent to min(debt, credit)
                if debt < credit:
                    amount = debt
                else:
                    amount = credit

                # P1: Positive transfer
                assert amount > 0

                # P2: No overpayment
                assert amount <= debt
                assert amount <= credit

                # Update payer
                if payer_index == 0:
                    debt_a = debt_a - amount
                else:
                    debt_b = debt_b - amount

                # Update payee
                if payee_index == 0:
                    credit_c = credit_c - amount
                else:
                    credit_d = credit_d - amount

                # Record transfer
                total_transferred += amount
                transfer_count += 1

                # P3: Non-negative balances
                assert debt_a >= 0
                assert debt_b >= 0
                assert credit_c >= 0
                assert credit_d >= 0

                # Original index update logic
                if debt == amount:
                    payer_index += 1

                if credit == amount:
                    payee_index += 1

                # P6: Maximum transfer count
                assert transfer_count <= 3

            # P4: Conservation of money
            assert total_transferred == initial_total

            # P5: All balances cleared
            assert debt_a == 0
            assert debt_b == 0
            assert credit_c == 0
            assert credit_d == 0

print("Initial total:", initial_total)
print("Total transferred:", total_transferred)
print("Transfer count:", transfer_count)
print("Remaining debts:", debt_a, debt_b)
print("Remaining credits:", credit_c, credit_d)
print("ALL ASSERTIONS PASSED")
