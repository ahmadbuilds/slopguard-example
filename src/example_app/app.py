"""Small application entry point; dependency files are the focus of this repository."""


def healthcheck() -> dict[str, str]:
    """Return a minimal status response without starting external services."""

    return {"status": "ok"}
