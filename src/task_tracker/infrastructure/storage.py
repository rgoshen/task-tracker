"""Saving tasks to a JSON file and loading them back."""

import json
import os
import shutil
import sys
import tempfile
import time
from contextlib import suppress
from dataclasses import fields
from datetime import datetime
from pathlib import Path
from typing import Any

from task_tracker.domain.task import Task

# Windows refuses to replace a file that another program has open, and a virus
# scanner or an indexer opens a file just written. The refusal passes in a
# moment, so `save` tries again for this long before it gives up (#50).
_SWAP_PATIENCE_SECONDS = 5
_SWAP_RETRY_SECONDS = 0.05


def task_record(task: Task) -> dict[str, Any]:
    """The stored form of `task`: its fields as JSON values.

    Public because the CLI renders the same records for `--json` output (#62).
    The field list is the dataclass's own, so a new field cannot be forgotten
    by either caller.
    """
    return {
        field.name: _to_json_value(getattr(task, field.name)) for field in fields(task)
    }


def _to_json_value(value: object) -> object:
    # The enums are `StrEnum`s, so JSON already writes their labels.
    # Whole seconds, whatever was assigned after construction: the README promises
    # YYYY-MM-DDTHH:MM:SS, and load drops anything finer.
    if isinstance(value, datetime):
        return value.isoformat(timespec="seconds")
    return value


def _read_records(path: Path) -> list[Any]:
    try:
        # Resolved, as `save` resolves the path it writes: `missing/../x` is `x` to
        # `save`, but the disk would refuse it, and `load` would read an empty list.
        with path.resolve().open(encoding="utf-8") as file:
            records = json.load(file)
    except ValueError as error:
        # JSONDecodeError and UnicodeDecodeError are both ValueErrors.
        raise ValueError(f"{path}: not valid JSON: {error}") from error
    except RecursionError as error:
        # json.load gives up on a file nested deeper than it can read. Like any
        # other corrupt file, it is a ValueError that names the file.
        raise ValueError(f"{path}: nested too deeply to read") from error
    # ValueError, not TypeError: M3's CLI catches one type for a bad file.
    if not isinstance(records, list):
        raise ValueError(f"{path}: must hold a list of tasks")  # noqa: TRY004
    return records


def _from_record(record: object) -> Task:
    if not isinstance(record, dict):
        raise ValueError("must be an object")  # noqa: TRY004
    return Task.restore(record)


def _restore_all(records: list[Any], path: Path) -> list[Task]:
    """Rebuild every task, enforcing the rules a file must meet.

    `load` applies them to what it read and `save` to what it is about to write,
    so a file this module writes is one it can read back.
    """
    tasks: list[Task] = []
    seen_ids: set[int] = set()
    for position, record in enumerate(records, start=1):
        try:
            task = _from_record(record)
            if task.id in seen_ids:
                raise ValueError(f"duplicate id {task.id}")
        except ValueError as error:
            raise ValueError(f"{path}: record {position}: {error}") from error
        seen_ids.add(task.id)
        tasks.append(task)
    return tasks


def load(path: Path) -> list[Task]:
    """Read the tasks in `path`. A file that does not exist is an empty list.

    A file whose content is wrong raises `ValueError` naming the file and, for a
    bad task, its position. Any other failure to read it is left as it is.
    """
    try:
        records = _read_records(path)
    except FileNotFoundError:
        return []
    return _restore_all(records, path)


def _swap_in(source: Path, target: Path) -> None:
    """Replace `target` with `source`, waiting out a Windows refusal.

    Elsewhere a `PermissionError` means a directory nobody may write to, and
    waiting does not change that, so only Windows retries.
    """
    deadline = time.monotonic() + _SWAP_PATIENCE_SECONDS
    while True:
        try:
            os.replace(source, target)
        except PermissionError:
            if sys.platform != "win32" or time.monotonic() >= deadline:
                raise
            time.sleep(_SWAP_RETRY_SECONDS)
        else:
            return


def save(tasks: list[Task], path: Path) -> None:
    """Write `tasks` to `path`, creating the directories above it.

    The directory that holds the list is created for its owner only (mode 0o700).

    Tasks that `load` would reject raise `ValueError` before anything is written.
    The file is replaced in one step, so a failure partway leaves the previous
    file as it was and no temporary file behind. On Windows, a swap that another
    program briefly blocks is retried for a few seconds first. A symbolic link is
    followed, so the file it points to is the one replaced, and an existing file
    keeps its mode.
    """
    records = [task_record(task) for task in tasks]
    # The file being replaced is the last good state. Refuse a list that load would
    # reject (a duplicate ID, or a field changed after construction) before any
    # directory or temporary file exists.
    _restore_all(records, path)
    # os.replace on a symlink replaces the link, not the file it points to, so
    # work on the real file: a list kept in a synced folder stays linked.
    target = path.resolve()
    # Owner-only, like the file (mkstemp, below). `mode` applies to the last
    # directory only, the one that holds the list; its missing parents get the
    # default mode. A directory that exists is left as it is.
    target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    # Next to the target, not in the system temp directory: os.replace is atomic
    # only within one filesystem and may fail across two.
    file_descriptor, name = tempfile.mkstemp(
        dir=target.parent, prefix=f".{target.name}.", suffix=".tmp"
    )
    temp_path = Path(name)
    try:
        with os.fdopen(file_descriptor, "w", encoding="utf-8") as file:
            # ensure_ascii=False: the file is for people to read and edit (D1), and
            # it is written as UTF-8, so text stays text instead of \uXXXX escapes.
            json.dump(records, file, indent=2, ensure_ascii=False)
            file.write("\n")
            # ponytail: no flush and fsync before the replace, so a power cut right
            # after a save can still leave the old or an empty file. Add
            # file.flush() and os.fsync(file.fileno()) if that ever matters.
        # mkstemp makes the file owner-only. Keep the mode of a file that exists,
        # so a list someone shared does not quietly become private.
        with suppress(FileNotFoundError):
            shutil.copymode(target, temp_path)
        _swap_in(temp_path, target)
    finally:
        # Gone already after a successful replace; this removes it after a failure.
        temp_path.unlink(missing_ok=True)
