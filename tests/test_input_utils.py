
"""Tests for input validation and port parsing."""

import pytest

from input_utils import parse_port_mappings, validate_image_tag


def test_parse_multiple_port_mappings():
    result = parse_port_mappings("8080:80, 8443:443")

    assert result == {
        "80/tcp": 8080,
        "443/tcp": 8443,
    }


def test_empty_port_mappings_returns_empty_dictionary():
    assert parse_port_mappings("") == {}


def test_invalid_port_mapping_is_rejected():
    with pytest.raises(ValueError):
        parse_port_mappings("not-a-port")


def test_port_outside_valid_range_is_rejected():
    with pytest.raises(ValueError):
        parse_port_mappings("70000:80")


def test_duplicate_container_port_is_rejected():
    with pytest.raises(ValueError):
        parse_port_mappings("8080:80, 8081:80")


def test_valid_image_name_is_returned():
    assert validate_image_tag("my-app:latest") == "my-app:latest"


def test_invalid_uppercase_image_name_is_rejected():
    with pytest.raises(ValueError):
        validate_image_tag("My-App:latest")
