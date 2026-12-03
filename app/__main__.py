"""Permite ejecutar ``python -m app`` además de ``python -m app.main``."""

from app.main import main

raise SystemExit(main())
