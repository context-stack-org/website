"""Check the order of public AI addresses independently of host path comparison."""
from pathlib import PureWindowsPath
from unittest import TestCase, main

from build_manusmriti import OUTPUT, SITE, assistant_files, assistant_headers


class WindowsDirectory(PureWindowsPath):
    """Use a fixed, deliberately unordered set of Windows paths on any runner."""

    def rglob(self, pattern):
        return (WindowsFile(self / name) for name in
                ["sheets/a.json", "manusmriti.md", "START_FOR_AI.md", "sheets/Z.json"])


class WindowsFile(PureWindowsPath):
    def is_file(self):
        return True


class ArtifactOrderTest(TestCase):
    def test_windows_paths_sort_as_public_addresses(self):
        directory = WindowsDirectory("C:/assets")
        self.assertEqual(
            [p.relative_to(directory).as_posix() for p in assistant_files(directory)],
            ["START_FOR_AI.md", "manusmriti.md", "sheets/Z.json", "sheets/a.json"],
        )

    def test_listing_and_headers_use_the_same_order(self):
        prefix = "/manusmriti/ai/"
        headers = [line for line in assistant_headers() if line.startswith(prefix)]
        listing = (OUTPUT / "ai-files.txt").read_text(encoding="utf-8").splitlines()[4:]
        self.assertEqual(headers[0], prefix + "START_FOR_AI.md")
        self.assertEqual(headers, sorted(headers))
        self.assertEqual(listing, [SITE + address for address in headers])


if __name__ == "__main__":
    main()
