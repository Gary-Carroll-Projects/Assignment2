
"""User interface for building and running a Python image."""

import docker

from input_utils import ask_menu_choice, ask_non_empty
from services.python_builder import PythonBuilder


def python_builder_menu(client):
    builder = PythonBuilder(client)

    print("\n=== Python Image Builder ===")
    filename = ask_non_empty("Python filename in project root: ")

    version_choice = ask_menu_choice(
        "Choose Python version (1 = 2.7, 2 = 3.14): ",
        {"1", "2"}
    )
    version = "2.7" if version_choice == "1" else "3.14"

    image_name = ask_non_empty(
        "Image name (e.g. my-python-app:latest): "
    )

    try:
        exit_code = builder.build_and_run(
            filename,
            version,
            image_name
        )

        if exit_code == 0:
            print("Program completed successfully.")
        else:
            print("Program failed with a non-zero exit code.")

    except (
        docker.errors.DockerException,
        OSError,
        ValueError
    ) as error:
        print("Python image build/run failed:", error)
