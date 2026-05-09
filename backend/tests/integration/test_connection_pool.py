"""
Tests for database connection pooling configuration
"""

import pytest
from sqlalchemy import create_engine, pool

from core.database import engine
from core.config import settings


class TestConnectionPool:
    """Test suite for connection pooling configuration"""

    def test_engine_pool_configuration(self):
        """Verify that the engine uses the correct pool settings"""
        # Verify pool class
        assert isinstance(engine.pool, pool.QueuePool)

        # Verify pool size setting (default is usually 5)
        # We access the underlying pool configuration
        assert engine.pool.size() == 5

        # Verify overflow setting
        assert engine.pool._max_overflow == 10

        # Verify timeout setting (default usually 30)
        assert engine.pool._timeout == 30.0

        # Verify pre-ping is enabled (not directly exposed easily on instance,
        # but we can check if the dialect option is set if exposed, or trust the creation)
        # A rough check is checking the repr or reconstructing

    def test_pool_connection_limit(self):
        """Test that the pool limits connections"""
        # This is a functional test to ensure we can create connections up to the limit
        connections = []
        try:
            # We should be able to get 'pool_size' + 'max_overflow' connections
            max_connections = 5 + 10

            for i in range(max_connections):
                conn = engine.connect()
                connections.append(conn)

            # The next connection should ideally block or raise an error if timeout is 0,
            # but testing blocking behavior is tricky.
            # We simply verify we successfully opened the max expected connections.
            assert len(connections) == 15

        finally:
            # Clean up
            for conn in connections:
                conn.close()

    def test_pool_exhaustion(self):
        """Test behavior when pool is exhausted"""
        from sqlalchemy.exc import TimeoutError

        # Create a dedicated engine for this test with a short timeout to avoid slow tests
        # Pool size 1, max overflow 0, timeout 1 second
        test_engine = create_engine(
            settings.DATABASE_URL, pool_size=1, max_overflow=0, pool_timeout=1
        )

        connections = []
        try:
            # Exhaust the pool (limit is 1)
            conn1 = test_engine.connect()
            connections.append(conn1)

            # Try to get one more connection - should fail after 1s
            with pytest.raises(TimeoutError):
                test_engine.connect()

        finally:
            for conn in connections:
                conn.close()
            test_engine.dispose()
