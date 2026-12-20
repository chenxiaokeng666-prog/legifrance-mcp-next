"""Tests for StorageService initialization and connection setup."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from legifrance_mcp.src.storage.storage_service import StorageService


class TestStorageInit:
    """Verify real initialization behavior of StorageService."""

    def test_default_initialization_state(self):
        """Default parameters populate expected attributes and leave pool disconnected."""
        service = StorageService()

        assert service.host == "localhost"
        assert service.port == 5432
        assert service.database == "postgres"
        assert service.username == "postgres"
        assert service.password == ""
        assert service.pool_size == 10
        assert service.max_connections == 20
        assert service.pool is None
        assert service._last_purge == 0.0
        assert service.PURGE_INTERVAL_SECONDS == 3600.0

    def test_custom_initialization_parameters(self):
        """All custom connection and pool sizing parameters are stored verbatim."""
        service = StorageService(
            host="db.internal",
            port=5433,
            database="legifrance_prod",
            username="mcp_user",
            password="p@ss:word/with/chars",
            pool_size=4,
            max_connections=16,
        )

        assert service.host == "db.internal"
        assert service.port == 5433
        assert service.database == "legifrance_prod"
        assert service.username == "mcp_user"
        assert service.password == "p@ss:word/with/chars"
        assert service.pool_size == 4
        assert service.max_connections == 16
        assert service.pool is None

    @pytest.mark.asyncio
    async def test_connect_creates_pool_with_discrete_params_and_initializes_schema(self):
        """connect() passes discrete parameters to asyncpg.create_pool, creates tables, and purges."""
        service = StorageService(
            host="db.internal",
            port=5433,
            database="legifrance",
            username="app",
            password="s3cr@t:pass/word",
            pool_size=3,
            max_connections=12,
        )
        fake_pool = MagicMock()

        with (
            patch(
                "legifrance_mcp.src.storage.storage_service.asyncpg.create_pool",
                new=AsyncMock(return_value=fake_pool),
            ) as mock_create_pool,
            patch.object(service, "_create_table", new=AsyncMock()) as mock_create_table,
            patch.object(service, "purge_expired", new=AsyncMock()) as mock_purge,
        ):
            await service.connect()

        assert service.pool is fake_pool
        mock_create_pool.assert_awaited_once_with(
            host="db.internal",
            port=5433,
            user="app",
            password="s3cr@t:pass/word",
            database="legifrance",
            min_size=3,
            max_size=12,
            command_timeout=30,
        )
        mock_create_table.assert_awaited_once()
        mock_purge.assert_awaited_once()
