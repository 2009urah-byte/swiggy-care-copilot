# Capstone Submission Checklist

## Repository and Git
- [ ] Repository is public.
- [ ] All final work is pushed to the main branch.
- [ ] Git history contains at least 15 descriptive commits.
- [ ] Commit messages explicitly cover Parts A, B, C, D, E and F.
- [ ] No API keys, passwords or other secrets are committed.

## Project deliverables
- [ ] README includes Overview, Setup, How to reproduce, Repository layout and Versions used.
- [ ] Parts A-F code, data, models and Markdown reports are included.
- [ ] Raw data files are committed.
- [ ] Model artifacts and model registry are included.
- [ ] API examples, invalid requests and timings are documented in docs/api_log.md.
- [ ] Responsible AI considerations and monitoring signals are documented in README.

## Final verification
Run from the repository root:

    git branch --show-current
    git status
    git log -16 --oneline
    python -m unittest discover -s tests -v

Submit the single public GitHub repository link pointing to main.
