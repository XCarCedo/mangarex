"""added comic_id field

Revision ID: 56b47045f326
Revises: 3a475c90b494
Create Date: 2026-04-15 17:39:19.623570

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '56b47045f326'
down_revision: Union[str, Sequence[str], None] = '3a475c90b494'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema using batch mode for SQLite compatibility."""
    with op.batch_alter_table('translation', schema=None) as batch_op:
        batch_op.add_column(sa.Column('comic_id', sa.Integer(), nullable=False))
        # Note: You should ideally provide a constraint name (e.g., 'fk_translation_comic_id')
        # instead of None for better maintainability.
        batch_op.create_foreign_key('fk_translation_comic_id', 'comic', ['comic_id'], ['id'])


def downgrade() -> None:
    """Downgrade schema using batch mode for SQLite compatibility."""
    with op.batch_alter_table('translation', schema=None) as batch_op:
        batch_op.drop_constraint('fk_translation_comic_id', type_='foreignkey')
        batch_op.drop_column('comic_id')
