import os
import unittest

# List of tests to execute
tests = [
    "test_investment_entities.py",
    "test_dashboard.py",
    "test_database.py",
    "test_analysis.py"
]

# Tests execution
for test in tests:
    suite = unittest.defaultTestLoader.discover(
        os.path.join(os.getcwd(), '..', 'tests'), pattern=test
    )
    runner = unittest.TextTestRunner()
    runner.run(suite)