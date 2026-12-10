"""Wallets, append-only ledger and settled game rounds."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def wallet_fk() -> sa.ForeignKey:
    return sa.ForeignKey("wallets.user_id", ondelete="CASCADE")


def upgrade() -> None:
    op.create_table(
        "wallets",
        sa.Column(
            "user_id", sa.Uuid(), sa.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
        ),
        sa.Column("balance_grosz", sa.BigInteger(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("balance_grosz >= 0", name="ck_wallets_balance_non_negative"),
    )
    op.create_table(
        "wallet_transactions",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("user_id", sa.Uuid(), wallet_fk(), nullable=False),
        sa.Column("type", sa.String(32), nullable=False),
        sa.Column("amount_grosz", sa.BigInteger(), nullable=False),
        sa.Column("balance_after_grosz", sa.BigInteger(), nullable=False),
        sa.Column("operation_id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "type IN ('signup_bonus', 'game_stake', 'game_payout')",
            name="ck_wallet_transactions_type",
        ),
        sa.CheckConstraint("amount_grosz <> 0", name="ck_wallet_transactions_amount_non_zero"),
        sa.CheckConstraint(
            "balance_after_grosz >= 0", name="ck_wallet_transactions_balance_non_negative"
        ),
    )
    op.create_index("ix_wallet_transactions_operation_id", "wallet_transactions", ["operation_id"])
    op.create_index(
        "ix_wallet_transactions_user_id_created_at",
        "wallet_transactions",
        ["user_id", "created_at"],
    )
    op.create_table(
        "game_rounds",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("user_id", sa.Uuid(), wallet_fk(), nullable=False),
        sa.Column("game", sa.String(32), nullable=False),
        sa.Column("idempotency_key", sa.Uuid(), nullable=False),
        sa.Column("stake_grosz", sa.BigInteger(), nullable=False),
        sa.Column("payout_grosz", sa.BigInteger(), nullable=False),
        sa.Column("balance_after_grosz", sa.BigInteger(), nullable=False),
        sa.Column(
            "result",
            sa.JSON().with_variant(postgresql.JSONB(astext_type=sa.Text()), "postgresql"),
            nullable=False,
        ),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("user_id", "idempotency_key", name="uq_game_rounds_user_idempotency"),
        sa.CheckConstraint("stake_grosz > 0", name="ck_game_rounds_stake_positive"),
        sa.CheckConstraint("payout_grosz >= 0", name="ck_game_rounds_payout_non_negative"),
    )
    op.create_index("ix_game_rounds_user_id_created_at", "game_rounds", ["user_id", "created_at"])
    # Accounts created before this migration get an empty wallet.
    op.execute(
        "INSERT INTO wallets (user_id, balance_grosz, updated_at) SELECT id, 0, now() FROM users"
    )


def downgrade() -> None:
    op.drop_table("game_rounds")
    op.drop_table("wallet_transactions")
    op.drop_table("wallets")
