
"""Business logic for Docker network operations."""

import docker


class NetworkService:
    """List and create Docker networks."""

    def __init__(self, client):
        self.client = client

    def list_networks(self):
        """Return Docker networks visible to the client."""

        return self.client.networks.list()

    def create_network(self, name):
        """Create a bridge network with the supplied name."""

        if not name or not name.strip():
            raise ValueError("Network name cannot be empty.")

        # Docker assigns an IP address range and provides
        # container-to-container connectivity on a bridge network.
        return self.client.networks.create(
            name=name.strip(),
            driver="bridge"
        )
