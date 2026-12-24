
"""Run and clean up the custom Docker Compose scenario."""

import subprocess

from config import PROJECT_ROOT, SCENARIO_FILE


def run_scenario():
    """Run Compose and return its application test result."""

    if not SCENARIO_FILE.is_file():
        print("Compose file not found:", SCENARIO_FILE)
        return

    command = [
        "docker", "compose",
        "-f", str(SCENARIO_FILE),
        "up", "--build",
        "--abort-on-container-exit",
        "--exit-code-from", "app"
    ]

    try:
        result = subprocess.run(
            command,
            cwd=PROJECT_ROOT,
            check=False
        )

        if result.returncode == 0:
            print("Compose scenario passed.")
        else:
            print("Compose scenario failed:", result.returncode)

    except FileNotFoundError:
        print("Docker or the Compose plugin could not be found.")

    finally:
        # Clean up the scenario's containers and network.
        # The scenario does not define a named persistent volume.
        cleanup = [
            "docker", "compose",
            "-f", str(SCENARIO_FILE),
            "down", "-v"
        ]

        try:
            subprocess.run(
                cleanup,
                cwd=PROJECT_ROOT,
                check=False
            )
        except FileNotFoundError:
            pass
