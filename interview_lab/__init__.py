"""Interview Lab: local-first interview practice with hidden-test grading and tailored exam simulations.

Layers (dependencies point inward, see docs/architecture/):
    web (HTTP)  ->  application (use cases + ports)  ->  domain (pure rules)
    adapters (filesystem, JVM, HTTP fetch, AI) implement the ports defined in application.
"""
__version__ = "1.1.0"
API_VERSION = 1      # changes only when an answer of the HTTP API changes shape (additions do not count): what `GET /api/version` reports, so a client can tell (spec 0018, D9)
