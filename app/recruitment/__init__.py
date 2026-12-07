"""Recruitment intelligence: dynamic search, company discovery and reporting.

The modules here never hardcode an employer list. Companies are discovered
from real job URLs and official careers pages, and roles are expanded from
the requested title plus the candidate's own preference families.
"""

from app.recruitment.query import (  # noqa: F401
    RolePlan,
    SearchRequest,
    expand_role,
    parse_search_request,
)

__all__ = ["RolePlan", "SearchRequest", "expand_role", "parse_search_request"]
