"""Initial schema with all tables

Revision ID: 001
Revises: None
Create Date: 2024-01-01

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
from pgvector.sqlalchemy import Vector

revision: str = '001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Enable pgvector extension
    op.execute('CREATE EXTENSION IF NOT EXISTS vector')

    # Create books table
    op.create_table(
        'books',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('title', sa.String(500), nullable=False),
        sa.Column('author', sa.String(500)),
        sa.Column('file_path', sa.String(1000), nullable=False),
        sa.Column('file_type', sa.String(10), nullable=False),
        sa.Column('total_pages', sa.Integer),
        sa.Column('processing_status', sa.String(50), default='pending'),
        sa.Column('created_at', sa.DateTime, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime, server_default=sa.func.now()),
    )

    # Create book_chunks table
    op.create_table(
        'book_chunks',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('book_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('books.id', ondelete='CASCADE'), nullable=False),
        sa.Column('content', sa.Text, nullable=False),
        sa.Column('chapter_title', sa.String(500)),
        sa.Column('page_number', sa.Integer),
        sa.Column('chunk_index', sa.Integer, nullable=False),
        sa.Column('raptor_level', sa.Integer, default=0),
        sa.Column('parent_chunk_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('book_chunks.id')),
        sa.Column('embedding', Vector(384)),  # all-MiniLM-L6-v2 dimension
        sa.Column('created_at', sa.DateTime, server_default=sa.func.now()),
    )

    # Create index for vector similarity search
    op.execute(
        'CREATE INDEX book_chunks_embedding_idx ON book_chunks '
        'USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100)'
    )

    # Create intellectual_frameworks table
    op.create_table(
        'intellectual_frameworks',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('book_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('books.id', ondelete='CASCADE'), unique=True, nullable=False),
        sa.Column('central_thesis', postgresql.JSONB, nullable=False),
        sa.Column('key_arguments', postgresql.JSONB, nullable=False),
        sa.Column('heuristics', postgresql.JSONB),
        sa.Column('philosophical_positions', postgresql.JSONB),
        sa.Column('worldview_assumptions', postgresql.JSONB),
        sa.Column('unique_contributions', postgresql.JSONB),
        sa.Column('tensions_contradictions', postgresql.JSONB),
        sa.Column('intellectual_lineage', postgresql.JSONB),
        sa.Column('strongest_counterarguments', postgresql.JSONB),
        sa.Column('key_vocabulary', postgresql.JSONB),
        sa.Column('created_at', sa.DateTime, server_default=sa.func.now()),
    )

    # Create conversations table
    op.create_table(
        'conversations',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('book_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('books.id', ondelete='CASCADE'), nullable=False),
        sa.Column('title', sa.String(500)),
        sa.Column('active_branch_id', postgresql.UUID(as_uuid=True)),
        sa.Column('created_at', sa.DateTime, server_default=sa.func.now()),
    )

    # Create branches table
    op.create_table(
        'branches',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('conversation_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('conversations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('parent_branch_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('branches.id')),
        sa.Column('branch_point_message_id', postgresql.UUID(as_uuid=True)),
        sa.Column('name', sa.String(200)),
        sa.Column('created_at', sa.DateTime, server_default=sa.func.now()),
    )

    # Create messages table
    op.create_table(
        'messages',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('conversation_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('conversations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('branch_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('branches.id', ondelete='CASCADE'), nullable=False),
        sa.Column('role', sa.String(20), nullable=False),
        sa.Column('content', sa.Text, nullable=False),
        sa.Column('retrieved_chunks', postgresql.JSONB),
        sa.Column('framework_context_used', postgresql.JSONB),
        sa.Column('created_at', sa.DateTime, server_default=sa.func.now()),
    )

    # Note: branch_point_message_id is stored as plain UUID without FK
    # to avoid circular reference issues between branches and messages


def downgrade() -> None:
    op.drop_table('messages')
    op.drop_table('branches')
    op.drop_table('conversations')
    op.drop_table('intellectual_frameworks')
    op.execute('DROP INDEX IF EXISTS book_chunks_embedding_idx')
    op.drop_table('book_chunks')
    op.drop_table('books')
    op.execute('DROP EXTENSION IF EXISTS vector')
