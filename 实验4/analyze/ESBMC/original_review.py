    @user_operation
    def decide(self, token, ledger, entry_id, version, *, approve, reason=""):
        """Approve or return the exact version reviewed by another administrator."""
        actor = self.accounts.actor(token)
        reason = "" if approve else clean_text(reason, "退回原因", 400, required=True)
        with self.database.transaction(write=True) as connection:
            access(connection, actor, ledger, {"admin"}, write=True)
            row = find_entry(connection, ledger, entry_id, actor)
            if row["submitter_id"] == actor:
                raise RuleError("不能审核本人提交的记录")
            if row["status"] != "pending":
                raise RuleError("记录已撤回或已处理，请刷新")
            require_version(row, version)
            if approve:
                validate_occurred_on(row["occurred_on"])
            before = entry_snapshot(connection, row)
            status = "approved" if approve else "rejected"
            entry_reason = row["reason"] if approve and row["kind"] == "reversal" else reason
            result = connection.execute(
                """UPDATE entries SET status = ?, approved_at = ?, reason = ?,
                   version = version + 1 WHERE id = ? AND version = ? AND status = 'pending'""",
                (status, now() if approve else None, entry_reason, entry_id, version),
            )
            if result.rowcount != 1:
                raise RuleError("记录已变化，请刷新")
            save_entry_event(connection, ledger, actor, status, entry_id, before, reason)
