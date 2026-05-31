"""TLS setup for Windows / corporate networks — call before any HTTPS requests."""


def configure_tls() -> None:
    try:
        import truststore

        truststore.inject_into_ssl()
    except ImportError:
        pass

    try:
        import pip_system_certs.wrapt_requests  # noqa: F401
    except ImportError:
        pass
