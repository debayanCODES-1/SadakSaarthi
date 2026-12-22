"""Create canonical signal and simulated-event tables."""

from alembic import op
import sqlalchemy as sa

revision = "0001_signal_event"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "signal_readings",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("vehicle_id", sa.String(length=36), nullable=False),
        sa.Column("gateway_id", sa.String(length=128), nullable=False),
        sa.Column("boot_id", sa.Integer(), nullable=False),
        sa.Column("seq", sa.Integer(), nullable=False),
        sa.Column("ts_utc", sa.DateTime(timezone=True), nullable=False),
        sa.Column("signal", sa.String(length=160), nullable=False),
        sa.Column("value", sa.JSON(), nullable=True),
        sa.Column("unit", sa.String(length=32), nullable=False),
        sa.Column("source", sa.String(length=32), nullable=False),
        sa.Column("quality", sa.String(length=16), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.UniqueConstraint("gateway_id", "boot_id", "seq", name="uq_signal_sequence"),
    )
    op.create_index("ix_signal_readings_vehicle_id", "signal_readings", ["vehicle_id"])
    op.create_index("ix_signal_readings_ts_utc", "signal_readings", ["ts_utc"])
    op.create_index("ix_signal_readings_signal", "signal_readings", ["signal"])
    op.create_table(
        "simulated_events",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("event_type", sa.String(length=32), nullable=False),
        sa.Column("severity", sa.String(length=16), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
    )


def downgrade():
    op.drop_table("simulated_events")
    op.drop_index("ix_signal_readings_signal", table_name="signal_readings")
    op.drop_index("ix_signal_readings_ts_utc", table_name="signal_readings")
    op.drop_index("ix_signal_readings_vehicle_id", table_name="signal_readings")
    op.drop_table("signal_readings")
