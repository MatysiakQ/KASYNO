
"""User profiles, wallets, games and payments."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "user_profiles",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("display_name", sa.String(50), nullable=False),
        sa.Column("phone", sa.String(32), nullable=True),
        sa.Column("phone_verified_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("user_id"),
    )

    op.create_table(
        "wallets",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column(
            "balance_grosz",
            sa.BigInteger(),
            nullable=False,
            server_default=sa.text("0"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.CheckConstraint(
            "balance_grosz >= 0",
            name="ck_wallets_balance_non_negative",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("user_id"),
    )

    op.create_table(
        "wallet_transactions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("type", sa.String(32), nullable=False),
        sa.Column("amount_grosz", sa.BigInteger(), nullable=False),
        sa.Column("balance_after_grosz", sa.BigInteger(), nullable=False),
        sa.Column("operation_id", sa.Uuid(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.CheckConstraint(
            "type IN ("
            "'signup_bonus', 'game_stake', 'game_payout', 'deposit'"
            ")",
            name="ck_wallet_transactions_type",
        ),
        sa.CheckConstraint(
            "amount_grosz <> 0",
            name="ck_wallet_transactions_amount_non_zero",
        ),
        sa.CheckConstraint(
            "balance_after_grosz >= 0",
            name="ck_wallet_transactions_balance_non_negative",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["wallets.user_id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index(
        "ix_wallet_transactions_user_id_created_at",
        "wallet_transactions",
        ["user_id", "created_at"],
    )
    op.create_index(
        "ix_wallet_transactions_operation_id",
        "wallet_transactions",
        ["operation_id"],
    )

    op.create_table(
        "payment_transactions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("provider", sa.String(64), nullable=False),
        sa.Column("provider_transaction_id", sa.String(255), nullable=True),
        sa.Column("idempotency_key", sa.Uuid(), nullable=False),
        sa.Column("amount_grosz", sa.BigInteger(), nullable=False),
        sa.Column(
            "currency",
            sa.String(3),
            nullable=False,
            server_default=sa.text("'PLN'"),
        ),
        sa.Column(
            "status",
            sa.String(20),
            nullable=False,
            server_default=sa.text("'pending'"),
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column("paid_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "amount_grosz > 0",
            name="ck_payment_transactions_amount_positive",
        ),
        sa.CheckConstraint(
            "currency = 'PLN'",
            name="ck_payment_transactions_currency_pln",
        ),
        sa.CheckConstraint(
            "status IN ("
            "'pending', 'processing', 'succeeded', "
            "'failed', 'cancelled', 'refunded'"
            ")",
            name="ck_payment_transactions_status",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key"),
        sa.UniqueConstraint(
            "provider",
            "provider_transaction_id",
            name="uq_payment_provider_transaction",
        ),
    )

    op.create_index(
        "ix_payment_transactions_user_id_created_at",
        "payment_transactions",
        ["user_id", "created_at"],
    )

    op.create_table(
        "game_rounds",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("game", sa.String(32), nullable=False),
        sa.Column("idempotency_key", sa.Uuid(), nullable=False),
        sa.Column("stake_grosz", sa.BigInteger(), nullable=False),
        sa.Column("payout_grosz", sa.BigInteger(), nullable=False),
        sa.Column("balance_after_grosz", sa.BigInteger(), nullable=False),
        sa.Column(
            "result",
            sa.JSON().with_variant(postgresql.JSONB(), "postgresql"),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.CheckConstraint(
            "stake_grosz > 0",
            name="ck_game_rounds_stake_positive",
        ),
        sa.CheckConstraint(
            "payout_grosz >= 0",
            name="ck_game_rounds_payout_non_negative",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["wallets.user_id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "user_id",
            "idempotency_key",
            name="uq_game_rounds_user_idempotency",
        ),
    )

    op.create_index(
        "ix_game_rounds_user_id_created_at",
        "game_rounds",
        ["user_id", "created_at"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_game_rounds_user_id_created_at",
        table_name="game_rounds",
    )
    op.drop_table("game_rounds")

    op.drop_index(
        "ix_payment_transactions_user_id_created_at",
        table_name="payment_transactions",
    )
    op.drop_table("payment_transactions")

    op.drop_index(
        "ix_wallet_transactions_operation_id",
        table_name="wallet_transactions",
    )
    op.drop_index(
        "ix_wallet_transactions_user_id_created_at",
        table_name="wallet_transactions",
    )
    op.drop_table("wallet_transactions")

    op.drop_table("wallets")
    op.drop_table("user_profiles")
