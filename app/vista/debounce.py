"""Utilidad de debounce para recalcular gráficas al cambiar parámetros."""

from __future__ import annotations

from typing import Callable, Optional


class Debouncer:
    """Cancela llamadas previas y ejecuta ``callback`` tras ``delay_ms``."""

    def __init__(self, widget, callback: Callable[[], None], delay_ms: int = 350):
        self._widget = widget
        self._callback = callback
        self._delay = delay_ms
        self._after_id: Optional[str] = None

    def trigger(self, *_args) -> None:
        if self._after_id is not None:
            try:
                self._widget.after_cancel(self._after_id)
            except Exception:
                pass
        self._after_id = self._widget.after(self._delay, self._fire)

    def _fire(self) -> None:
        self._after_id = None
        self._callback()

    def cancel(self) -> None:
        if self._after_id is not None:
            try:
                self._widget.after_cancel(self._after_id)
            except Exception:
                pass
            self._after_id = None
