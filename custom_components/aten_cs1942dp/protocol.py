"""ATEN KVM RS-232 protocol helpers."""

class AtenCommandError(Exception):
    """Raised when the KVM rejects or does not answer a command."""


def switch_command(port: int) -> bytes:
    """Build the switch command for a one-based KVM input port."""
    if port not in (1, 2):
        raise ValueError("This integration supports ports 1 and 2 only")
    return f"sw i{port:02d}\r\n".encode("ascii")


def validate_response(response: bytes) -> None:
    """Raise when an ATEN response indicates a failed command."""
    text = response.decode("ascii", errors="replace").strip().lower()
    if "command incorrect" in text:
        raise AtenCommandError("The KVM rejected the RS-232 command")
    if "command ok" not in text:
        raise AtenCommandError("The KVM did not confirm the RS-232 command")