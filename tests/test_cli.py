"""Tests for the command line: the five commands and the options that pick a list."""

# Test names state the intent, so per-test docstrings would only repeat them.
# pylint: disable=missing-function-docstring
# The command tests share fixtures and helpers, so they stay in this one module.
# pylint: disable=too-many-lines

import io
import stat
import subprocess
import sys
from collections.abc import Iterator
from contextlib import ExitStack, contextmanager
from pathlib import Path

import pytest
from conftest import (
    _answer_with,
    _assert_one_line_error,
    _listed_names,
    _stored,
)

from task_tracker import main
from task_tracker.domain.task import Task
from task_tracker.infrastructure.locking import locked
from task_tracker.infrastructure.storage import load, save

# --- M7: --global and --dir ---


def _global_list(home: Path) -> Path:
    return home / ".task-tracker" / "tasks.json"


def test_global_add_stores_the_task_under_the_home_directory(
    project: Path, home: Path, capsys: pytest.CaptureFixture[str]
):
    # Given a first run: the home directory has no `.task-tracker` yet
    assert not (home / ".task-tracker").exists()

    exit_code = main(["--global", "add", "Renew passport"])

    # Then the task is in the global list, and the project list was not touched
    assert exit_code == 0
    assert [(task.id, task.name) for task in load(_global_list(home))] == [
        (1, "Renew passport")
    ]
    assert not project.exists()
    assert "Added task 1: Renew passport" in capsys.readouterr().out


@pytest.mark.parametrize("flag", ["--global", "-g"])
def test_list_shows_only_the_list_it_was_asked_for(
    project: Path, home: Path, capsys: pytest.CaptureFixture[str], flag: str
):
    save([Task(1, "Project")], project)
    save([Task(1, "Global")], _global_list(home))

    main(["list"])
    project_names = _listed_names(capsys)
    main([flag, "list"])
    global_names = _listed_names(capsys)

    assert (project_names, global_names) == (["Project"], ["Global"])


def test_global_list_with_no_file_says_so_and_creates_nothing(
    home: Path, capsys: pytest.CaptureFixture[str]
):
    exit_code = main(["--global", "list"])

    assert exit_code == 0
    assert capsys.readouterr().out == f"No current tasks in {_global_list(home)}\n"
    assert not (home / ".task-tracker").exists()


@pytest.mark.parametrize(
    ("option", "explanation"),
    [("--global", "~/.task-tracker"), ("--dir", "PATH/tasks.json")],
)
def test_the_top_level_help_explains_each_location_option(
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
    option: str,
    explanation: str,
):
    # A wide terminal, so argparse does not wrap the line being checked. The usage
    # line also names both options, so look for the line of the options section.
    monkeypatch.setenv("COLUMNS", "200")

    with pytest.raises(SystemExit) as exit_info:
        main(["--help"])

    option_line = next(
        line
        for line in capsys.readouterr().out.splitlines()
        if line.lstrip().startswith(option)
    )
    assert exit_info.value.code == 0
    assert explanation in option_line


# The three ways to name a directory: both option spellings, and a relative path.
_DIRECTORY_FORMS = pytest.mark.parametrize(
    ("flag", "relative"),
    [("--dir", False), ("-d", False), ("-d", True)],
    ids=["long-absolute", "short-absolute", "short-relative"],
)


def _directory_argument(tmp_path: Path, name: str, *, relative: bool) -> str:
    return name if relative else str(tmp_path / name)


@_DIRECTORY_FORMS
def test_dir_stores_the_task_in_that_directory(
    project: Path, tmp_path: Path, flag: str, relative: bool
):
    groceries = tmp_path / "groceries"
    argument = _directory_argument(tmp_path, "groceries", relative=relative)

    exit_code = main([flag, argument, "add", "Milk"])

    assert exit_code == 0
    assert [task.name for task in load(groceries / "tasks.json")] == ["Milk"]
    assert not project.exists()


@_DIRECTORY_FORMS
def test_list_on_a_directory_that_does_not_exist_says_so_and_creates_nothing(
    project: Path,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    flag: str,
    relative: bool,
):
    missing = tmp_path / "missing"
    argument = _directory_argument(tmp_path, "missing", relative=relative)

    exit_code = main([flag, argument, "list"])

    # The message names the absolute path, even for a relative option value.
    assert exit_code == 0
    assert capsys.readouterr().out == f"No current tasks in {missing / 'tasks.json'}\n"
    assert not missing.exists()
    assert not project.exists()


@pytest.mark.parametrize("command", [["list"], ["add", "Milk"]], ids=["list", "add"])
def test_dir_naming_a_regular_file_gives_one_error_line(
    project: Path,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    command: list[str],
):
    # `load` and `save` both raise OSError for `plain/tasks.json`, which `main`
    # already turns into one line, so this needs no code of its own.
    plain = tmp_path / "plain"
    plain.write_text("not a directory", encoding="utf-8")

    exit_code = main(["--dir", str(plain), *command])

    assert exit_code == 1
    _assert_one_line_error(capsys, "plain")
    assert plain.read_text(encoding="utf-8") == "not a directory"
    assert not project.exists()


def test_dir_expands_a_leading_tilde_to_the_home_directory(
    project: Path, home: Path, tmp_path: Path
):
    # A shell leaves `~` alone in `--dir=~/groceries`, so the program gets the same
    # text for both spellings and must expand it, or it makes a directory named `~`.
    exit_code = main(["--dir", "~/groceries", "add", "Milk"])

    assert exit_code == 0
    assert [task.name for task in load(home / "groceries" / "tasks.json")] == ["Milk"]
    assert not (tmp_path / "~").exists()
    assert not project.exists()


@pytest.mark.usefixtures("project")
def test_dir_with_a_tilde_that_cannot_be_expanded_gives_one_error_line(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
):
    # `~name` for a user who does not exist: `expanduser` raises RuntimeError, which
    # `main` does not catch, so without a conversion this ends in a traceback. Exit 1
    # like the missing home directory below: both are `expanduser` finding no home.
    exit_code = main(["--dir", "~no-such-user-m7/x", "list"])

    assert exit_code == 1
    _assert_one_line_error(capsys, "'~no-such-user-m7/x'")
    assert not list(tmp_path.iterdir())


@pytest.mark.usefixtures("project")
def test_a_home_directory_that_cannot_be_found_ends_with_the_hint_for_a_full_path(
    capsys: pytest.CaptureFixture[str],
):
    # The whole line, because the reason and the hint now come from two layers and
    # the output must stay the same.
    exit_code = main(["--dir", "~no-such-user-m7/x", "list"])

    assert exit_code == 1
    assert capsys.readouterr().err == (
        "task-tracker: error: cannot expand '~no-such-user-m7/x': "
        "no home directory found; use --dir with a full path\n"
    )


@pytest.mark.usefixtures("project")
def test_a_relative_home_directory_ends_with_the_same_hint(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
):
    monkeypatch.setenv("HOME", "relative/home")

    exit_code = main(["--global", "list"])

    assert exit_code == 1
    assert capsys.readouterr().err == (
        "task-tracker: error: cannot expand '~/.task-tracker/tasks.json': "
        "the home directory is not an absolute path; use --dir with a full path\n"
    )


@pytest.mark.usefixtures("project")
def test_an_empty_dir_is_a_bad_option_value(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
):
    # `Path("")` is `Path(".")`, so `--dir "$PROJECT"` with PROJECT unset would
    # quietly use the list in the cwd.
    with pytest.raises(SystemExit) as exit_info:
        main(["--dir", "", "add", "Milk"])

    # Only the last line: the usage line above it always names `--dir PATH`.
    error = capsys.readouterr().err.splitlines()[-1]
    assert exit_info.value.code == 2
    assert "--dir" in error
    assert "must not be empty" in error
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize(
    "options",
    [
        ["--dir", "{dir}", "--global"],
        ["-d", "{dir}", "-g"],
        ["--global", "--dir", "{dir}"],
    ],
    ids=["long", "short", "reversed"],
)
@pytest.mark.usefixtures("project")
def test_dir_together_with_global_is_refused_and_writes_nothing(
    home: Path,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    options: list[str],
):
    elsewhere = tmp_path / "elsewhere"
    argv = [option.replace("{dir}", str(elsewhere)) for option in options]

    with pytest.raises(SystemExit) as exit_info:
        main([*argv, "add", "Milk"])

    # argparse words the rest of the message differently for each order.
    assert exit_info.value.code == 2
    assert "not allowed with" in capsys.readouterr().err
    # No project file, no `elsewhere` directory, nothing under the fake home.
    assert not list(tmp_path.iterdir())
    assert not list(home.iterdir())


@pytest.mark.parametrize(
    "argv",
    [
        ["add", "Milk", "-d", "2026-11-02"],
        ["add", "Milk", "--global"],
        ["list", "--dir", "elsewhere"],
    ],
    ids=["slip-for-due", "global-after-command", "dir-after-command"],
)
@pytest.mark.usefixtures("project")
def test_a_location_option_after_the_command_is_refused_and_creates_nothing(
    home: Path,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    argv: list[str],
):
    # `-d` and `-D` differ by one Shift. On the top-level parser a slip for `--due`
    # is an unrecognized argument; a subcommand that also took `-d` would bind
    # `2026-11-02` as a directory and create it on the first save.
    with pytest.raises(SystemExit) as exit_info:
        main(argv)

    assert exit_info.value.code == 2
    assert "unrecognized arguments" in capsys.readouterr().err
    assert not list(tmp_path.iterdir())
    assert not list(home.iterdir())


@pytest.mark.parametrize(
    "location",
    [["--global"], ["--dir", "~/groceries"]],
    ids=["global", "dir-with-tilde"],
)
@pytest.mark.usefixtures("project")
def test_a_missing_home_directory_gives_one_error_line_for_every_use_of_it(
    home: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    location: list[str],
):
    # `expanduser` returns its argument when it cannot expand, and `Path.expanduser`
    # then raises RuntimeError (HOME unset, and no password-file entry for the user, as
    # in a container started with an arbitrary user ID). `--global` and `--dir ~/x`
    # both need the home directory, so they fail the same way.
    monkeypatch.setattr("os.path.expanduser", lambda path: path)

    exit_code = main([*location, "add", "Milk"])

    assert exit_code == 1
    _assert_one_line_error(capsys, "home directory")
    assert not list(tmp_path.iterdir())
    assert not list(home.iterdir())


# --- review of PR #31: a `..` after a missing directory ---


@pytest.fixture(name="existing_list")
def _existing_list(tmp_path: Path) -> Path:
    """A list in `y` next to a directory name that does not exist, and where it is."""
    save([Task(1, "Existing")], tmp_path / "y" / "tasks.json")
    return tmp_path / "y" / "tasks.json"


@pytest.mark.usefixtures("project")
def test_dir_with_dotdot_after_a_missing_directory_adds_to_the_existing_list(
    tmp_path: Path, existing_list: Path
):
    # `nonexistent/..` is not on the disk, but `save` removes it from the path by
    # looking at the text. If `load` asked the disk, the list would read as empty and
    # the save would replace it with the one new task.
    through_a_typo = tmp_path / "nonexistent" / ".." / "y"

    exit_code = main(["--dir", str(through_a_typo), "add", "New"])

    assert exit_code == 0
    assert [task.name for task in load(existing_list)] == ["Existing", "New"]


@pytest.mark.usefixtures("project", "existing_list")
def test_dir_with_dotdot_after_a_missing_directory_lists_the_existing_list(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
):
    through_a_typo = tmp_path / "nonexistent" / ".." / "y"

    exit_code = main(["--dir", str(through_a_typo), "list"])

    assert exit_code == 0
    assert _listed_names(capsys) == ["Existing"]


# --- review of PR #31: a relative or root home directory ---


@pytest.mark.parametrize(
    "location",
    [["--global"], ["--dir", "~/groceries"]],
    ids=["global", "dir-with-tilde"],
)
@pytest.mark.usefixtures("project")
def test_a_relative_home_directory_is_refused_and_creates_nothing(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    location: list[str],
):
    # With `HOME=relative/home` the "global" list would sit under whichever directory
    # the command ran in, so there would be one list per directory, not one.
    monkeypatch.setenv("HOME", "relative/home")

    exit_code = main([*location, "add", "Milk"])

    assert exit_code == 1
    _assert_one_line_error(capsys, "not an absolute path")
    assert not list(tmp_path.iterdir())


@pytest.mark.usefixtures("project")
def test_a_home_directory_of_slash_is_accepted(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
):
    # Containers and service users have `HOME=/`. It names one list from every
    # directory, which is all `--global` promises, so it is not refused. `list` only
    # reads, so the test cannot create `/.task-tracker`.
    monkeypatch.setenv("HOME", "/")

    exit_code = main(["--global", "list"])

    assert exit_code == 0
    assert capsys.readouterr().out == "No current tasks in /.task-tracker/tasks.json\n"


@pytest.mark.skipif(
    sys.platform == "win32", reason="Windows has no owner, group, and other bits"
)
@pytest.mark.usefixtures("project")
def test_global_add_creates_the_global_directory_for_its_owner_only(home: Path):
    # The usual umask (022) would make the directory `drwxr-xr-x`.
    main(["--global", "add", "Milk"])

    assert stat.S_IMODE((home / ".task-tracker").stat().st_mode) == 0o700


# --- review of PR #31: update and delete on the chosen list ---


@pytest.fixture(name="chosen", params=["global", "dir"])
def _chosen(
    request: pytest.FixtureRequest, project: Path, home: Path, tmp_path: Path
) -> tuple[list[str], Path]:
    """Two lists: the project's, and the one the options name, with one more task.

    Both lists have a task 1, so only the file a command works on tells them apart.
    The extra task 2 is what a command reading the wrong list would lose.
    Returns the location options and the list they name.
    """
    if request.param == "global":
        options, chosen = ["--global"], _global_list(home)
    else:
        elsewhere = tmp_path / "elsewhere"
        options, chosen = ["--dir", str(elsewhere)], elsewhere / "tasks.json"
    save([Task(1, "Chosen"), Task(2, "Other")], chosen)
    save([Task(1, "Project")], project)
    return options, chosen


def test_update_changes_the_task_in_the_chosen_list_only(
    project: Path, chosen: tuple[list[str], Path]
):
    options, chosen_list = chosen

    exit_code = main([*options, "update", "1", "--name", "Renamed"])

    assert exit_code == 0
    assert [task.name for task in load(chosen_list)] == ["Renamed", "Other"]
    assert [task.name for task in load(project)] == ["Project"]


def test_delete_removes_the_task_from_the_chosen_list_only(
    project: Path, chosen: tuple[list[str], Path], monkeypatch: pytest.MonkeyPatch
):
    options, chosen_list = chosen
    _answer_with(monkeypatch, "y")

    exit_code = main([*options, "delete", "1"])

    assert exit_code == 0
    assert [task.name for task in load(chosen_list)] == ["Other"]
    assert [task.name for task in load(project)] == ["Project"]


# --- #27: concurrent commands ---


@contextmanager
def _commands_at_once(
    folder: Path, commands: list[list[str]]
) -> Iterator[list[subprocess.Popen[bytes]]]:
    """Start one child process per command line in `folder`, at the same moment.

    Their streams go to devnull: children sharing one errors file would
    overwrite it, and none of them may block on a pipe nobody reads. The block
    ends with every child killed and reaped, so a command that never ends fails
    the test instead of hanging the run.
    """
    # The console script does the same: it passes the return value to sys.exit.
    code = "import sys, task_tracker; sys.exit(task_tracker.main(sys.argv[1:]))"
    with ExitStack() as stack:
        children = [
            stack.enter_context(
                subprocess.Popen(
                    [sys.executable, "-c", code, *command],
                    cwd=folder,
                    stdin=subprocess.DEVNULL,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
            )
            for command in commands
        ]
        try:
            yield children
        finally:
            for child in children:
                child.kill()
                child.wait(timeout=30)


def test_twenty_adds_at_once_store_twenty_tasks_with_twenty_ids(tmp_path: Path):
    # #27, its first acceptance criterion. Without the lock each child reads the
    # same list and the last save replaces the others: the issue's script kept
    # 13 of 20 tasks in one run of 2026-12-08, and 17, 16 and 14 in earlier
    # ones. Every ID must be its own too: two commands that read the same list
    # compute the same next ID.
    with _commands_at_once(
        tmp_path, [["add", f"task {number}"] for number in range(1, 21)]
    ) as children:
        for child in children:
            child.wait(timeout=60)

        assert [child.returncode for child in children] == [0] * 20

    tasks = load(tmp_path / "tasks.json")

    assert len(tasks) == 20
    assert {task.id for task in tasks} == set(range(1, 21))


def test_a_lock_holder_that_died_does_not_block_the_next_add(tmp_path: Path):
    # #27, its second acceptance criterion: a process that died while holding
    # the lock must not make the next command wait forever. The child takes the
    # lock through `locked` itself and is SIGKILLed while it holds it, the
    # hardest death a process can have. The add waits with a timeout, so a lock
    # the kernel never released fails the test instead of hanging the run.
    path = tmp_path / "tasks.json"
    code = (
        "import sys, time\n"
        "from pathlib import Path\n"
        "from task_tracker.infrastructure.locking import locked\n"
        "with locked(Path(sys.argv[1])):\n"
        "    print('ready', flush=True)\n"
        "    time.sleep(60)\n"
    )
    with subprocess.Popen(
        [sys.executable, "-c", code, str(path)],
        cwd=tmp_path,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
    ) as child:
        assert child.stdout is not None
        assert child.stdout.readline().strip() == "ready"
        child.kill()
        child.wait(timeout=30)

    with _commands_at_once(tmp_path, [["add", "task 1"]]) as children:
        children[0].wait(timeout=30)

        assert children[0].returncode == 0

    tasks = load(tmp_path / "tasks.json")

    # The lock file outlives its holder; the lock itself did not.
    assert [task.name for task in tasks] == ["task 1"]
    assert (tmp_path / ".tasks.json.lock").exists()


def test_list_takes_no_lock_and_creates_no_lock_file(tmp_path: Path):
    # #27: readers need no lock — `save` replaces the file in one step, so a
    # list is always read whole — and a read-only command should not leave a
    # lock file behind. Wrapping `_list` in the lock would fail this test.
    save([Task(1, "Buy milk")], tmp_path / "tasks.json")

    exit_code = main(["list"])

    assert exit_code == 0
    assert not (tmp_path / ".tasks.json.lock").exists()


def test_two_updates_at_once_keep_both_changes(tmp_path: Path):
    # #27 on `update`: the same read-modify-write window, so a concurrent update
    # replaces the other's change while both commands still report success. The
    # children start at the same moment, as in the `add` test above.
    save(
        [Task(1, "Buy milk"), Task(2, "File taxes")],
        tmp_path / "tasks.json",
    )

    with _commands_at_once(
        tmp_path,
        [
            ["update", "1", "--name", "Buy oat milk"],
            ["update", "2", "--name", "File taxes early"],
        ],
    ) as children:
        for child in children:
            child.wait(timeout=60)

        assert [child.returncode for child in children] == [0, 0]

    tasks = load(tmp_path / "tasks.json")

    assert {task.id: task.name for task in tasks} == {
        1: "Buy oat milk",
        2: "File taxes early",
    }


def test_delete_locks_the_list_between_its_last_read_and_its_save(
    project: Path, monkeypatch: pytest.MonkeyPatch
):
    # #27 wiring: the re-read after the prompt and the save that follows it must
    # happen under one hold of the lock, or an `add` stored between the two
    # reads is lost. The first read, which feeds the prompt, stays outside the
    # lock: holding one across a person was rejected in M6.
    _answer_with(monkeypatch, "y")
    save([_stored(1, "Buy milk")], project)
    events: list[str] = []

    def recording_load(path: Path) -> list[Task]:
        events.append("load")
        return load(path)

    def recording_save(tasks: list[Task], path: Path) -> None:
        events.append("save")
        save(tasks, path)

    @contextmanager
    def recording_locked(path: Path) -> Iterator[None]:
        events.append("lock")
        with locked(path):
            yield
        events.append("unlock")

    monkeypatch.setattr("task_tracker.cli.load", recording_load)
    monkeypatch.setattr("task_tracker.cli.save", recording_save)
    monkeypatch.setattr("task_tracker.cli.locked", recording_locked)

    exit_code = main(["delete", "1"])

    assert exit_code == 0
    assert events == ["load", "lock", "load", "save", "unlock"]
    assert not load(project)


def test_a_task_added_while_delete_asks_stays_when_the_answer_is_yes(
    tmp_path: Path,
):
    # M6's promise as a process test, and #27's window closed for `delete`: the
    # add below lands while the prompt waits, and the re-read under the lock
    # then sees it, so the answer "y" removes only the task that was shown.
    save([Task(1, "Buy milk")], tmp_path / "tasks.json")
    # The console script does the same: it passes the return value to sys.exit.
    # `-u` is what puts the prompt in the pipe at all: `input` writes it to a
    # stdout the test cannot promise is flushed, and a block-buffered pipe
    # would hold it until the process ends.
    code = "import sys, task_tracker; sys.exit(task_tracker.main(sys.argv[1:]))"
    with subprocess.Popen(
        [sys.executable, "-u", "-c", code, "delete", "1"],
        cwd=tmp_path,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    ) as deleter:
        # `read1` on the raw pipe, not `readline`: the prompt ends in a space,
        # not a newline, and readline waits for a line break that never comes.
        # read1 returns as soon as any bytes are there, which is all the test
        # needs to know the prompt is open.
        assert isinstance(deleter.stdout, io.BufferedReader)
        assert deleter.stdout.read1(256).startswith(b"Delete task 1: Buy milk?")

        with _commands_at_once(tmp_path, [["add", "New task"]]) as children:
            children[0].wait(timeout=60)

            assert children[0].returncode == 0

        if deleter.stdin is not None:
            deleter.stdin.write(b"y\n")
            deleter.stdin.close()
        deleter.wait(timeout=30)

    tasks = load(tmp_path / "tasks.json")

    assert [task.name for task in tasks] == ["New task"]
