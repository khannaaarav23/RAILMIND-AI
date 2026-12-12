"""Keep only viewer and admin account roles."""

import sqlalchemy as sa
from alembic import op

revision = "0005_two_account_roles"
down_revision = "0004_national_catalog"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Previous editor accounts lose the extra role and become viewers. Admins
    # can promote trusted accounts explicitly after the migration.
    op.execute(sa.text("UPDATE users SET role = 'viewer' WHERE role = 'editor'"))
    op.drop_constraint("ck_users_role", "users", type_="check")
    op.create_check_constraint(
        "ck_users_role", "users", "role IN ('viewer', 'admin')"
    )


def downgrade() -> None:
    op.drop_constraint("ck_users_role", "users", type_="check")
    op.create_check_constraint(
        "ck_users_role", "users", "role IN ('viewer', 'editor', 'admin')"
    )
