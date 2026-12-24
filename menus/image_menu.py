
"""Console menu for image management."""

import docker

from input_utils import ask_menu_choice, ask_non_empty, select_item
from services.image_service import ImageService


def image_menu(client):
    service = ImageService(client)

    while True:
        print("\n=== Image Management ===")
        print("1. List images")
        print("2. View image history")
        print("3. Remove image")
        print("0. Return")

        choice = ask_menu_choice("Choose an option: ", {"0", "1", "2", "3"})

        if choice == "0":
            return

        try:
            if choice == "1":
                images = service.list_images()

                for image in images:
                    print(
                        f"{image.short_id} | "
                        f"{', '.join(image.tags) if image.tags else '<untagged>'}"
                    )

                if not images:
                    print("No images found.")

            elif choice == "2":
                images = service.list_images()
                image = select_item(images, "images")

                if image is None:
                    continue

                # Prefer a tag if available, otherwise use the image ID.
                reference = image.tags[0] if image.tags else image.id

                for entry in service.get_history(reference):
                    print(
                        f"ID: {entry.get('Id')} | "
                        f"Size: {entry.get('Size')} | "
                        f"Created by: {entry.get('CreatedBy')}"
                    )

            elif choice == "3":
                image_name = ask_non_empty("Image name or ID to remove: ")
                confirmation = input(
                    f"Type yes to remove {image_name}: "
                ).strip().lower()

                if confirmation != "yes":
                    print("Removal cancelled.")
                    continue

                service.remove_image(image_name)
                print("Image removed.")

        except (docker.errors.DockerException, ValueError) as error:
            print("Image operation failed:", error)
