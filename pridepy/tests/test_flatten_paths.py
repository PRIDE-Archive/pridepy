"""Tests for flatten_relative_paths: collapsing dataset-relative paths to flat,
de-duplicated basenames for download into a single output folder."""
from unittest import TestCase

from pridepy.download.util import flatten_relative_paths


class TestFlattenRelativePaths(TestCase):
    def test_distinct_basenames_are_kept_unchanged(self):
        assert flatten_relative_paths(
            ["raw/a.raw", "ccms_peak/b.mzML", "search/c.mzid"]
        ) == ["a.raw", "b.mzML", "c.mzid"]

    def test_colliding_basenames_get_numeric_suffixes(self):
        # raw/a/run.raw and raw/b/run.raw both collapse to run.raw.
        result = flatten_relative_paths(["raw/a/run.raw", "raw/b/run.raw"])
        assert result == ["run.raw", "run_1.raw"]

    def test_suffix_assignment_is_deterministic_by_sorted_source_path(self):
        # First by sorted source path keeps the bare name regardless of input
        # order, so re-runs (any order) map a given source to the same name.
        forward = flatten_relative_paths(["raw/b/run.raw", "raw/a/run.raw"])
        # Input order preserved in output; "raw/a/run.raw" (sorts first) -> run.raw
        assert forward == ["run_1.raw", "run.raw"]

    def test_output_is_positionally_aligned_with_input(self):
        names = flatten_relative_paths(["x/dup.txt", "y/uniq.txt", "z/dup.txt"])
        assert names == ["dup.txt", "uniq.txt", "dup_1.txt"]

    def test_multi_dot_extension_suffix_before_last_extension(self):
        result = flatten_relative_paths(["a/data.tar.gz", "b/data.tar.gz"])
        assert result == ["data.tar.gz", "data.tar_1.gz"]

    def test_files_without_extension_get_plain_suffix(self):
        result = flatten_relative_paths(["a/README", "b/README"])
        assert result == ["README", "README_1"]

    def test_leading_slash_is_stripped(self):
        assert flatten_relative_paths(["/raw/a.raw"]) == ["a.raw"]

    def test_generated_suffix_skips_existing_literal_basename(self):
        # Literal x_1.raw after colliding x.raw in sorted order.
        forward = flatten_relative_paths(["a/x.raw", "b/x.raw", "c/x_1.raw"])
        assert forward == ["x.raw", "x_2.raw", "x_1.raw"]

        # Same mapping when input order is reversed.
        reversed_result = flatten_relative_paths(["c/x_1.raw", "b/x.raw", "a/x.raw"])
        assert reversed_result == ["x_1.raw", "x_2.raw", "x.raw"]

        # Literal x_1.raw before colliding x.raw in sorted order.
        literal_first = flatten_relative_paths(["a/x_1.raw", "b/x.raw", "c/x.raw"])
        assert literal_first == ["x_1.raw", "x.raw", "x_2.raw"]

    def test_generated_suffix_skips_consecutive_literal_basenames(self):
        paths = ["a/x.raw", "b/x.raw", "c/x.raw", "d/x_1.raw", "e/x_2.raw"]
        result = flatten_relative_paths(paths)
        assert result == ["x.raw", "x_3.raw", "x_4.raw", "x_1.raw", "x_2.raw"]
        assert len(set(result)) == len(paths)

    def test_generated_suffix_collision_without_extension_and_multi_dot(self):
        assert flatten_relative_paths(["a/README", "b/README", "c/README_1"]) == [
            "README",
            "README_2",
            "README_1",
        ]
        assert flatten_relative_paths(
            ["a/data.tar.gz", "b/data.tar.gz", "c/data.tar_1.gz"]
        ) == ["data.tar.gz", "data.tar_2.gz", "data.tar_1.gz"]
