"""Setup script for CASPER package."""

from setuptools import setup, find_packages

# Read README for long description
with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="casper-bio",
    use_scm_version=True,
    setup_requires=["setuptools_scm"],
    packages=find_packages(),
    include_package_data=True,
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/nishhc/CASPER",
    project_urls={
        "Bug Tracker": "https://github.com/nishhc/CASPER/issues",
        "Documentation": "https://github.com/nishhc/CASPER/blob/main/README.md",
        "Source Code": "https://github.com/nishhc/CASPER",
    },
)