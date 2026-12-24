
"""Entry point for the Docker Manager application."""

import docker

from docker_connection import DockerConnection
from menus.container_menu import container_menu
from menus.network_menu import network_menu
from menus.image_menu import image_menu
from menus.python_builder_menu import python_builder_menu
from menus.scenario_menu import run_scenario


def main():
    """Connect to Docker and display the main menu."""

    client = None

    try:
        # Create one client and share it with the service menus.
        client = DockerConnection().connect()
        print("Connected to Docker Engine successfully.")

        while True:
            print("\n========== Docker Manager ==========")
            print("1. Container management")
            print("2. Network management")
            print("3. Image management")
            print("4. Build and run a Python program")
            print("5. Run the multi-container scenario")
            print("0. Exit")

            choice = input("Choose an option: ").strip()

            if choice == "1":
                container_menu(client)

            elif choice == "2":
                network_menu(client)

            elif choice == "3":
                image_menu(client)

            elif choice == "4":
                python_builder_menu(client)

            elif choice == "5":
                run_scenario()

            elif choice == "0":
                print("Exiting Docker Manager.")
                break

            else:
                print("Invalid option. Enter a number from 0 to 5.")

    except docker.errors.DockerException as error:
        print("Docker connection or API error:", error)

    except (OSError, KeyboardInterrupt) as error:
        if isinstance(error, KeyboardInterrupt):
            print("\nApplication interrupted.")
        else:
            print("Operating system error:", error)

    finally:
        # Close the SDK client once, when the application exits.
        if client is not None:
            client.close()


if __name__ == "__main__":
    main()
