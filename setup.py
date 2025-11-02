"""
Setup configuration for the Habit Tracker application.
"""

try:
    from setuptools import setup, find_packages

    with open("README.md", "r", encoding="utf-8") as fh:
        long_description = fh.read()

    setup(
        name="habit-tracker",
        version="1.0.0",
        author="Diana Ceaicovschi",
        description="A command-line habit tracking application",
        long_description=long_description,
        long_description_content_type="text/markdown",
        packages=find_packages(),
        python_requires=">=3.7",
        entry_points={
            'console_scripts': [
                'habit-tracker=main:main',
            ],
        },
    )

except ImportError:
    print("setuptools is not available. This is optional for the project.")
    print("The application can still be run directly with: python main.py")