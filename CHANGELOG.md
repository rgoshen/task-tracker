# Changelog

## [0.7.0] - 2026-12-25

### Added

- add JSON output for list and show
- filter and search in list
- add JSON output for show
- mention the list filters in the help summary
- add JSON output for list
- filter and search in list
- filter tasks by priority, status, due, and text

### Fixed

- name the scope when a filtered list hides done matches

## [0.6.0] - 2026-12-25

### Added

- add task descriptions and show command
- show every field of one task
- set and clear task descriptions
- update descriptions and read legacy records

## [0.5.0] - 2026-12-17

### Added

- add version reporting and a done shortcut
- add a done shortcut
- bundle version metadata
- report the installed version

### Fixed

- keep the version output on the write contract
- keep the smoke checks CRLF-proof
- read the installed version only when asked

## [0.4.0] - 2026-12-17

### Added

- ship installers and a Homebrew formula
- ship installers and a Homebrew formula

### Fixed

- retry a refused file swap on Windows
- retry a refused file swap on Windows

## [0.3.0] - 2026-12-16

### Added

- add dispatch workflow to cut release branches
- add pyinstaller one-file build script
- reject past due dates on add
- reject past due dates on add
- show tasks in six-column tables
- clarify names and enum input

### Fixed

- check out the tag and expect aarch64 on Linux ARM
- satisfy CI lint checks

## [0.2.0] - 2026-12-12

### Added

- lock the list file across a read and a write
- M7 global list
- report a missing home directory in one line
- refuse --dir together with --global
- refuse an empty --dir
- refuse a --dir whose ~ cannot be expanded
- expand ~ in --dir
- add --dir to choose the directory of the list
- add --global to use the list in the home directory
- M6 delete
- delete only the task that was confirmed
- refuse a delete that names no task or gets no answer
- add the delete command
- M5 update
- describe every update argument in its help
- refuse an update that names no task or no change
- add the update command
- add Task.update
- M4 list --all
- say no tasks when list --all finds none
- add the -a short flag for list --all
- add list --all
- M3 add and list commands
- report errors without a traceback
- add the list command
- add the add command
- M2 save and load tasks
- write the task file atomically
- reject a corrupt task file
- save and load tasks
- add Task.restore for stored records
- M1 task model, pytest, and test CI
- enforce the full timeline from created to done
- keep start and stop inside the task's timeline
- stamp created and updated in the model
- default and bound the date completed of a DONE task
- normalize every datetime to one form
- add Task model

### Fixed

- make the shared test utilities import-mode independent
- M10 lock the task list across concurrent commands
- hold the lock across delete's save
- hold the lock across update
- hold the lock across add
- create the list's directory for its owner only
- refuse a relative home directory
- look up the home directory in one place
- read the file that save writes
- flush or discard standard output when a command ends in an error
- start the no-answer error on its own line on a terminal
- treat undecodable input as no answer and stop catching RuntimeError
- raise AssertionError in the never-asked input double
- keep the input replacements free of unused arguments
- read the update ID as plain digits of 1 or more
- leave the file alone when an update changes nothing
- keep update working when the clock is behind the stored time
- fail loudly on a done task without a date completed
- name --all in the help for list
- escape bidirectional controls
- escape the error line like the output
- say nothing when standard output is closed
- discard standard output after any failed write
- escape control characters and unencodable text on output
- keep output failures out of the data-error path
- reject text that UTF-8 cannot hold
- report every bad due date as one exit 2 error
- list the valid priorities in the error
- turn every corrupt-file shape into a ValueError
- save through a symlink and keep the file's mode
- write real UTF-8 text and whole-second dates
- refuse to save what load would reject
- stop checking stored stamps against the clock
- reject null timestamps and IDs below 1
- share one clock reading across a new task's timestamps
- make fields after name keyword-only
- reject aware datetimes and a date completed on open tasks
- normalize the name and coerce status and priority
