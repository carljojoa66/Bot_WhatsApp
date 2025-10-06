"""Legacy entry point kept for backward compatibility.

This module delegates to the new proposal generator CLI so existing
integrations (e.g. the Node.js bot) can continue invoking
``python campos.py`` with the same arguments.
"""

from proposal_generator.cli import main


if __name__ == "__main__":
    raise SystemExit(main())
