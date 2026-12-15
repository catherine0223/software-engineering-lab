"""Unit tests for the amount allocation function."""

import pytest

from sharedledger.entries import allocate_evenly
from sharedledger.storage import RuleError, MAX_CENTS


# TC01: 正常整除
def test_tc01_exact_division():
    result = allocate_evenly(9000, [1, 2, 3])

    assert result == (
        (1, 3000),
        (2, 3000),
        (3, 3000)
    )


# TC02: 余数为1
def test_tc02_remainder_one():
    result = allocate_evenly(10000, [1, 2, 3])

    assert result == (
        (1, 3334),
        (2, 3333),
        (3, 3333)
    )

    assert sum(share for _, share in result) == 10000


# TC03: 余数大于1
def test_tc03_multiple_remainder():
    result = allocate_evenly(101, [1, 2, 3])

    assert result == (
        (1, 35),
        (2, 33),
        (3, 33)
    )


# TC04: 单人分摊
def test_tc04_single_member():
    result = allocate_evenly(5000, [1])

    assert result == ((1, 5000),)


# TC05: 最小合法金额
def test_tc05_minimum_amount():
    result = allocate_evenly(1, [1, 2, 3])

    assert result == (
        (1, 1),
        (2, 0),
        (3, 0)
    )


# TC06: 金额小于成员数量
def test_tc06_amount_less_than_members():
    result = allocate_evenly(2, [1, 2, 3, 4])

    assert result == (
        (1, 2),
        (2, 0),
        (3, 0),
        (4, 0)
    )


# TC07: 最大合法金额
def test_tc07_maximum_amount():
    result = allocate_evenly(MAX_CENTS, [1, 2])

    assert result == (
        (1, 50000000),
        (2, 49999999)
    )

    assert sum(share for _, share in result) == MAX_CENTS


# TC08: 超过最大合法金额
def test_tc08_exceed_maximum():
    with pytest.raises(RuleError, match="请输入有效金额"):
        allocate_evenly(MAX_CENTS + 1, [1, 2])


# TC09: 零金额
def test_tc09_zero_amount():
    with pytest.raises(RuleError, match="请输入有效金额"):
        allocate_evenly(0, [1, 2])


# TC10: 负数金额
def test_tc10_negative_amount():
    with pytest.raises(RuleError, match="请输入有效金额"):
        allocate_evenly(-100, [1, 2])


# TC11: 浮点数金额
def test_tc11_float_amount():
    with pytest.raises(RuleError, match="请输入有效金额"):
        allocate_evenly(10.5, [1, 2])


# TC12: 字符串金额
def test_tc12_string_amount():
    with pytest.raises(RuleError, match="请输入有效金额"):
        allocate_evenly("100", [1, 2])


# TC13: 空成员列表
def test_tc13_empty_members():
    with pytest.raises(RuleError, match="请选至少一位成员"):
        allocate_evenly(100, [])


# TC14: 重复成员
def test_tc14_duplicate_members():
    with pytest.raises(RuleError, match="不得重复"):
        allocate_evenly(100, [1, 1, 2])


# TC15: 布尔值金额
def test_tc15_boolean_amount():
    with pytest.raises(RuleError, match="请输入有效金额"):
        allocate_evenly(True, [1, 2])