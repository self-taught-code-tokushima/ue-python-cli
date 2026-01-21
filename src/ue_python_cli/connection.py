"""Unreal Editor connection management using upyrc"""

from __future__ import annotations

import sys
import socket

from upyrc import upyre


class UnrealInstance:
    """Represents a discovered Unreal Editor instance."""

    def __init__(self, node_id: str, project_name: str, engine_version: str):
        self.node_id = node_id
        self.project_name = project_name
        self.engine_version = engine_version

    def __str__(self) -> str:
        return f"{self.project_name} (Unreal {self.engine_version})"


def discover_instances(timeout: float = 1.0) -> list[UnrealInstance]:
    """
    Discover all running Unreal Editor instances with Remote Execution enabled.

    Args:
        timeout: Discovery timeout in seconds

    Returns:
        List of discovered UnrealInstance objects
    """
    config = upyre.RemoteExecutionConfig()
    instances = []

    # Create multicast socket
    mcastsock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    mcastsock.settimeout(timeout)
    mcastsock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, config.IP_MULTICAST_TTL)
    mcastsock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_LOOP, 1)
    mcastsock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    mcastsock.bind((config.MULTICAST_BIND_ADDRESS, config.MULTICAST_GROUP[1]))
    membership_request = socket.inet_aton(config.MULTICAST_GROUP[0]) + socket.inet_aton(config.MULTICAST_BIND_ADDRESS)
    mcastsock.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP, membership_request)

    try:
        # Send ping
        ping_message = upyre.PingMessage(config)
        ping_message.send(mcastsock)

        # Collect all pong responses
        seen_nodes = set()
        for result in ping_message.raw_receive(mcastsock):
            if result.get("type") == "pong":
                node_id = result.get("source", "")
                if node_id and node_id not in seen_nodes:
                    seen_nodes.add(node_id)
                    data = result.get("data", {})
                    instances.append(UnrealInstance(
                        node_id=node_id,
                        project_name=data.get("project_name", "Unknown"),
                        engine_version=data.get("engine_version", "Unknown"),
                    ))
    finally:
        mcastsock.close()

    return instances


def list_instances(timeout: float = 1.0) -> int:
    """
    List all available Unreal Editor instances.

    Args:
        timeout: Discovery timeout in seconds

    Returns:
        Exit code (0 for success, 1 for failure)
    """
    try:
        instances = discover_instances(timeout=timeout)
    except Exception as e:
        print(f"Error during discovery: {e}", file=sys.stderr)
        return 1

    if not instances:
        print("No Unreal Editor instances found.")
        print("Make sure:")
        print("  - Unreal Editor is running")
        print("  - Python plugin is enabled")
        print("  - 'Enable Remote Execution' is checked in Editor Preferences > Plugins > Python")
        return 0

    print(f"Found {len(instances)} instance(s):")
    for instance in instances:
        print(f"  - {instance}")

    return 0


def get_connection(
    timeout: float = 5.0,
    project_name: str | None = None,
) -> upyre.PythonRemoteConnection:
    """
    Get a connection to an Unreal Editor instance.

    Args:
        timeout: Connection timeout in seconds
        project_name: Optional project name to connect to specific instance

    Returns:
        PythonRemoteConnection object (caller should use as context manager or call close_connection())

    Raises:
        upyre.ConnectionError: If connection fails
    """
    config = upyre.RemoteExecutionConfig()
    if project_name:
        config.PROJECT_NAME = project_name

    conn = upyre.PythonRemoteConnection(config)
    return conn
