
"""Console menu for network management."""

import docker

from input_utils import ask_menu_choice, ask_non_empty
from services.network_service import NetworkService


def network_menu(client):
    service = NetworkService(client)

    while True:
        print("\n=== Network Management ===")
        print("1. List networks")
        print("2. Create bridge network")
        print("0. Return")

        choice = ask_menu_choice("Choose an option: ", {"0", "1", "2"})

        if choice == "0":
            return

        try:
            if choice == "1":
                networks = service.list_networks()

                for network in networks:
                    print(
                        f"{network.name} | {network.short_id} | "
                        f"{network.attrs.get('Driver')}"
                    )

                if not networks:
                    print("No networks found.")

            elif choice == "2":
                name = ask_non_empty("New network name: ")
                network = service.create_network(name)
                print("Created network:", network.name)

        except (docker.errors.DockerException, ValueError) as error:
            print("Network operation failed:", error)
