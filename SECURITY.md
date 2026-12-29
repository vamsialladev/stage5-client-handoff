# Security

This is a read-only page over saved files. It has no key, no database, no sign-in, no upload and no form that stores anything.
It calls no AI model, so prompt injection does not apply to it.

| Risk | Control | Test |
|---|---|---|
| A figure is typed in, not measured | the page shows the stored value, and a typed value that differs fails the build | `test_every_figure_reads_what_is_published` |
| A saved file is changed by hand | every report is rebuilt from the copied source files and compared | `test_the_reports_are_what_the_source_files_give` |
| A copied source file is changed | its SHA-256 is written down and compared | `test_the_source_files_are_unchanged_copies` |
| The page starts to write, or to call something | the code is searched for it | `test_the_explorer_only_reads` |
| A secret is committed | gitleaks over the whole history in CI | the "Secret scan" job |

**What this does not prove.** The checks show that the page says what the files say. They do not show that the files are right about the
world. No outside person has reviewed this repository.

## Dependencies

Only Streamlit. CI runs `pip-audit`. **One known finding is accepted: CVE-2026-137940 in Pillow**, which Streamlit installs. It can crash
a program that does image arithmetic on a crafted TIFF file. This page opens no images and takes no uploads. CI ignores this one ID only.
Remove the exception when a fixed Pillow is out.

## Reporting a problem

Please use GitHub's private vulnerability report, on this repository's Security tab, rather than an open issue.
