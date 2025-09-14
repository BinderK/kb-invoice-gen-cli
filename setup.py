#!/usr/bin/env python3
"""
Setup script for KB Invoice Generator CLI
"""

from setuptools import setup, find_packages

with open("requirements.txt", "r") as f:
    requirements = [line.strip() for line in f if line.strip() and not line.startswith("#")]

setup(
    name="kb-invoice-gen",
    version="1.0.0",
    description="A simple CLI tool for generating professional invoices for freelancers",
    author="Kevin Binder",
    packages=find_packages(),
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "kb-invoice=src.main:main",
        ],
    },
    python_requires=">=3.7",
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: End Users/Desktop",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
)
