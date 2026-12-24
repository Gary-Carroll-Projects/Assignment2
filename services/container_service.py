
"""Business logic for Docker container operations."""

import shlex

import docker

from input_utils import parse_port_mappings


class ContainerService:
    """Perform container operations using a Docker SDK client."""

    def __init__(self, client):
        # client is a docker.DockerClient instance.
        self.client = client

    def list_containers(self):
        """Return all containers, including stopped and exited ones."""

        return self.client.containers.list(all=True)

    def get_port_mappings(self, container):
        """Return published port bindings from container inspection data."""

        container.reload()

        # attrs contains the Docker API inspection response.
        network_settings = container.attrs.get("NetworkSettings", {})
        return network_settings.get("Ports") or {}

    def create_on_network(
        self, image_name, network_name, port_text=""
    ):
        """Create a detached container on an existing network."""

        # Verify the named network exists before creating the container.
        network = self.client.networks.get(network_name)

        # The Docker SDK expects container-port keys and host-port values.
        ports = parse_port_mappings(port_text)

        return self.client.containers.run(
            image=image_name,
            detach=True,
            network=network.name,
            ports=ports or None
        )

    def execute_command(self, container, command_text):
        """Run a command in a running container and return its result."""

        if container.status != "running":
            raise ValueError("The selected container is not running.")

        # Use argument-list form rather than shell=True. This avoids
        # interpreting the whole input as a shell command string.
        command = shlex.split(command_text)

        if not command:
            raise ValueError("Command cannot be empty.")

        return container.exec_run(command, demux=True)
