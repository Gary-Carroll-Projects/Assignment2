
"""Reusable helpers for validating console input."""

import re


def ask_non_empty(prompt):
    """Return user input after rejecting blank values."""

    while True:
        value = input(prompt).strip()

        if value:
            return value

        print("Input cannot be empty. Try again.")


def ask_menu_choice(prompt, valid_choices):
    """Return a choice that exists in the supplied set."""

    while True:
        choice = input(prompt).strip()

        if choice in valid_choices:
            return choice

        print("Invalid choice. Choose one of:", ", ".join(valid_choices))


def select_item(items, description):
    """
    Return a selected object from a list, or None to cancel.

    The returned value is the original object, not its display name.
    """

    if not items:
        print(f"No {description} available.")
        return None

    for index, item in enumerate(items, start=1):
        # Docker objects normally have a name and short_id.
        name = getattr(item, "name", str(item))
        short_id = getattr(item, "short_id", "")
        status = getattr(item, "status", "")

        print(f"{index}. {name} {short_id} {status}".strip())

    print("0. Cancel")

    while True:
        choice = input("Select a number: ").strip()

        if choice == "0":
            return None

        try:
            index = int(choice)
        except ValueError:
            print("Enter a number.")
            continue

        if 1 <= index <= len(items):
            return items[index - 1]

        print("Selection is outside the available range.")


def parse_port_mappings(text):
    """
    Convert host:container pairs into Docker SDK port bindings.

    Example input: 8080:80, 8443:443
    Example output: {"80/tcp": 8080, "443/tcp": 8443}
    """

    ports = {}

    if not text.strip():
        return ports

    for entry in text.split(","):
        parts = entry.strip().split(":")

        if len(parts) != 2:
            raise ValueError(
                f"Invalid mapping '{entry}'. Use host:container."
            )

        host_text, container_text = parts

        if not host_text.isdigit() or not container_text.isdigit():
            raise ValueError("Port numbers must be integers.")

        host_port = int(host_text)
        container_port = int(container_text)

        if not 1 <= host_port <= 65535:
            raise ValueError("Host ports must be between 1 and 65535.")

        if not 1 <= container_port <= 65535:
            raise ValueError(
                "Container ports must be between 1 and 65535."
            )

        container_key = f"{container_port}/tcp"

        if container_key in ports:
            raise ValueError(
                f"Container port {container_port} was specified twice."
            )

        ports[container_key] = host_port

    return ports


def validate_image_tag(image_name):
    """Check a simple Docker image name and optional tag."""

    pattern = (
        r"[a-z0-9]+(?:[._/-][a-z0-9]+)*"
        r"(?::[a-zA-Z0-9_][a-zA-Z0-9_.-]{0,127})?"
    )

    if not re.fullmatch(pattern, image_name):
        raise ValueError(
            "Use a valid lowercase image name, such as my-app:latest."
        )

    return image_name
