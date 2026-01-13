"""Base test class for Certificator test modules."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class TestStatus(Enum):
    """Test result status."""
    PASS = "PASS"
    FAIL = "FAIL"
    WARN = "WARN"
    ERROR = "ERROR"
    SKIPPED = "SKIPPED"


@dataclass
class TestResult:
    """Result from a test execution."""
    test_id: str
    test_name: str
    status: TestStatus
    duration_seconds: float
    metrics: dict[str, Any] = field(default_factory=dict)
    evidence: dict[str, Any] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    details: str = ""


class BaseTest(ABC):
    """Base class for all test plugins."""
    
    # Test metadata (override in subclass)
    TEST_ID: str = "base"
    TEST_NAME: str = "Base Test"
    TEST_DESCRIPTION: str = "Base test class"
    TEST_CATEGORY: str = "general"
    TEST_VERSION: str = "1.0.0"
    
    # Test configuration
    TIMEOUT_SECONDS: int = 300  # 5 minutes default
    REQUIRES_ROOT: bool = True
    DESTRUCTIVE: bool = False  # True = modifies hardware state
    
    def __init__(self, config: dict = None):
        """Initialize test.
        
        Args:
            config: Test configuration dictionary.
        """
        self.config = config or {}
    
    @abstractmethod
    async def run(self) -> TestResult:
        """Execute the test and return results."""
        pass
    
    @abstractmethod
    async def check_prerequisites(self) -> tuple[bool, str]:
        """Check if test can run. Returns (can_run, reason)."""
        pass
    
    def get_evidence(self) -> dict:
        """Return evidence of commands/tools used."""
        return {
            "test_version": self.TEST_VERSION,
            "tools_used": [],
            "commands_run": [],
        }

