"""Create slots."""
from alembic import op
import sqlalchemy as sa

revision = '0001_slots'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'slots',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('title', sa.String(100), nullable=False),
    )


def downgrade():
    op.drop_table('slots')
