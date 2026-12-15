def allocate_evenly(amount, member_ids):
    """Split integer cents in selection order, assigning the remainder first."""
    member_ids = tuple(member_ids)
    if not member_ids or len(set(member_ids)) != len(member_ids):
        raise RuleError("请选至少一位成员，且不得重复")
    if type(amount) is not int or not 0 < amount <= MAX_CENTS:
        raise RuleError("请输入有效金额")
    base, remainder = divmod(amount, len(member_ids))
    return tuple(
        (member, base + (remainder if index == 0 else 0))
        for index, member in enumerate(member_ids)
    )
