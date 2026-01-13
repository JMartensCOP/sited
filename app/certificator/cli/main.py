#!/usr/bin/env python3
"""Certificator CLI entry point."""

import argparse
import asyncio
import json
import sys
from pathlib import Path

from .. import __version__
from ..core.config import load_config
from ..core.inventory import collect_inventory
from ..core.runner import TestRunner


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        prog="certificator",
        description="Hardware Testing & Certification Suite",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    parser.add_argument(
        "--tui",
        action="store_true",
        help="Launch the Terminal UI",
    )
    parser.add_argument(
        "--inventory",
        action="store_true",
        help="Collect and output hardware inventory as JSON",
    )
    parser.add_argument(
        "--run-tests",
        action="store_true",
        help="Run tests without TUI",
    )
    parser.add_argument(
        "--profile",
        default="quick",
        help="Test profile to use (default: quick)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("/run/certificator"),
        help="Output directory for results",
    )
    parser.add_argument(
        "--config",
        type=Path,
        help="Path to configuration file",
    )
    parser.add_argument(
        "--uploader-daemon",
        action="store_true",
        help="Run as upload queue daemon",
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Run in offline mode (no uploads)",
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable verbose output",
    )

    args = parser.parse_args()

    # Load configuration
    config = load_config(args.config)
    
    # Apply command-line overrides
    if args.offline:
        config["offline_mode"] = True
    if args.profile:
        config["profile"] = args.profile

    if args.inventory:
        # Just output inventory
        inventory = asyncio.run(collect_inventory())
        print(json.dumps(inventory, indent=2))
        return 0

    if args.run_tests:
        # Run tests without TUI
        return asyncio.run(run_tests_cli(config, args))

    if args.uploader_daemon:
        # Run upload daemon
        from ..upload.manager import run_upload_daemon
        return asyncio.run(run_upload_daemon(config))

    if args.tui:
        # Launch TUI
        from ..tui.app import CertificatorApp
        app = CertificatorApp(config)
        app.run()
        return 0

    # Default: show help
    parser.print_help()
    return 0


async def run_tests_cli(config: dict, args) -> int:
    """Run tests in CLI mode."""
    import structlog
    
    log = structlog.get_logger()
    log.info("Starting Certificator", version=__version__, profile=config.get("profile"))

    # Ensure output directory exists
    output_dir = args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)

    # Collect inventory
    log.info("Collecting hardware inventory...")
    inventory = await collect_inventory()
    
    # Save inventory
    inventory_path = output_dir / "inventory.json"
    inventory_path.write_text(json.dumps(inventory, indent=2))
    log.info("Inventory saved", path=str(inventory_path))

    # Run tests
    log.info("Running tests...", profile=config.get("profile"))
    runner = TestRunner(config)
    results = await runner.run_all()

    # Save results
    for result in results:
        result_path = output_dir / "tests" / f"{result['test_id']}.json"
        result_path.parent.mkdir(parents=True, exist_ok=True)
        result_path.write_text(json.dumps(result, indent=2))

    # Generate certificate bundle
    from ..certificate.generator import generate_certificate_bundle
    
    bundle_path = await generate_certificate_bundle(
        config=config,
        inventory=inventory,
        test_results=results,
        output_dir=output_dir,
    )
    
    log.info("Certificate bundle created", path=str(bundle_path))

    # Upload if not offline
    if not config.get("offline_mode"):
        from ..upload.manager import upload_bundle
        success = await upload_bundle(bundle_path, config)
        if success:
            log.info("Bundle uploaded successfully")
        else:
            log.warning("Upload failed, bundle queued for retry")

    # Summary
    passed = sum(1 for r in results if r["status"] == "PASS")
    failed = sum(1 for r in results if r["status"] in ("FAIL", "ERROR"))
    warnings = sum(1 for r in results if r["status"] == "WARN")
    
    log.info(
        "Test run complete",
        total=len(results),
        passed=passed,
        failed=failed,
        warnings=warnings,
    )

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())

