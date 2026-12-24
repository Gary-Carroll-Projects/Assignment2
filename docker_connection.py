
"""Create and validate a Docker SDK client."""

import docker

from config import CREDENTIALS_FILE


class DockerConnection:
    """Manage the application's connection to Docker Engine."""

    def __init__(self, config_file=CREDENTIALS_FILE):
        # Store a Path object so file operations remain portable.
        self.config_file = config_file

    def _read_base_url(self):
        """Read DOCKER_BASE_URL from the key=value config file."""

        if not self.config_file.is_file():
            return "auto"

        with self.config_file.open("r", encoding="utf-8") as file:
            for line in file:
                line = line.strip()

                if not line or line.startswith("#"):
                    continue

                key, separator, value = line.partition("=")

                if separator and key.strip() == "DOCKER_BASE_URL":
                    return value.strip() or "auto"

        return "auto"

    def connect(self):
        """Return a DockerClient after confirming it responds."""

        base_url = self._read_base_url()

        if base_url.lower() == "auto":
            client = docker.from_env()
        else:
            client = docker.DockerClient(
                base_url=base_url,
                version="auto"
            )

        try:
            # ping() checks that the Docker API is reachable.
            client.ping()
            return client
        except Exception:
            # Do not leave an open client if validation fails.
            client.close()
            raise