"""Custom exceptions for storage operations."""

from __future__ import annotations


class StorageError(Exception):
    """Base exception for storage operations."""

    pass


class ArtifactNotFoundError(StorageError):
    """Artifact or blob does not exist."""

    pass


class ManifestCorruptError(StorageError):
    """Manifest file is corrupted or invalid."""

    pass


class InvalidArtifactPathError(StorageError):
    """Artifact path is invalid or conflicts with existing artifacts."""

    pass
