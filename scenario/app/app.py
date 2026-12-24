
"""Verify that the application can read/write Redis and PostgreSQL."""

import sys
import time

import redis
import psycopg


def main():
    redis_client = None
    database = None

    try:
        # Compose DNS resolves the service name "redis" on its network.
        redis_client = redis.Redis(
            host="redis",
            port=6379,
            decode_responses=True,
            socket_connect_timeout=5
        )

        # Retry Redis briefly in case its service is still starting.
        for attempt in range(10):
            try:
                redis_client.ping()
                break
            except redis.RedisError:
                if attempt == 9:
                    raise
                time.sleep(2)

        redis_client.set("assignment_message", "Hello from Redis!")
        redis_message = redis_client.get("assignment_message")

        print("Connected to Redis successfully!")
        print("Redis returned:", redis_message)

        # Compose DNS resolves "db" to the PostgreSQL service.
        database = psycopg.connect(
            host="db",
            port=5432,
            dbname="labdb",
            user="postgres",
            password="labpass",
            connect_timeout=10
        )

        with database.cursor() as cursor:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS docker_test (
                    id SERIAL PRIMARY KEY,
                    message TEXT NOT NULL
                )
            """)

            cursor.execute(
                "INSERT INTO docker_test (message) VALUES (%s)",
                ("Hello from Docker Compose!",)
            )

            cursor.execute(
                "SELECT message FROM docker_test ORDER BY id DESC LIMIT 1"
            )

            row = cursor.fetchone()

        database.commit()

        print("Connected to PostgreSQL successfully!")
        print("PostgreSQL returned:", row)

        if redis_message != "Hello from Redis!" or row is None:
            print("FAILURE: A communication test did not pass.")
            return 1

        if row[0] != "Hello from Docker Compose!":
            print("FAILURE: PostgreSQL returned an unexpected message.")
            return 1

        print("SUCCESS: Python communicated with Redis and PostgreSQL.")
        return 0

    except Exception as error:
        # A non-zero exit code tells Compose that the test failed.
        print("FAILURE:", error)
        return 1

    finally:
        if database is not None:
            database.close()

        if redis_client is not None:
            redis_client.close()


if __name__ == "__main__":
    sys.exit(main())
