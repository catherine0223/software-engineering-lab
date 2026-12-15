"""Integration tests for exceptional business workflows."""

import pytest

from sharedledger.application import Application
from sharedledger.entries import EntryInput, allocate_evenly
from sharedledger.storage import RuleError, beijing_today


@pytest.fixture
def ledger_env(tmp_path):
    """创建独立的测试数据库、用户和账本。"""

    db_path = tmp_path / "exception_test.sqlite3"
    app = Application(db_path)

    admin_id = app.accounts.register(
        "13800000001", "SamplePass1"
    )

    writer_id = app.accounts.register(
        "13800000002", "SamplePass2"
    )

    admin = app.accounts.login(
        "13800000001", "SamplePass1"
    )

    writer = app.accounts.login(
        "13800000002", "SamplePass2"
    )

    ledger = app.ledgers.create(
        admin, "异常流程测试账本"
    )

    invitation = app.ledgers.invite(
        admin, ledger, "writer"
    )

    app.ledgers.accept(writer, invitation)

    return app, admin, writer, ledger, admin_id, writer_id


def submit_entry(app, token, ledger, payer_id, other_id):
    """创建并提交测试账目。"""

    amount = 10001

    allocations = allocate_evenly(
        amount, [payer_id, other_id]
    )

    today = beijing_today()

    if hasattr(today, "isoformat"):
        today = today.isoformat()

    fields = EntryInput(
        "水电费",
        "居住",
        today,
        amount,
        "expense",
        payer_id,
        allocations,
        "异常流程测试"
    )

    return app.entries.create(
        token,
        ledger,
        fields,
        submit=True
    )


# IT02: 普通成员无权审核账目
def test_it02_writer_cannot_review(ledger_env):

    app, admin, writer, ledger, admin_id, writer_id = ledger_env

    entry_id = submit_entry(
        app, admin, ledger, admin_id, writer_id
    )

    before = app.entries.get(admin, ledger, entry_id)

    with pytest.raises(RuleError) as exc:
        app.review.decide(
            writer,
            ledger,
            entry_id,
            before["version"],
            approve=True
        )

    after = app.entries.get(admin, ledger, entry_id)

    assert after["status"] == "pending"
    assert after["version"] == before["version"]

    print("\n[PASS] IT02: Writer cannot review entries")
    print("Rejected reason:", exc.value)
    print("Entry status:", after["status"])


# IT03: 管理员不能审核本人提交的账目
def test_it03_self_review_forbidden(ledger_env):

    app, admin, writer, ledger, admin_id, writer_id = ledger_env

    entry_id = submit_entry(
        app, admin, ledger, admin_id, writer_id
    )

    before = app.entries.get(admin, ledger, entry_id)

    with pytest.raises(RuleError, match="本人提交") as exc:
        app.review.decide(
            admin,
            ledger,
            entry_id,
            before["version"],
            approve=True
        )

    after = app.entries.get(admin, ledger, entry_id)

    assert after["status"] == "pending"
    assert after["version"] == before["version"]

    print("\n[PASS] IT03: Self-review rejected")
    print("Rejected reason:", exc.value)
    print("Entry status:", after["status"])


# IT04: 使用错误版本号审核
def test_it04_incorrect_version(ledger_env):

    app, admin, writer, ledger, admin_id, writer_id = ledger_env

    entry_id = submit_entry(
        app, writer, ledger, writer_id, admin_id
    )

    before = app.entries.get(admin, ledger, entry_id)

    wrong_version = before["version"] + 1

    with pytest.raises(RuleError) as exc:
        app.review.decide(
            admin,
            ledger,
            entry_id,
            wrong_version,
            approve=True
        )

    after = app.entries.get(admin, ledger, entry_id)

    assert after["status"] == "pending"
    assert after["version"] == before["version"]
    assert app.queries.pending_review_count(admin, ledger) == 1

    print("\n[PASS] IT04: Incorrect version rejected")
    print("Rejected reason:", exc.value)
    print("Original version:", before["version"])
    print("Submitted version:", wrong_version)


# IT05: 重复审核已通过的账目
def test_it05_duplicate_review(ledger_env):

    app, admin, writer, ledger, admin_id, writer_id = ledger_env

    entry_id = submit_entry(
        app, writer, ledger, writer_id, admin_id
    )

    before = app.entries.get(admin, ledger, entry_id)

    # 第一次审核
    app.review.decide(
        admin,
        ledger,
        entry_id,
        before["version"],
        approve=True
    )

    approved = app.entries.get(admin, ledger, entry_id)

    assert approved["status"] == "approved"

    # 再次审核
    with pytest.raises(RuleError, match="已处理") as exc:
        app.review.decide(
            admin,
            ledger,
            entry_id,
            approved["version"],
            approve=True
        )

    after = app.entries.get(admin, ledger, entry_id)

    assert after["status"] == "approved"
    assert after["version"] == approved["version"]
    assert app.queries.pending_review_count(admin, ledger) == 0

    print("\n[PASS] IT05: Duplicate review rejected")
    print("Rejected reason:", exc.value)
    print("Entry status:", after["status"])