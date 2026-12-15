"""Integration tests for the SharedLedger business workflow."""

from sharedledger.application import Application
from sharedledger.entries import EntryInput, allocate_evenly
from sharedledger.storage import beijing_today


def test_complete_ledger_workflow(tmp_path):
    """完整的多人记账、审核及结算业务流程测试。"""

    print("\n" + "=" * 60)
    print("SharedLedger Integration Test")
    print("=" * 60)

    # Step 1: 初始化应用和临时数据库
    db_path = tmp_path / "integration_test.sqlite3"
    app = Application(db_path)

    assert db_path.exists()

    print("[PASS] Step 01: Database initialized")

    # Step 2: 注册管理员和普通成员
    admin_id = app.accounts.register(
        "13800000001", "SamplePass1"
    )

    writer_id = app.accounts.register(
        "13800000002", "SamplePass2"
    )

    assert admin_id != writer_id

    print("[PASS] Step 02: Users registered")
    print("Admin ID:", admin_id)
    print("Writer ID:", writer_id)

    # Step 3: 用户登录
    admin_token = app.accounts.login(
        "13800000001", "SamplePass1"
    )

    writer_token = app.accounts.login(
        "13800000002", "SamplePass2"
    )

    assert admin_token
    assert writer_token
    assert admin_token != writer_token

    print("[PASS] Step 03: Users logged in")

    # Step 4: 创建共享账本
    ledger_id = app.ledgers.create(
        admin_token, "集成测试账本"
    )

    assert ledger_id is not None

    print("[PASS] Step 04: Ledger created")

    # Step 5: 邀请普通成员加入账本
    invitation = app.ledgers.invite(
        admin_token, ledger_id, "writer"
    )

    joined_ledger = app.ledgers.accept(
        writer_token, invitation
    )

    assert joined_ledger == ledger_id

    print("[PASS] Step 05: Member joined ledger")

    # Step 6: 金额平均分摊
    amount = 10001

    allocations = allocate_evenly(
        amount, [writer_id, admin_id]
    )

    assert allocations == (
        (writer_id, 5001),
        (admin_id, 5000)
    )

    assert sum(
        share for _, share in allocations
    ) == amount

    print("[PASS] Step 06: Amount allocated")
    print("Total amount:", amount)
    print("Allocations:", allocations)

    # Step 7: 创建并提交账目
    today = beijing_today()
    if hasattr(today, "isoformat"):
        today = today.isoformat()

    fields = EntryInput(
        "水电费",
        "居住",
        today,
        amount,
        "expense",
        writer_id,
        allocations,
        "集成测试账目"
    )

    entry_id = app.entries.create(
        writer_token,
        ledger_id,
        fields,
        submit=True
    )

    entry = app.entries.get(
        admin_token,
        ledger_id,
        entry_id
    )

    assert entry["status"] == "pending"

    old_version = entry["version"]

    print("[PASS] Step 07: Entry submitted")
    print("Entry status:", entry["status"])
    print("Entry version:", old_version)

    # Step 8: 查询待审核账目
    pending_count = app.queries.pending_review_count(
        admin_token,
        ledger_id
    )

    assert pending_count == 1

    print("[PASS] Step 08: Pending entries queried")
    print("Pending count:", pending_count)

    # Step 9: 管理员审核通过
    app.review.decide(
        admin_token,
        ledger_id,
        entry_id,
        old_version,
        approve=True
    )

    approved_entry = app.entries.get(
        admin_token,
        ledger_id,
        entry_id
    )

    assert approved_entry["status"] == "approved"
    assert approved_entry["version"] == old_version + 1

    print("[PASS] Step 09: Entry approved")
    print("Entry status:", approved_entry["status"])
    print("Entry version:", approved_entry["version"])

    # Step 10: 再次查询待审核数量
    pending_after = app.queries.pending_review_count(
        admin_token,
        ledger_id
    )

    assert pending_after == 0

    print("[PASS] Step 10: Pending count updated")
    print("Pending count:", pending_after)

    # Step 11: 生成结算预览
    preview = app.settlements.preview(
        admin_token,
        ledger_id,
        today,
        today
    )

    assert preview.transfers == (
        (admin_id, writer_id, 5000),
    )

    print("[PASS] Step 11: Settlement preview generated")
    print("Transfers:", preview.transfers)

    # Step 12: 确认结算
    batch_id = app.settlements.confirm(
        admin_token,
        preview
    )

    assert batch_id is not None

    settled_entry = app.entries.get(
        admin_token,
        ledger_id,
        entry_id
    )

    assert settled_entry["batch_id"] == batch_id

    print("[PASS] Step 12: Settlement confirmed")
    print("Batch ID:", batch_id)

    # Step 13: 验证重复确认的幂等性
    repeated_batch_id = app.settlements.confirm(
        admin_token,
        preview
    )

    assert repeated_batch_id == batch_id

    print("[PASS] Step 13: Duplicate confirmation checked")

    print("=" * 60)
    print("ALL INTEGRATION CHECKS PASSED")
    print("Integrated modules: 7")
    print("Workflow steps: 13")
    print("=" * 60)