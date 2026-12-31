# Capability 002: File Names

Summary: Turns a Document Title into a File Name that is safe on common systems and not yet taken in a folder, for a Caller who saves documents. It covers the letter case, the underscores between the parts, the number added when a name is taken, and which Document Titles are refused.

**Components used:** [Text Cleaner](../components/text-cleaner.md)

## Goals
- **Outcome:** a **Caller** can save a document under a readable name made from its **Document Title**, without replacing another file in the folder. **Without it:** each **Caller** writes their own rules for symbols and for names that are taken, and what that costs them is not known. **Measured by:** not measured, because `textkit` collects no data about its use.

## Non-goals
- Reading the folder or creating the file. The **Caller** passes in the names that are in the folder, and saves the document.
- Guarding against a file that someone else adds after the **Caller** listed the folder. A **Caller** who shares the folder with others can create the file in a way that fails if it exists, such as Python's `open` with mode `"x"`.
- Choosing or checking an extension, such as ".pdf". The **Caller** adds it.
- Rewriting letters in another alphabet, such as "北京" as "Beijing".

## User journey
1. The **Caller** lists the names in the folder where the document will go.
2. The **Caller** passes the **Document Title**, such as "Q3 Report: Müller & Söhne", and those names to `file_name`, and gets back the **File Name** "Q3_Report_Müller_Söhne". → AC1, AC2, AC3
3. The **Caller** adds an extension if they want one, and saves the document under that name.

**Alternatives and failures**
- When the folder already has a file with that name, whatever its extension, the **Caller** gets a **File Name** with a number at the end, such as "Q3_Report_Müller_Söhne_2". → AC3, AC4
- When Windows reserves the name for a device, the **Caller** gets a **File Name** with a number at the end, such as "Con_2". → AC4, AC5
- When the **Text Cleaner** refuses the **Document Title**, the **Caller** gets a `ValueError` and no **File Name**. → AC6

## Requirements & acceptance criteria

### AC1 — The letter case is kept
- **Given** a **Document Title** that the **Text Cleaner** doesn't refuse
- **When** the **Caller** calls `file_name` with it
- **Then** the **File Name** is what the **Text Cleaner** makes of the **Document Title** in its own letter case, followed by a number only where AC4 adds one

### AC2 — Underscores join the parts
- **Given** a **Document Title** that gives more than one run of letters and digits
- **When** the **Caller** calls `file_name` with it
- **Then** the separator between them in the **File Name** is an underscore

### AC3 — A File Name is not taken in the folder
- **Given** the names that are in the folder
- **When** the **Caller** calls `file_name` with a **Document Title** and those names
- **Then** the **File Name** differs from the part of each of those names before its first full stop, or from the whole name if it has none, in more than letter case and how Unicode stores an accented letter

### AC4 — A number makes a taken name free
- **Given** a **Document Title** whose name without a number is ruled out by AC3 or AC5
- **When** the **Caller** calls `file_name` with it
- **Then** the **File Name** ends with an underscore and the smallest whole number, from 2 up, that gives a name neither rules out

### AC5 — A name that Windows reserves is never given
- **Given** a **Document Title** that would give a name Windows reserves for a device, in any letter case: `CON`, `PRN`, `AUX`, `NUL`, or `COM` or `LPT` followed by one of the digits 1 to 9, `¹`, `²` or `³`
- **When** the **Caller** calls `file_name` with it
- **Then** the **File Name** is not that name

### AC6 — A Document Title that can't be cleaned is refused
- **Given** a **Document Title** that the **Text Cleaner** refuses
- **When** the **Caller** calls `file_name` with it
- **Then** it raises a `ValueError` whose message gives the reason: there are no letters or digits, or the first **Word** is too long and the limit is 50 characters

## Decisions
- **D1 — The Caller passes in the names that are in the folder.** Chosen over passing the folder and having `file_name` read it, because the constitution says that public functions read no files. Python's `os.listdir` gives these names. **Assumed (headless)**
- **D2 — The names are always asked for, even when the folder is empty.** Chosen over making them optional, because a **Caller** who forgot them could replace a file without any warning. **Assumed (headless)**
- **D3 — A File Name has no extension, and a name is taken whatever extension it has.** So "Report.pdf" in the folder makes "Report" taken. Chosen over asking for the extension, because the **File Name** then stays free with any extension the **Caller** adds. The cost is a number that isn't always needed, such as for "Report.docx" next to "Report.pdf". **Assumed (headless)**
- **D4 — The extension starts at the first full stop.** Chosen over the last one, because a **Caller** may add an extension with two parts, such as ".tar.gz". **Assumed (headless)**
- **D5 — Names that differ only in letter case, or in how Unicode stores an accented letter, count as the same.** Letter case is compared with Python's `str.casefold`. Chosen over an exact comparison, because Windows and macOS usually treat such names as one file. The cost is a number that some systems, such as Linux, don't need. **Assumed (headless)**
- **D6 — The number starts at 2 and follows an underscore.** Chosen over starting at 1, because the file that has the name already is the first, and over "Report (2)", because brackets and spaces are symbols that a **File Name** doesn't have. **Assumed (headless)**
- **D7 — The number comes on top of the 50 characters of the Text Cleaner.** Chosen over dropping a **Word** to make room, because the name stays recognisable and the **Text Cleaner**'s limit leaves room for a number and an extension. **Assumed (headless)**
- **D8 — A name that Windows reserves gets a number, on every system.** Chosen over refusing it, because the **Caller** still gets a readable name, and over checking the system in use, because files move between systems. **Assumed (headless)**
- **D9 — The function is called `file_name`.** Chosen over `title_to_file_name`, because it is shorter and says what the **Caller** gets. **Assumed (headless)**
