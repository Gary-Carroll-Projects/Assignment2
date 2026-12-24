
"""Build and run Docker images for user-supplied Python programs."""

import shutil
from pathlib import Path

import docker

from config import BUILD_DIRECTORY, PROJECT_ROOT
from input_utils import validate_image_tag


class PythonBuilder:
    """Build a Python image and run its program to completion."""

    SUPPORTED_VERSIONS = {
        "2.7": "python:2.7",
        "3.14": "python:3.14-slim",
    }

    def __init__(self, client):
        self.client = client

    def validate_source(self, filename):
        """Return a valid Python file inside the project root."""

        source = (PROJECT_ROOT / filename).resolve()

        # Restrict the input to a file directly inside the project root.
        if source.parent != PROJECT_ROOT:
            raise ValueError(
                "Place the Python file directly in the project directory."
            )

        if not source.is_file() or source.suffix.lower() != ".py":
            raise ValueError("A valid .py file was not found.")

        return source

    def create_build_context(self, source, version):
        """Create a clean build directory containing the script and Dockerfile."""

        if version not in self.SUPPORTED_VERSIONS:
            raise ValueError("Only Python 2.7 and 3.14 are supported.")

        # This path comes from central configuration, not user input.
        if BUILD_DIRECTORY.exists():
            shutil.rmtree(BUILD_DIRECTORY)

        BUILD_DIRECTORY.mkdir(parents=True)
        shutil.copy2(source, BUILD_DIRECTORY / "user_program.py")

        lines = [
            f"FROM {self.SUPPORTED_VERSIONS[version]}",
            "WORKDIR /app",
        ]

        if version == "3.14":
            # The assignment specifies boto3 for the Python 3.14 image.
            lines.append(
                "RUN python -m pip install --no-cache-dir boto3"
            )

        lines.extend([
            "COPY user_program.py /app/user_program.py",
            'CMD ["python", "/app/user_program.py"]',
        ])

        dockerfile = BUILD_DIRECTORY / "Dockerfile"
        dockerfile.write_text("\n".join(lines) + "\n", encoding="utf-8")

        return dockerfile

    def build_image(self, image_name, dockerfile):
        """Build the image and display Docker's build messages."""

        image, build_logs = self.client.images.build(
            path=str(dockerfile.parent),
            dockerfile=dockerfile.name,
            tag=image_name,
            rm=True
        )

        for entry in build_logs:
            if "stream" in entry:
                print(entry["stream"], end="")
            elif "error" in entry:
                print("Build error:", entry["error"])

        return image

    def run_image(self, image_name):
        """Run the image, wait for exit and return the exit code."""

        # A detached container lets the program wait explicitly and
        # then collect logs, including when the program exits quickly.
        container = self.client.containers.run(
            image=image_name,
            detach=True
        )

        try:
            result = container.wait()

            output = container.logs(
                stdout=True,
                stderr=True
            )

            print("\n--- Program output ---")
            print(output.decode("utf-8", errors="replace"))
            print("Exit code:", result["StatusCode"])

            return result["StatusCode"]

        finally:
            # Remove the temporary container, but retain the image.
            container.remove(force=True)

    def build_and_run(self, filename, version, image_name):
        """Validate inputs, build an image and run the supplied program."""

        source = self.validate_source(filename)
        image_name = validate_image_tag(image_name)
        dockerfile = self.create_build_context(source, version)

        print("Generated Dockerfile:")
        print(dockerfile.read_text(encoding="utf-8"))

        self.build_image(image_name, dockerfile)
        print("Image built:", image_name)

        return self.run_image(image_name)
