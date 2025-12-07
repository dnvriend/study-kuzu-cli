"""Tests for study_kuzu_cli.utils module.

Validates utility functions with simple assertions.

This module provides:
- Tests for utility functions

Key Components:
- test_get_greeting: Verify greeting function output

Dependencies:
- pytest: Test framework

Related Modules:
- study_kuzu_cli.utils: Module under test

Example:
    >>> pytest tests/test_utils.py -v

Note:
    This code was generated with assistance from AI coding tools
    and has been reviewed and tested by a human.
"""

from study_kuzu_cli.utils import get_greeting


def test_get_greeting() -> None:
    """Test that get_greeting returns 'Hello World'.

    Verifies return value and type.

    Calls:
        get_greeting: Function under test
    """
    result = get_greeting()
    assert result == "Hello World"
    assert isinstance(result, str)
