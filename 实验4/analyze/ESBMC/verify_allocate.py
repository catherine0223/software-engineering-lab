# Formal verification of allocate_evenly()
# Source: sharedledger/entries.py
# Monetary unit: cent

amount: int = __VERIFIER_nondet_int()
member_count: int = __VERIFIER_nondet_int()

# Input constraints
if 1 <= amount <= 100000:
    if 1 <= member_count <= 10:

        # P1: Division safety
        assert member_count > 0

        # Original allocation algorithm
        base: int = amount // member_count
        remainder: int = amount % member_count

        total: int = 0
        index: int = 0

        while index < member_count:

            # Assign remainder to the first member
            if index == 0:
                share: int = base + remainder
            else:
                share = base

            # P2: Non-negative allocation
            assert share >= 0

            # P3: Correct remainder distribution
            if index == 0:
                assert share == base + remainder
            else:
                assert share == base

            total = total + share
            index = index + 1

        # P4: Conservation of money
        assert total == amount

        # P5: Valid remainder
        assert remainder >= 0
        assert remainder < member_count
