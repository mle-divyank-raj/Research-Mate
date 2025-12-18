"""
setup.py
Classic setup file for backward compatibility
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding="utf-8")

# Read requirements
def read_requirements(filename):
    with open(filename, 'r', encoding='utf-8') as f:
        return [line.strip() for line in f if line.strip() and not line.startswith('#')]

setup(
    name="colpali-pdf-rag",
    version="0.1.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="Easy-to-use PDF RAG library using ColPali and ColQwen2 with extensible LLM support",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/colpali-pdf-rag",
    project_urls={
        "Bug Tracker": "https://github.com/yourusername/colpali-pdf-rag/issues",
        "Documentation": "https://colpali-pdf-rag.readthedocs.io",
        "Source Code": "https://github.com/yourusername/colpali-pdf-rag",
    },
    packages=find_packages(exclude=["tests", "tests.*", "examples", "examples.*", "docs", "docs.*"]),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    python_requires=">=3.8",
    install_requires=read_requirements("requirements.txt"),
    extras_require={
        "dev": read_requirements("requirements-dev.txt"),
        "openai": ["openai>=1.0.0"],
        "gemini": ["google-generativeai>=0.3.0"],
        "grok": ["openai>=1.0.0"],  # Grok uses OpenAI-compatible API
        "local": ["transformers>=4.30.0", "accelerate>=0.20.0", "bitsandbytes>=0.41.0"],
        "all": [
            "openai>=1.0.0",
            "google-generativeai>=0.3.0",
            "transformers>=4.30.0",
            "accelerate>=0.20.0",
            "bitsandbytes>=0.41.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "colpali-rag=colpali_rag.cli:main",
        ],
    },
    include_package_data=True,
    zip_safe=False,
    keywords=[
        "rag",
        "pdf",
        "colpali",
        "retrieval",
        "document-ai",
        "llm",
        "openai",
        "gemini",
        "llama",
        "question-answering",
        "information-retrieval",
    ],
)


# ============================================================================
# pyproject.toml
# Modern Python package configuration
# ============================================================================

"""
[build-system]
requires = ["setuptools>=61.0", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "colpali-pdf-rag"
version = "0.1.0"
description = "Easy-to-use PDF RAG library using ColPali and ColQwen2 with extensible LLM support"
readme = "README.md"
requires-python = ">=3.8"
license = {text = "MIT"}
authors = [
    {name = "Your Name", email = "your.email@example.com"}
]
maintainers = [
    {name = "Your Name", email = "your.email@example.com"}
]
keywords = [
    "rag",
    "pdf",
    "colpali",
    "retrieval",
    "document-ai",
    "llm",
    "openai",
    "gemini",
    "llama",
]
classifiers = [
    "Development Status :: 3 - Alpha",
    "Intended Audience :: Developers",
    "Intended Audience :: Science/Research",
    "License :: OSI Approved :: MIT License",
    "Operating System :: OS Independent",
    "Programming Language :: Python :: 3",
    "Programming Language :: Python :: 3.8",
    "Programming Language :: Python :: 3.9",
    "Programming Language :: Python :: 3.10",
    "Programming Language :: Python :: 3.11",
    "Programming Language :: Python :: 3.12",
    "Topic :: Scientific/Engineering :: Artificial Intelligence",
]

dependencies = [
    "torch>=2.0.0",
    "transformers>=4.30.0",
    "Pillow>=9.0.0",
    "pdf2image>=1.16.0",
    "numpy>=1.21.0",
    "colpali-engine>=0.1.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0.0",
    "pytest-cov>=3.0.0",
    "pytest-asyncio>=0.21.0",
    "black>=22.0.0",
    "flake8>=4.0.0",
    "mypy>=0.950",
    "isort>=5.10.0",
    "sphinx>=4.0.0",
    "sphinx-rtd-theme>=1.0.0",
    "pre-commit>=2.20.0",
]
openai = ["openai>=1.0.0"]
gemini = ["google-generativeai>=0.3.0"]
grok = ["openai>=1.0.0"]
local = [
    "transformers>=4.30.0",
    "accelerate>=0.20.0",
    "bitsandbytes>=0.41.0",
]
all = [
    "openai>=1.0.0",
    "google-generativeai>=0.3.0",
    "transformers>=4.30.0",
    "accelerate>=0.20.0",
    "bitsandbytes>=0.41.0",
]

[project.urls]
Homepage = "https://github.com/yourusername/colpali-pdf-rag"
Documentation = "https://colpali-pdf-rag.readthedocs.io"
Repository = "https://github.com/yourusername/colpali-pdf-rag"
Issues = "https://github.com/yourusername/colpali-pdf-rag/issues"
Changelog = "https://github.com/yourusername/colpali-pdf-rag/blob/main/CHANGELOG.md"

[project.scripts]
colpali-rag = "colpali_rag.cli:main"

[tool.setuptools]
packages = ["colpali_rag"]

[tool.setuptools.package-data]
colpali_rag = ["py.typed"]

[tool.black]
line-length = 100
target-version = ['py38', 'py39', 'py310', 'py311']
include = '\.pyi?$'
exclude = '''
/(
    \.git
  | \.venv
  | \.eggs
  | \.tox
  | build
  | dist
)/
'''

[tool.isort]
profile = "black"
line_length = 100
skip_gitignore = true
known_first_party = ["colpali_rag"]

[tool.mypy]
python_version = "3.8"
warn_return_any = true
warn_unused_configs = true
disallow_untyped_defs = false
ignore_missing_imports = true

[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = "test_*.py"
python_functions = "test_*"
addopts = "-v --strict-markers --cov=colpali_rag --cov-report=html --cov-report=term"
markers = [
    "slow: marks tests as slow (deselect with '-m \"not slow\"')",
    "gpu: marks tests that require GPU",
    "integration: marks integration tests",
]

[tool.coverage.run]
source = ["colpali_rag"]
omit = [
    "*/tests/*",
    "*/examples/*",
]

[tool.coverage.report]
exclude_lines = [
    "pragma: no cover",
    "def __repr__",
    "raise AssertionError",
    "raise NotImplementedError",
    "if __name__ == .__main__.:",
    "if TYPE_CHECKING:",
    "@abstractmethod",
]
"""

