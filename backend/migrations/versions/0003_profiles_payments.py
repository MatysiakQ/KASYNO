"""User profiles, payment register, deposit ledger type, session timestamps.

Schema designed by Kacper on the backend/database branch (issue #26), moved here as
a migration on top of 0002 so existing databases keep their data.
"""

import sqlalchemy as sa
from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None

OLD_TYPES = "type IN ('signup_bonus', 'game_stake', 'game_payout')"
NEW_TYPES = "type IN ('signup_bonus', 'game_stake', 'game_payout', 'deposit')"


def upgrade() -> None:
    op.create_table(
        "user_profiles",
        sa.Column(
            "user_id", sa.Uuid(), sa.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
        ),
        sa.Column("display_name", sa.String(50), nullable=False),
        sa.Column("phone", sa.String(32), nullable=True),
        sa.Column("phone_verified_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_table(
        "payment_transactions",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column(
            "user_id", sa.Uuid(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False
        ),
        sa.Column("provider", sa.String(64), nullable=False),
        sa.Column("provider_transaction_id", sa.String(255), nullable=True),
        sa.Column("idempotency_key", sa.Uuid(), nullable=False, unique=True),
        sa.Column("amount_grosz", sa.BigInteger(), nullable=False),
        sa.Column("currency", sa.String(3), nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("paid_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint("amount_grosz > 0", name="ck_payment_transactions_amount_positive"),
        sa.CheckConstraint("currency = 'PLN'", name="ck_payment_transactions_currency_pln"),
        sa.CheckConstraint(
            "status IN ('pending', 'processing', 'succeeded', 'failed', 'cancelled', 'refunded')",
            name="ck_payment_transactions_status",
        ),
        sa.UniqueConstraint(
            "provider", "provider_transaction_id", name="uq_payment_provider_transaction"
        ),
    )
    op.create_index(
        "ix_payment_transactions_user_id_created_at",
        "payment_transactions",
        ["user_id", "created_at"],
    )

    # Existing sessions get "now" as their creation time.
    op.add_column(
        "login_sessions",
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
    )
    op.alter_column("login_sessions", "created_at", server_default=None)
    op.add_column(
        "login_sessions", sa.Column("last_used_at", sa.DateTime(timezone=True), nullable=True)
    )

    op.drop_constraint("ck_wallet_transactions_type", "wallet_transactions", type_="check")
    op.create_check_constraint("ck_wallet_transactions_type", "wallet_transactions", NEW_TYPES)


def downgrade() -> None:
    op.execute("DELETE FROM wallet_transactions WHERE type = 'deposit'")
    op.drop_constraint("ck_wallet_transactions_type", "wallet_transactions", type_="check")
    op.create_check_constraint("ck_wallet_transactions_type", "wallet_transactions", OLD_TYPES)
    op.drop_column("login_sessions", "last_used_at")
    op.drop_column("login_sessions", "created_at")
    op.drop_table("payment_transactions")
    op.drop_table("user_profiles")
