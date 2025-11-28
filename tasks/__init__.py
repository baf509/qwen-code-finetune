"""
Task modules for different fine-tuning objectives.

Each task defines specific prompt formatting, validation, and evaluation logic.
"""

from .base_task import BaseTask
from .atlas_search_index_task import AtlasSearchIndexTask
from .atlas_search_query_task import AtlasSearchQueryTask
from .mql_query_task import MQLQueryTask

__all__ = [
    'BaseTask',
    'AtlasSearchIndexTask',
    'AtlasSearchQueryTask',
    'MQLQueryTask'
]
