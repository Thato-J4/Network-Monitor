
import ipaddress
import subprocess
import re
import sqlite3

from datetime import datetime


DATABASE = "network_monitor.db"


def initialize_database():

    connection = sqlite3.connect(DATABASE)

    connection.execute("PRAGMA foreign_keys = ON")

    connection.execute("""
        CREATE TABLE IF NOT EXISTS monitoring_sessions (
            session_id INTEGER PRIMARY KEY AUTOINCREMENT,
            host TEXT NOT NULL,
            started_at TEXT NOT NULL,
            total_requests INTEGER,
            successful_requests INTEGER,
            failed_requests INTEGER,
            packet_loss REAL,
            average_latency REAL,
            minimum_latency INTEGER,
            maximum_latency INTEGER
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS ping_results (
            result_id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER NOT NULL,
            sequence INTEGER NOT NULL,
            checked_at TEXT NOT NULL,
            success INTEGER NOT NULL,
            latency_ms INTEGER,
            FOREIGN KEY (session_id)
                REFERENCES monitoring_sessions(session_id)
        )
    """)

    connection.commit()

    return connection


def monitor_network(host="8.8.8.8", count=10):

    connection = initialize_database()

    started_at = datetime.now().isoformat(timespec="seconds")

    cursor = connection.execute("""
        INSERT INTO monitoring_sessions
        (host, started_at, total_requests)
        VALUES (?, ?, ?)
    """, (host, started_at, count))

    session_id = cursor.lastrowid

    latencies = []
    failed_requests = 0

    print("=" * 40)
    print("       NETWORK PERFORMANCE TEST")
    print("=" * 40)

    print(f"Destination: {host}")
    print(f"Total requests: {count}\n")

    for request in range(1, count + 1):

        print(f"Ping {request}/{count}...", end=" ")

        success = False
        latency = None

        try:

            result = subprocess.run(
                ["ping", "-n", "1", "-w", "2000", host],
                capture_output=True,
                text=True,
                timeout=4
            )

            output = result.stdout + result.stderr

            match = re.search(
                r"time[=<]\s*(\d+)\s*ms",
                output,
                re.IGNORECASE
            )

            if result.returncode == 0:

                success = True

                if match:
                    latency = int(match.group(1))
                    latencies.append(latency)

                    print(f"SUCCESS - {latency} ms")

                else:
                    print("SUCCESS - timing unavailable")

            else:

                failed_requests += 1
                print("FAILED")

        except subprocess.TimeoutExpired:

            failed_requests += 1
            print("TIMEOUT")

        except Exception as error:

            failed_requests += 1
            print(f"ERROR: {error}")

        # Save each ping measurement

        connection.execute("""
            INSERT INTO ping_results
            (session_id, sequence, checked_at, success, latency_ms)
            VALUES (?, ?, ?, ?, ?)
        """, (
            session_id,
            request,
            datetime.now().isoformat(timespec="seconds"),
            int(success),
            latency
        ))

        connection.commit()

    successful_requests = count - failed_requests

    packet_loss = (failed_requests / count) * 100

    average = (
        sum(latencies) / len(latencies)
        if latencies else None
    )

    minimum = min(latencies) if latencies else None
    maximum = max(latencies) if latencies else None

    # Save session summary

    connection.execute("""
        UPDATE monitoring_sessions
        SET successful_requests = ?,
            failed_requests = ?,
            packet_loss = ?,
            average_latency = ?,
            minimum_latency = ?,
            maximum_latency = ?
        WHERE session_id = ?
    """, (
        successful_requests,
        failed_requests,
        packet_loss,
        average,
        minimum,
        maximum,
        session_id
    ))

    connection.commit()
    connection.close()

    print("\n" + "=" * 40)
    print("         NETWORK RESULTS")
    print("=" * 40)

    print(f"Successful: {successful_requests}")
    print(f"Failed: {failed_requests}")
    print(f"Packet loss: {packet_loss:.1f}%")

    if average is not None:

        print(f"Average latency: {average:.2f} ms")
        print(f"Minimum latency: {minimum} ms")
        print(f"Maximum latency: {maximum} ms")

    print(f"\nSession ID: {session_id}")
    print("Results saved to database.")
    print("=" * 40)


def is_valid_destination(host):
    # Check whether the destination is a valid IP address
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        pass

    # If it is not an IP address, check its domain format
    if len(host) > 253 or not host:
        return False

    labels = host.split(".")

    for label in labels:
        if (
            not label
            or len(label) > 63
            or not label[0].isalnum()
            or not label[-1].isalnum()
            or not all(c.isalnum() or c == "-" for c in label)
        ):
            return False

    return True


def get_monitoring_settings():
    print("\nNETWORK MONITORING TOOL")
    print("-" * 35)

    # Ask the user for a destination
    while True:
        host = input(
            "Enter destination IP or domain [8.8.8.8]: "
        ).strip()

        if not host:
            host = "8.8.8.8"

        if is_valid_destination(host):
            break

        print("Invalid destination format. Please try again.")

    # Ask the user for the number of requests
    while True:
        count_input = input(
            "Number of ping requests [10]: "
        ).strip()

        if not count_input:
            count = 10
            break

        try:
            count = int(count_input)

            if 1 <= count <= 100:
                break

            print("Please enter a number between 1 and 100.")

        except ValueError:
            print("Please enter a valid whole number.")

    return host, count


if __name__ == "__main__":
    host, count = get_monitoring_settings()
    monitor_network(host=host, count=count)
