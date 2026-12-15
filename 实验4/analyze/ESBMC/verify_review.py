# Formal verification of Review.decide()
# Source: review.py, lines 22-47

# Non-deterministic inputs
is_admin: int = __VERIFIER_nondet_int()
is_submitter: int = __VERIFIER_nondet_int()
status: int = __VERIFIER_nondet_int()
approve: int = __VERIFIER_nondet_int()
date_valid: int = __VERIFIER_nondet_int()
reason_valid: int = __VERIFIER_nondet_int()
version: int = __VERIFIER_nondet_int()
request_version: int = __VERIFIER_nondet_int()

# Status:
# 0 = draft
# 1 = pending
# 2 = approved
# 3 = rejected
# 4 = withdrawn
# 5 = voided

# Input constraints
valid_input: bool = (
    0 <= is_admin <= 1 and
    0 <= is_submitter <= 1 and
    0 <= status <= 5 and
    0 <= approve <= 1 and
    0 <= date_valid <= 1 and
    0 <= reason_valid <= 1 and
    1 <= version <= 100 and
    1 <= request_version <= 100
)

if valid_input:

    old_status: int = status
    old_version: int = version
    success: bool = False

    # Original review decision logic
    if approve == 0 and reason_valid == 0:
        success = False

    elif is_admin == 0:
        success = False

    elif is_submitter == 1:
        success = False

    elif status != 1:
        success = False

    elif version != request_version:
        success = False

    elif approve == 1 and date_valid == 0:
        success = False

    else:
        if approve == 1:
            status = 2
        else:
            status = 3

        version = version + 1
        success = True

    # P1: Administrator permission
    if is_admin == 0:
        assert not success

    # P2: No self-review
    if is_submitter == 1:
        assert not success

    # P3: Only pending entries can be reviewed
    if old_status != 1:
        assert not success

    # P4: Version consistency
    if old_version != request_version:
        assert not success

    # P5: Input validity
    if approve == 1 and date_valid == 0:
        assert not success

    if approve == 0 and reason_valid == 0:
        assert not success

    # P6: Correct state transition
    if is_admin == 1 and is_submitter == 0:
        if old_status == 1 and old_version == request_version:

            if approve == 1 and date_valid == 1:
                assert success
                assert status == 2

            if approve == 0 and reason_valid == 1:
                assert success
                assert status == 3

    # P7: Version update and state preservation
    if success:
        assert version == old_version + 1
    else:
        assert version == old_version
        assert status == old_status
