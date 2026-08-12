"""create bugs table

Revision ID: 0005
Revises: 0004

Create Date: 2026-08-13
"""

from alembic import op
import sqlalchemy as sa


revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "bugs",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("project_id", sa.Integer(), nullable=False),
        sa.Column("test_case_id", sa.Integer(), nullable=True),
        sa.Column("test_run_id", sa.Integer(), nullable=True),
        sa.Column("reporter_id", sa.Integer(), nullable=False),
        sa.Column("assignee_id", sa.Integer(), nullable=True),
        sa.Column("priority", sa.String(length=20), nullable=False),
        sa.Column("severity", sa.String(length=20), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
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
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["test_case_id"], ["test_cases.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["test_run_id"], ["test_runs.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["reporter_id"], ["users.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["assignee_id"], ["users.id"], ondelete="SET NULL"),
        sa.CheckConstraint(
            "priority IN ('LOW', 'MEDIUM', 'HIGH', 'CRITICAL')", name="ck_bugs_priority"
        ),
        sa.CheckConstraint(
            "severity IN ('TRIVIAL', 'MINOR', 'MAJOR', 'CRITICAL')", name="ck_bugs_severity"
        ),
        sa.CheckConstraint(
            "status IN ('OPEN', 'IN_PROGRESS', 'RESOLVED', 'CLOSED', 'REOPENED')",
            name="ck_bugs_status",
        ),
    )

    op.create_index(op.f("ix_bugs_project_id"), "bugs", ["project_id"], unique=False)
    op.create_index(op.f("ix_bugs_test_case_id"), "bugs", ["test_case_id"], unique=False)
    op.create_index(op.f("ix_bugs_test_run_id"), "bugs", ["test_run_id"], unique=False)
    op.create_index(op.f("ix_bugs_reporter_id"), "bugs", ["reporter_id"], unique=False)
    op.create_index(op.f("ix_bugs_assignee_id"), "bugs", ["assignee_id"], unique=False)
    op.create_index(op.f("ix_bugs_status"), "bugs", ["status"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_bugs_status"), table_name="bugs")
    op.drop_index(op.f("ix_bugs_assignee_id"), table_name="bugs")
    op.drop_index(op.f("ix_bugs_reporter_id"), table_name="bugs")
    op.drop_index(op.f("ix_bugs_test_run_id"), table_name="bugs")
    op.drop_index(op.f("ix_bugs_test_case_id"), table_name="bugs")
    op.drop_index(op.f("ix_bugs_project_id"), table_name="bugs")
    op.drop_table("bugs")