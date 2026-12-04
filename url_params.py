"""Utility to parse URL query parameters.

Provides :func:`parse_query_params` which extracts the query component of a URL
and returns a mapping from parameter names to a list of values.  It uses the
standard library :mod:`urllib.parse` and raises :class:`ValueError` for non‑string
inputs.
"""

from __future__ import annotations

import urllib.parse
from typing import Dict, List


def parse_query_params(url: str) -> Dict[str, List[str]]:
    """Parse the query part of *url* into a ``dict`` of ``list`` values.

    Parameters
    ----------
    url:
        The URL string to parse.  Must be a ``str``; otherwise a ``ValueError``
        is raised.

    Returns
    -------
    dict[str, list[str]]
        Mapping of query parameter names to a list of their values.  An empty
        query yields an empty ``dict``.
    """
    if not isinstance(url, str):
        raise ValueError("url must be a string")

    # Extract the query component; ``urlparse`` works with full URLs as well as
    # plain query strings.
    parsed = urllib.parse.urlparse(url)
    query = parsed.query if parsed.query else url if "=" in url else ""
    # ``parse_qs`` returns ``dict[str, list[str]]`` with percent‑decoding applied.
    return urllib.parse.parse_qs(query, keep_blank_values=True)
