# Capability 002: File Names

Summary: Turns a document's Title into a File Name that is safe on common computers and not yet taken in a given folder, so that a Caller can save the document there. It keeps the Title's letter case, joins its parts with underscores, and adds a number when the name is taken.

## Goals
- A Caller gets a readable File Name from a Title and a folder with one function call.
- A Caller can save a file under the File Name on Windows, macOS and Linux.
- A Caller who saves under the File Name, with any extension, doesn't replace a file that was in the folder when the function looked.

## Non-goals
- Creating the file, or holding the name for the Caller. Two calls with no file saved in between can give the same File Name.
- Choosing, checking or adding an extension, such as `.pdf`.
- Letting a Caller choose the separator, the length limit or the form of the number.

## User journey
1. **Caller** passes a document's Title and the folder where the document will go.
2. **Caller** gets back a File Name in the Title's own letter case, with underscores between its parts → AC1
3. **Caller** adds an extension and saves the document in the folder under that name.

**Alternatives and failures**
- When the Title is long, the **Caller** gets a File Name made from the start of the Title → AC2
- When the Title has no letters or digits, the **Caller** gets a `ValueError` → AC3
- When the name is taken in the folder, the **Caller** gets a File Name with a number at its end → AC4, AC5
- When Windows reserves the name, the **Caller** gets a File Name with a number at its end → AC6
- When the folder can't be read, the **Caller** gets an `OSError` → AC7

## Requirements & acceptance criteria

### AC1 — The Title's letter case is kept and underscores join its parts
- **Given** a Title with letters or digits
- **When** the Caller asks for a File Name in a folder where no name is taken
- **Then** the File Name is what the Title Joiner makes from the Title in its own letter case, with an underscore as the separator and the length limit in AC2

### AC2 — A File Name has at most 50 characters before its number
- **Given** a Title that is too long for a File Name of 50 characters
- **When** the Caller asks for a File Name
- **Then** the Title Joiner shortens it to at most 50 characters
- **And** a number that AC4 or AC6 adds comes after those characters and doesn't count towards the 50

### AC3 — A Title with no letters or digits is refused
- **Given** a Title for which the Title Joiner gives an empty result
- **When** the Caller asks for a File Name
- **Then** the Caller gets a `ValueError` whose message starts with `No File Name for this Title:`
- **And** the rest of the message says that the Title has no letters or digits

### AC4 — A taken name gets the lowest free number
- **Given** a folder that holds a file or a folder with the name that AC1 and AC2 give, with any extension or none
- **When** the Caller asks for a File Name
- **Then** the File Name is that name, an underscore and a number
- **And** the number is the lowest one, from 2 up, that gives a name not taken in the folder

### AC5 — Letter case and the way accents are stored don't make a name free
- **Given** a folder that holds a name which differs from the one that AC1 and AC2 give only in letter case, in how the computer stores the same accented letter, or in both
- **When** the Caller asks for a File Name
- **Then** the name that AC1 and AC2 give counts as taken, as in AC4
- **And** a name with a number is compared in the same way

### AC6 — A name that Windows reserves counts as taken
- **Given** a Title that gives a name Windows keeps for devices, such as `CON` or `com1`, in any letter case
- **When** the Caller asks for a File Name
- **Then** the name counts as taken in every folder, as in AC4

### AC7 — A folder that can't be read gives an error
- **Given** a folder that doesn't exist, isn't a folder or can't be read
- **When** the Caller asks for a File Name with a Title that has letters or digits
- **Then** the Caller gets the `OSError` that Python gives for it, such as `FileNotFoundError`

## Decisions
- **D1 — The function is `file_name(title: str, folder: Path) -> str`.** Chosen over `unique_file_name`, because the folder parameter already says what the name is compared with. Chosen over taking a list of names, because the Caller would then have to read the folder. **Assumed (headless)**
- **D2 — A File Name has no extension, and a name in the folder is compared without its own.** `Report.pdf` in the folder means that `Report` is taken. Chosen over a parameter for the extension, because the File Name then stays free with whatever extension the Caller adds, and there is no extension to check. The cost is that `Report.docx` can't sit next to `Report.pdf`: the second Title `Report` gives `Report_2`. **Assumed (headless)**
- **D3 — The extension of a name in the folder starts at its first dot.** `Report.tar.gz` means that `Report` is taken. Chosen over the last dot, because a File Name never has a dot, so everything from the first dot on can only be an extension. **Assumed (headless)**
- **D4 — The number is added after an underscore and starts at 2.** The second `Report` is `Report_2`. Chosen over `Report_1`, because the number then says which one it is. Chosen over a date or random characters, because a short number is easier to read. **Assumed (headless)**
- **D5 — Names that differ only in letter case, or in how an accent is stored, count as the same on every computer.** Chosen over following the rules of the disk the folder is on, because Windows and macOS usually treat such names as one file, and a folder may be copied to such a computer later. **Assumed (headless)**
- **D6 — A name that Windows reserves gets a number.** Chosen over a `ValueError`, because `Con` is a fair Title. Chosen over leaving it as it is, because a File Name must work on every common computer. The number is the change a Caller already knows from taken names. **Assumed (headless)**
- **D7 — The limit is 50 characters, the same as for a Slug, and the number comes on top.** Chosen over the 255 bytes that most disks allow, because 50 characters take at most 200 bytes, which leaves room for the number and the extension without counting bytes. Chosen over counting the number in the 50, because the start of the name then stays the same for every number. **Assumed (headless)**
- **D8 — A Title with no letters or digits raises a `ValueError`.** Chosen over a stand-in such as `untitled`, because the File Name would not name the document, and Slugs refuse the same Titles. **Assumed (headless)**
- **D9 — A folder that can't be read raises Python's own `OSError`.** Chosen over treating a missing folder as an empty one, because saving there would fail anyway, and the error shows a mistyped folder early. **Assumed (headless)**
- **D10 — The function only reads the folder.** Chosen over creating an empty file to hold the name, because a Caller who asks for a name doesn't expect a change on the disk. A Caller who saves from several programs at once can open the file with Python's `x` mode, which refuses to replace a file. **Assumed (headless)**

## Implementation

**Components used:** [Title Joiner](../components/title-joiner.md)

`file_name(title: str, folder: Path) -> str` lives in `textkit/__init__.py`, next to `slugify`. It uses `os`, `pathlib` and `unicodedata` from the standard library.

1. It calls `join_title(title, "_", 50)`. If the result is empty, it raises `ValueError("No File Name for this Title: it has no letters or digits")`.
2. It lists the folder with `os.listdir` and takes the part of each name before its first dot.
3. It puts each of those parts in a form for comparing: Unicode's decomposed form (NFD), then `str.casefold()`, then Unicode's composed form (NFC). The set of these, together with the reserved names in the same form, is the set of taken names.
4. It returns the result of step 1 if its form for comparing is not in the set. Otherwise it tries the result with `_2`, `_3` and so on, and returns the first one that is not.

The reserved names are `CON`, `PRN`, `AUX`, `NUL`, and `COM` and `LPT` each followed by one of `1` to `9`, `¹`, `²` or `³`.

**Risks**
- `¹`, `²` and `³` count as digits for the Title Joiner, so a Title such as `COM²` does reach the reserved names.
- The form for comparing needs a Unicode form on both sides of `casefold()`. NFD comes before it, because `casefold()` can turn an accent into a letter (the Greek `U+0345`), and the accents must be in a fixed order by then. NFC comes after it, because `casefold()` can split a letter from its accent.
- A test on macOS or Windows can't put both `Report` and `report` in one folder. Each test for AC5 needs only one of them.

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | `tests/test_file_name.py` | `file_name` in `textkit/__init__.py` |
| AC2 | `tests/test_file_name.py` | `file_name` in `textkit/__init__.py` |
| AC3 | `tests/test_file_name.py` | `file_name` in `textkit/__init__.py` |
| AC4 | `tests/test_file_name.py` | `file_name` in `textkit/__init__.py` |
| AC5 | `tests/test_file_name.py` | `file_name` in `textkit/__init__.py` |
| AC6 | `tests/test_file_name.py` | `file_name` in `textkit/__init__.py` |
| AC7 | `tests/test_file_name.py` | `file_name` in `textkit/__init__.py` |
