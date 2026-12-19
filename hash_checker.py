
import argparse
import fnmatch
import hashlib
import json
import logging
import os
import time
from pathlib import Path


PROJECT_FOLDER = Path(__file__).resolve().parent
TEST_FOLDER = PROJECT_FOLDER / "test_folder"
BASELINE_FILE = PROJECT_FOLDER / "baseline.json"
CONFIG_FILE = PROJECT_FOLDER / "config.json"
LOG_FILE = PROJECT_FOLDER / "filewatch.log"


# ---------------- CONFIGURATION ----------------

def load_config(config_path=CONFIG_FILE):
    """Load and validate monitoring settings."""
    with open(config_path, "r", encoding="utf-8") as file:
        config = json.load(file)

    if not isinstance(config, dict):
        raise ValueError("Configuration must be a JSON object.")

    interval = config.get("interval_seconds", 5)
    patterns = config.get("ignore_patterns", [])

    if (
        not isinstance(interval, (int, float))
        or isinstance(interval, bool)
        or interval <= 0
    ):
        raise ValueError("interval_seconds must be positive.")

    if not isinstance(patterns, list) or not all(
        isinstance(item, str) and item for item in patterns
    ):
        raise ValueError("ignore_patterns must be a list of strings.")

    return {
        "interval_seconds": interval,
        "ignore_patterns": patterns
    }


def should_ignore(relative_path, patterns):
    """Check whether a path matches an ignore pattern."""
    parts = Path(relative_path).parts

    for pattern in patterns:
        if fnmatch.fnmatch(relative_path, pattern):
            return True

        if any(fnmatch.fnmatch(part, pattern) for part in parts):
            return True

    return False


# ---------------- HASHING ----------------

def hash_file(file_path):
    """Calculate a file's SHA-256 hash."""
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(4096), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


# ---------------- FOLDER SCANNING ----------------

def scan_folder(folder_path, ignore_patterns=None, logger=None, errors=None):
    """Scan a folder and its subfolders safely."""
    folder_path = Path(folder_path)

    if not folder_path.is_dir():
        raise FileNotFoundError(f"Folder not found: {folder_path}")

    if ignore_patterns is None:
        ignore_patterns = []

    if errors is None:
        errors = []

    snapshot = {}

    def handle_walk_error(error):
        error_path = getattr(error, "filename", None)

        if error_path:
            try:
                relative = Path(error_path).relative_to(folder_path).as_posix()
            except ValueError:
                relative = str(error_path)
        else:
            relative = str(folder_path)

        errors.append(relative)

        message = f"Could not access {relative}: {error}"

        if logger:
            logger.warning(message)
        else:
            print("WARNING:", message)

    for root, directories, filenames in os.walk(
        folder_path, onerror=handle_walk_error
    ):
        root_path = Path(root)

        # Skip ignored directories before entering them.
        directories[:] = [
            directory for directory in directories
            if not should_ignore(
                (root_path / directory).relative_to(folder_path).as_posix(),
                ignore_patterns
            )
        ]

        for filename in filenames:
            file_path = root_path / filename
            relative_path = file_path.relative_to(folder_path).as_posix()

            if should_ignore(relative_path, ignore_patterns):
                continue

            try:
                snapshot[relative_path] = hash_file(file_path)

            except OSError as error:
                errors.append(relative_path)

                message = f"Could not read {relative_path}: {error}"

                if logger:
                    logger.warning(message)
                else:
                    print("WARNING:", message)

    return snapshot


# ---------------- BASELINE ----------------

def save_baseline(snapshot, baseline_path=BASELINE_FILE):
    """Save the baseline safely as JSON."""
    baseline_path = Path(baseline_path)
    baseline_path.parent.mkdir(parents=True, exist_ok=True)

    temporary_path = baseline_path.with_name(
        baseline_path.name + ".tmp"
    )

    try:
        with open(temporary_path, "w", encoding="utf-8") as file:
            json.dump(snapshot, file, indent=4)

        os.replace(temporary_path, baseline_path)

    finally:
        if temporary_path.exists():
            temporary_path.unlink()

    print(f"Baseline saved: {baseline_path.resolve()}")


def load_baseline(baseline_path=BASELINE_FILE):
    """Load and validate the saved baseline."""
    with open(baseline_path, "r", encoding="utf-8") as file:
        snapshot = json.load(file)

    if not isinstance(snapshot, dict):
        raise ValueError("Invalid baseline format.")

    for path, file_hash in snapshot.items():
        if (
            not isinstance(path, str)
            or not isinstance(file_hash, str)
            or len(file_hash) != 64
            or any(char not in "0123456789abcdef"
                   for char in file_hash.lower())
        ):
            raise ValueError(f"Invalid baseline record: {path}")

    return snapshot


# ---------------- CHANGE DETECTION ----------------

def compare_snapshots(old_snapshot, new_snapshot, protected_paths=None):
    """Identify added, modified, deleted and unchanged files."""
    if protected_paths is None:
        protected_paths = set()

    old_files = set(old_snapshot)
    new_files = set(new_snapshot)

    added = new_files - old_files

    modified = {
        path for path in old_files & new_files
        if old_snapshot[path] != new_snapshot[path]
    }

    deleted = {
        path for path in old_files - new_files
        if not any(
            path == protected or path.startswith(protected.rstrip("/") + "/")
            for protected in protected_paths
        )
    }

    unchanged = {
        path for path in old_files & new_files
        if old_snapshot[path] == new_snapshot[path]
    }

    return {
        "added": sorted(added),
        "modified": sorted(modified),
        "deleted": sorted(deleted),
        "unchanged": sorted(unchanged)
    }


# ---------------- LOGGING ----------------

def setup_logging(log_path=LOG_FILE):
    """Set up timestamped logging."""
    logger = logging.getLogger("FileWatch")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    # Close old handlers before adding a new one.
    for handler in logger.handlers[:]:
        handler.close()
        logger.removeHandler(handler)

    log_path = Path(log_path)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    handler = logging.FileHandler(log_path, encoding="utf-8")
    handler.setFormatter(
        logging.Formatter(
            "%(asctime)s | %(levelname)s | %(message)s"
        )
    )

    logger.addHandler(handler)
    return logger


# ---------------- ALERTS ----------------

def print_report(changes):
    """Display a coloured terminal report."""
    colours = {
        "added": "\033[92m",
        "modified": "\033[93m",
        "deleted": "\033[91m"
    }
    reset = "\033[0m"

    print("\n========== FILEWATCH ALERT ==========")

    for category in ("added", "modified", "deleted"):
        print(f"\n{colours[category]}{category.upper()} FILES{reset}")

        if changes[category]:
            for filename in changes[category]:
                print(" ", filename)
        else:
            print("  None")

    print("=====================================")


def record_changes(changes, logger):
    """Write changes to the log and display alerts."""
    found_change = False

    for category in ("added", "modified", "deleted"):
        for filename in changes[category]:
            found_change = True
            message = f"{category.upper()}: {filename}"

            logger.info(message)
            print(f"ALERT: {message}")

    if found_change:
        print_report(changes)
    else:
        print("No changes detected.")


# ---------------- COMMANDS ----------------

def create_baseline(args, logger):
    """Create a baseline from the selected folder."""
    errors = []

    print("\nStarting baseline creation...")
    print("Scanning folder:", args.folder.resolve())

    snapshot = scan_folder(
        args.folder,
        args.ignore_patterns,
        logger,
        errors
    )

    print("Files found:", len(snapshot))

    if not snapshot and errors:
        print("Baseline not saved because scanning encountered errors.")
        return

    if not snapshot:
        print("Warning: No files found in the selected folder.")
        print("Add test files and run the baseline command again.")
        return

    save_baseline(snapshot, args.baseline)

    print("Baseline created successfully!")
    print("Files recorded:", len(snapshot))

    if errors:
        print("Files skipped because of errors:", len(errors))


def check_changes(args, logger):
    """Compare the current folder with the saved baseline."""
    old_snapshot = load_baseline(args.baseline)
    errors = []

    new_snapshot = scan_folder(
        args.folder,
        args.ignore_patterns,
        logger,
        errors
    )

    changes = compare_snapshots(
        old_snapshot,
        new_snapshot,
        set(errors)
    )

    # Preserve hashes of files that could not be read.
    for path in errors:
        if path in old_snapshot and path not in new_snapshot:
            new_snapshot[path] = old_snapshot[path]

    record_changes(changes, logger)
    return changes


def watch_folder(args, logger):
    """Continuously monitor a folder for changes."""
    print("\nFileWatch monitoring started.")
    print(f"Checking every {args.interval} seconds.")
    print("Press Ctrl+C to stop.\n")

    if args.baseline.is_file():
        previous_snapshot = load_baseline(args.baseline)
        print("Loaded existing baseline.")

    else:
        errors = []

        previous_snapshot = scan_folder(
            args.folder,
            args.ignore_patterns,
            logger,
            errors
        )

        if not previous_snapshot:
            print("No files found. Add files before starting monitoring.")
            return

        save_baseline(previous_snapshot, args.baseline)
        print("Initial baseline created.")

    try:
        while True:
            time.sleep(args.interval)

            errors = []

            current_snapshot = scan_folder(
                args.folder,
                args.ignore_patterns,
                logger,
                errors
            )

            changes = compare_snapshots(
                previous_snapshot,
                current_snapshot,
                set(errors)
            )

            # Keep previous hashes for files that could not be read.
            for path in errors:
                if path in previous_snapshot and path not in current_snapshot:
                    current_snapshot[path] = previous_snapshot[path]

            if any(
                changes[key]
                for key in ("added", "modified", "deleted")
            ):
                record_changes(changes, logger)
            else:
                print("Monitoring... No changes detected.")

            previous_snapshot = current_snapshot

    except KeyboardInterrupt:
        print("\nFileWatch stopped safely.")


# ---------------- MAIN PROGRAM ----------------

def main():
    parser = argparse.ArgumentParser(
        description="FileWatch - SHA-256 File Integrity Monitor"
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True
    )

    baseline_parser = subparsers.add_parser(
        "baseline",
        help="Create a baseline"
    )

    check_parser = subparsers.add_parser(
        "check",
        help="Check for file changes"
    )

    watch_parser = subparsers.add_parser(
        "watch",
        help="Monitor files continuously"
    )

    for command_parser in (
        baseline_parser,
        check_parser,
        watch_parser
    ):
        command_parser.add_argument(
            "--folder",
            type=Path,
            default=TEST_FOLDER
        )

        command_parser.add_argument(
            "--baseline",
            type=Path,
            default=BASELINE_FILE
        )

        command_parser.add_argument(
            "--config",
            type=Path,
            default=CONFIG_FILE
        )

    watch_parser.add_argument(
        "--interval",
        type=float,
        default=None,
        help="Override the configured interval"
    )

    args = parser.parse_args()
    logger = None

    try:
        config = load_config(args.config)
        args.ignore_patterns = config["ignore_patterns"]

        if args.command == "watch":
            args.interval = (
                args.interval
                if args.interval is not None
                else config["interval_seconds"]
            )

            if args.interval <= 0:
                raise ValueError("Watch interval must be positive.")

        logger = setup_logging()

        if args.command == "baseline":
            create_baseline(args, logger)

        elif args.command == "check":
            check_changes(args, logger)

        elif args.command == "watch":
            watch_folder(args, logger)

    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"ERROR: {error}")

    finally:
        if logger:
            for handler in logger.handlers[:]:
                handler.close()
                logger.removeHandler(handler)


if __name__ == "__main__":
    main()
