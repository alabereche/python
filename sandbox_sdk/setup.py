"""
Setup script for the Sandbox SDK.
"""

from setuptools import setup, find_packages

setup(
    name="sandbox-sdk",
    version="1.0.0",
    description="SDK for Python App Sandbox",
    packages=find_packages(),
    install_requires=[
        "requests>=2.31.0",
    ],
    python_requires=">=3.10",
)