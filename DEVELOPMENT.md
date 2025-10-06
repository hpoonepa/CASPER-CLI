# CASPER Package Development Guide

## Development Setup

### Clone and Install in Development Mode
```bash
git clone https://github.com/nishhc/CASPER.git
cd CASPER
pip install -e ".[dev]"
```

### Running Tests
```bash
# Run the installation test
./test_installation.sh

# Run unit tests (when available)
pytest tests/

# Run with coverage
pytest --cov=casper tests/
```

## Building and Distribution

### Building the Package
```bash
# Install build tools
pip install build twine

# Build the package
python -m build

# This creates files in dist/:
# - casper_bio-0.1.0-py3-none-any.whl (wheel)
# - casper_bio-0.1.0.tar.gz (source distribution)
```

### Publishing to PyPI

#### Test PyPI (recommended first)
```bash
# Upload to Test PyPI
python -m twine upload --repository testpypi dist/*

# Install from Test PyPI to verify
pip install --index-url https://test.pypi.org/simple/ casper-bio
```

#### Production PyPI
```bash
# Upload to PyPI
python -m twine upload dist/*
```

## Release Checklist

1. **Update Version**
   - Update version in `pyproject.toml`
   - Update version in `casper/__init__.py`

2. **Update Documentation**
   - Update `README.md` with new features
   - Update `CHANGELOG.md` (if exists)

3. **Test Thoroughly**
   - Run `./test_installation.sh`
   - Test CLI commands manually
   - Test Python API

4. **Build and Test Package**
   - Build package: `python -m build`
   - Test installation from wheel: `pip install dist/casper_bio-*.whl`

5. **Create Git Tag**
   ```bash
   git tag v0.1.0
   git push origin v0.1.0
   ```

6. **Publish**
   - Upload to Test PyPI first
   - Test installation from Test PyPI
   - Upload to production PyPI

## Package Structure

```
CASPER/
├── casper/                 # Main package
│   ├── __init__.py        # Package initialization
│   ├── cli.py             # Command-line interface
│   ├── utils/             # Utility modules
│   ├── set_generation/    # Primer generation
│   └── ranking/           # Ranking algorithms
├── pyproject.toml         # Package configuration
├── setup.py              # Setuptools configuration
├── MANIFEST.in           # Include additional files
├── README.md             # Documentation
├── LICENSE               # License file
└── test_installation.sh  # Installation test script
```

## Adding New Commands

To add a new CLI command:

1. **Add function to `casper/cli.py`**:
   ```python
   def new_command():
       parser = argparse.ArgumentParser(description="New command description")
       # Add arguments
       # Implement functionality
   ```

2. **Add entry point to `pyproject.toml`**:
   ```toml
   [project.scripts]
   casper-new = "casper.cli:new_command"
   ```

3. **Test the new command**:
   ```bash
   pip install -e .
   casper-new --help
   ```

## Configuration

Default configuration is defined in `casper/cli.py` in the `load_config()` function.
Users can override defaults with a `config.ini` file:

```ini
[FEATURES]
MIN_PRIMER_LENGTH = 18
MAX_PRIMER_LENGTH = 25
# ... other parameters
```