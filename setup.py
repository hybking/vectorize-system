#!/usr/bin/env python3
from setuptools import setup, find_packages

setup(
    name="vectorize-system",
    version="1.0.0",
    description="对话记录向量化系统",
    author="Vectorize System",
    author_email="vectorize@openclaw.ai",
    packages=find_packages(),
    install_requires=[
        'requests>=2.28.0',
    ],
    entry_points={
        'console_scripts': [
            'vectorize=src.session_vectorizer:main',
            'vsearch=src.unified_search:main',
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
)
