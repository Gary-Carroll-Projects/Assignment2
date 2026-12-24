
"""Business logic for Docker image operations."""

import docker


class ImageService:
    """List, inspect and remove Docker images."""

    def __init__(self, client):
        self.client = client

    def list_images(self):
        """Return images known to the Docker Engine."""

        return self.client.images.list()

    def get_history(self, image_name):
        """Return the layer history for an image name or ID."""

        return self.client.api.history(image_name)

    def remove_image(self, image_name):
        """Remove an image without forcibly removing dependencies."""

        return self.client.images.remove(
            image=image_name,
            force=False,
            noprune=False
        )
