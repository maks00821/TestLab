"""create test_runs and test_run_results tables

Revision ID: 0004
Revises: 0003

Create Date: 2026-08-13
"""

from alembic import op
import sqlalchemy as sa


revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "test_runs",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("project_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_by", sa.Integer(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(
            ["project_id"],
            ["projects.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["created_by"],
            ["users.id"],
            ondelete="RESTRICT",
        ),
        sa.CheckConstraint(
            "status IN ('CREATED', 'RUNNING', 'COMPLETED', 'FAILED', 'CANCELLED')",
            name="ck_test_runs_status",
        ),
    )

    op.create_index(
        op.f("ix_test_runs_project_id"),
        "test_runs",
        ["project_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_test_runs_created_by"),
        "test_runs",
        ["created_by"],
        unique=False,
    )

    op.create_table(
        "test_run_results",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("test_run_id", sa.Integer(), nullable=False),
        sa.Column("test_case_id", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("actual_result", sa.Text(), nullable=True),
        sa.Column("comment", sa.Text(), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(
            ["test_run_id"],
            ["test_runs.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["test_case_id"],
            ["test_cases.id"],
            ondelete="CASCADE",
        ),
        sa.UniqueConstraint(
            "test_run_id",
            "test_case_id",
            name="uq_test_run_results_run_case",
        ),
        sa.CheckConstraint(
            "status IN ('PASSED', 'FAILED', 'BLOCKED', 'SKIPPED', 'NOT_RUN')",
            name="ck_test_run_results_status",
        ),
    )

    op.create_index(
        op.f("ix_test_run_results_test_run_id"),
        "test_run_results",
        ["test_run_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_test_run_results_test_case_id"),
        "test_run_results",
        ["test_case_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_test_run_results_test_case_id"), table_name="test_run_results")
    op.drop_index(op.f("ix_test_run_results_test_run_id"), table_name="test_run_results")
    op.drop_table("test_run_results")

    op.drop_index(op.f("ix_test_runs_created_by"), table_name="test_runs")
    op.drop_index(op.f("ix_test_runs_project_id"), table_name="test_runs")
    op.drop_table("test_runs")