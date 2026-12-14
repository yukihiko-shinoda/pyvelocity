# Contributing

Contributions are welcome, and they are greatly appreciated! Every little bit
helps, and credit will always be given.

You can contribute in many ways:

## Types of Contributions

### Report Bugs

Report bugs at [GitHub Issues].

If you are reporting a bug, please include:

- Your operating system name and version.
- Any details about your local setup that might be helpful in troubleshooting.
- Detailed steps to reproduce the bug.

### Fix Bugs

Look through the GitHub issues for bugs. Anything tagged with "bug" and "help
wanted" is open to whoever wants to implement it.

### Implement Features

Look through the GitHub issues for features. Anything tagged with "enhancement"
and "help wanted" is open to whoever wants to implement it.

### Write Documentation

PyVelocity could always use more documentation, whether as part of the
official PyVelocity docs, in docstrings, or even on the web in blog posts,
articles, and such.

### Submit Feedback

The best way to send feedback is to file an issue at  [GitHub Issues].

If you are proposing a feature:

- Explain in detail how it would work.
- Keep the scope as narrow as possible, to make it easier to implement.
- Remember that this is a volunteer-driven project, and that contributions
  are welcome :)

<!-- markdownlint-disable no-trailing-punctuation -->
## Get Started!
<!-- markdownlint-enable no-trailing-punctuation -->

Ready to contribute? Here's how to set up `PyVelocity` for local development.

1. Fork the `pyvelocity` repo on GitHub.
2. Clone your fork locally:

   ```console
   git clone git@github.com:your_name_here/pyvelocity.git
   ```

3. Set up your local environment. You can use [docker-compose-python-development](https://github.com/yukihiko-shinoda/docker-compose-python-development) or install directly:

   ```console
   uv sync
   ```

4. Create a branch for local development:

   ```console
   git checkout -b name-of-your-bugfix-or-feature
   ```

   Now you can make your changes locally.

5. When you're done making changes,
   check that your changes pass linters and tests:

   ```console
   uv run inv style --check
   uv run inv lint
   uv run inv lint.deep
   uv run inv test.all
   ```

6. Commit your changes and push your branch to GitHub:

   ```console
   git add .
   git commit -m "Your detailed description of your changes."
   git push origin name-of-your-bugfix-or-feature
   ```

7. Submit a pull request through the GitHub website.

## Pull Request Guidelines

Before you submit a pull request, check that it meets these guidelines:

1. The pull request should include tests.
2. If the pull request adds functionality, the docs should be updated. Put
   your new functionality into a function with a docstring, and add the
   feature to the list in README.md.

## Tips

To run a subset of tests:

```console
uv run pytest tests/test_pyvelocity.py
```

## Supporting a New Python Version

A reminder for the maintainers, for each October when a new Python version is released.
The `requires-python` check expects projects to support `LATEST_PYTHON_VERSION`, so updating it
makes PyVelocity recommend the new version.
Until then, the `classifiers` check still accepts classifiers for versions newer than the constant,
so projects that support the new version early are not reported.

Update the following all places:

1. `LATEST_PYTHON_VERSION` in `pyvelocity/constants.py`
2. The `Programming Language :: Python :: 3.X` classifier in `pyproject.toml`
3. `support-python-versions` in `.github/workflows/test.yml`
4. Tests and test resources that expect the previous latest version
   (search `tests/` for the previous version, e.g. `3.15`)

## Deploying

A reminder for the maintainers on how to deploy.
Make sure all your changes are committed.
Then run:

```console
bump2version patch # possible: major / minor / patch
git push
git push --tags
```

GitHub Actions will then deploy to PyPI if tests pass.

[GitHub Issues]: https://github.com/yukihiko-shinoda/pyvelocity/issues
