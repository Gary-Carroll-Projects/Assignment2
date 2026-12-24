
"""Console menu for container management."""

import docker

from input_utils import ask_menu_choice, ask_non_empty, select_item
from services.container_service import ContainerService


def container_menu(client):
    """Display container operations until the user returns."""

    service = ContainerService(client)

    while True:
        print("\n=== Container Management ===")
        print("1. List all containers")
        print("2. View port mappings")
        print("3. Create on an existing network")
        print("4. Execute command in a running container")
        print("0. Return")

        choice = ask_menu_choice(
            "Choose an option: ", {"0", "1", "2", "3", "4"}
        )

        try:
            if choice == "0":
                return

            if choice == "1":
                containers = service.list_containers()

                if not containers:
                    print("No containers found.")
                else:
                    for container in containers:
                        container.reload()
                        print(
                            f"{container.short_id} | {container.name} | "
                            f"{container.status} | {container.image.tags}"
                        )

            elif choice == "2":
                containers = service.list_containers()
                container = select_item(containers, "containers")

                if container is not None:
                    mappings = service.get_port_mappings(container)
                    print("Port mappings:", mappings or "None")

            elif choice == "3":
                networks = client.networks.list()
                network = select_item(networks, "networks")

                if network is None:
                    continue

                image_name = ask_non_empty("Image name: ")
                port_text = input(
                    "Port mappings (host:container), or blank: "
                )

                container = service.create_on_network(
                    image_name,
                    network.name,
                    port_text
                )

                print("Created:", container.name, container.short_id)

            elif choice == "4":
                # Only running containers can accept exec commands.
                containers = client.containers.list(all=False)
                container = select_item(containers, "running containers")

                if container is None:
                    continue

                command_text = ask_non_empty("Command to execute: ")
                result = service.execute_command(container, command_text)

                stdout, stderr = result.output

                if stdout:
                    print(stdout.decode("utf-8", errors="replace"))

                if stderr:
                    print("Standard error:")
                    print(stderr.decode("utf-8", errors="replace"))

                print("Exit code:", result.exit_code)

        except (docker.errors.DockerException, ValueError) as error:
            print("Container operation failed:", error)
