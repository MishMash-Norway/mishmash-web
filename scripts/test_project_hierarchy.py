#!/usr/bin/env python3
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import validate_directory as directory


class ProjectHierarchyTests(unittest.TestCase):
    def project(self, slug, status="active", parent=""):
        path = directory.SITE_ROOT / "_directory" / "projects" / slug / "index.md"
        return {"path": path, "status": status, "parent": parent}

    def test_valid_parent(self):
        projects = {
            "parent": self.project("parent"),
            "child": self.project("child", parent="parent"),
        }
        self.assertEqual(directory.project_hierarchy_errors(projects), [])

    def test_self_parent_is_invalid(self):
        projects = {"self": self.project("self", parent="self")}
        found = directory.project_hierarchy_errors(projects)
        self.assertTrue(any("cannot name the project itself" in line for line in found))

    def test_unknown_parent_is_invalid(self):
        projects = {"child": self.project("child", parent="missing")}
        found = directory.project_hierarchy_errors(projects)
        self.assertTrue(any("unknown parent project" in line for line in found))

    def test_parent_cycle_is_invalid(self):
        projects = {
            "one": self.project("one", parent="two"),
            "two": self.project("two", parent="one"),
        }
        found = directory.project_hierarchy_errors(projects)
        self.assertTrue(any("cycle" in line for line in found))

    def test_invalid_status_is_reported(self):
        projects = {"project": self.project("project", status="paused")}
        found = directory.project_hierarchy_errors(projects)
        self.assertTrue(any("active or completed" in line for line in found))


if __name__ == "__main__":
    unittest.main()
