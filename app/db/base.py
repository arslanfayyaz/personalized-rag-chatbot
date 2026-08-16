# Import all models here so Alembic's autogenerate can discover them
# through Base.metadata.
from app.db.base_class import Base  # noqa: F401
from app.models.document import Document, DocumentChunk  # noqa: F401
from app.models.conversation import Conversation, Message  # noqa: F401
