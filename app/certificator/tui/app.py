"""Main TUI application using Textual."""

from typing import Any

try:
    from textual.app import App
    from textual.widgets import Button, Header, Footer, Static
    TEXTUAL_AVAILABLE = True
except ImportError:
    TEXTUAL_AVAILABLE = False


class CertificatorApp:
    """Main TUI application."""
    
    def __init__(self, config: dict[str, Any]):
        """Initialize TUI app.
        
        Args:
            config: Application configuration.
        """
        self.config = config
        self.app = None
    
    def run(self):
        """Run the TUI application."""
        if not TEXTUAL_AVAILABLE:
            print("Textual not available. Running in CLI mode.")
            print("Install with: pip install textual")
            return
        
        # TODO: Implement full TUI
        # For now, just print a message
        print("Certificator TUI")
        print("==============")
        print("TUI implementation coming soon.")
        print("For now, use: certificator --run-tests --profile quick")

