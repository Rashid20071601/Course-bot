from .start_handler import router as start_router
from .form_handler import router as form_router
from .admin_handler import router as admin_router
from .gift_handler import router as gift_router

__all__ = ['start_router', 'form_router', 'admin_router', 'gift_router']