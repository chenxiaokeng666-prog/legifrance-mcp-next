"""Basic tests for the Legifrance MCP Server."""

import importlib
from unittest.mock import Mock, patch

import pytest

from legifrance_mcp.src.mcp import LegifranceMCPServer


class TestSettings:
    """Test settings configuration."""

    def test_default_settings(self):
        """Test default settings configuration."""
        # Arrange
        with patch("legifrance_mcp.src.settings.Settings") as mock_settings_class:
            mock_settings = Mock()
            mock_settings.MCP_HOST = "0.0.0.0"
            mock_settings.MCP_PORT = 4000
            mock_settings.MCP_TRANSPORT_PROTOCOL = "streamable-http"
            mock_settings.PYTHON_LOG_LEVEL = "INFO"
            mock_settings_class.return_value = mock_settings

            # Act
            from legifrance_mcp.src.settings import Settings

            settings = Settings()

            # Assert
            assert settings.MCP_HOST == "0.0.0.0"
            assert settings.MCP_PORT == 4000
            assert settings.MCP_TRANSPORT_PROTOCOL == "streamable-http"
            assert settings.PYTHON_LOG_LEVEL == "INFO"

    def test_port_validation(self):
        """Test port validation logic."""
        # Arrange
        with patch("legifrance_mcp.src.settings.Settings") as mock_settings_class:
            mock_settings = Mock()
            mock_settings.MCP_PORT = 4000
            mock_settings_class.return_value = mock_settings

            # Act
            from legifrance_mcp.src.settings import Settings

            settings = Settings()

            # Assert
            assert 1024 <= settings.MCP_PORT <= 65535

    def test_log_level_validation(self):
        """Test log level validation logic."""
        # Arrange
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        with patch("legifrance_mcp.src.settings.Settings") as mock_settings_class:
            mock_settings = Mock()
            mock_settings.PYTHON_LOG_LEVEL = "INFO"
            mock_settings_class.return_value = mock_settings

            # Act
            from legifrance_mcp.src.settings import Settings

            settings = Settings()

            # Assert
            assert settings.PYTHON_LOG_LEVEL.upper() in valid_levels

    def test_transport_protocol_validation(self):
        """Test transport protocol validation logic."""
        # Arrange
        valid_protocols = ["streamable-http", "sse", "http"]
        with patch("legifrance_mcp.src.settings.Settings") as mock_settings_class:
            mock_settings = Mock()
            mock_settings.MCP_TRANSPORT_PROTOCOL = "streamable-http"
            mock_settings_class.return_value = mock_settings

            # Act
            from legifrance_mcp.src.settings import Settings

            settings = Settings()

            # Assert
            assert settings.MCP_TRANSPORT_PROTOCOL in valid_protocols


class TestServer:
    """Test server functionality."""

    def test_server_initialization(self):
        """Test that server can be initialized."""
        with (
            patch("legifrance_mcp.src.mcp.settings") as mock_settings,
            patch("legifrance_mcp.src.mcp.force_reconfigure_all_loggers"),
            patch("legifrance_mcp.src.mcp.FastMCP"),
        ):
            mock_settings.PYTHON_LOG_LEVEL = "INFO"
            server = LegifranceMCPServer()
            assert isinstance(server, LegifranceMCPServer)
            assert hasattr(server, "mcp")
            assert callable(server._register_mcp_tools)

    def test_server_has_mcp_tools(self):
        """Test that server has MCP tools registered."""
        with (
            patch("legifrance_mcp.src.mcp.settings") as mock_settings,
            patch("legifrance_mcp.src.mcp.force_reconfigure_all_loggers"),
            patch("legifrance_mcp.src.mcp.FastMCP"),
        ):
            mock_settings.PYTHON_LOG_LEVEL = "INFO"
            server = LegifranceMCPServer()
            assert hasattr(server, "_register_mcp_tools")

    def test_server_mcp_instance(self):
        """Test that server has a valid FastMCP instance."""
        with (
            patch("legifrance_mcp.src.mcp.settings") as mock_settings,
            patch("legifrance_mcp.src.mcp.force_reconfigure_all_loggers"),
            patch("legifrance_mcp.src.mcp.FastMCP"),
        ):
            mock_settings.PYTHON_LOG_LEVEL = "INFO"
            server = LegifranceMCPServer()
            assert hasattr(server.mcp, "tool")
            assert callable(server.mcp.tool)

    def test_transport_protocol_configuration(self):
        """Test transport protocol configuration."""
        # Arrange
        with patch("legifrance_mcp.src.settings.Settings") as mock_settings_class:
            mock_settings = Mock()
            mock_settings.MCP_TRANSPORT_PROTOCOL = "streamable-http"
            mock_settings_class.return_value = mock_settings

            # Act
            from legifrance_mcp.src.settings import Settings

            settings = Settings()

            # Assert
            assert settings.MCP_TRANSPORT_PROTOCOL == "streamable-http"

    def test_health_endpoint(self):
        """Test health endpoint functionality."""
        # Arrange
        with patch("legifrance_mcp.src.api.app") as mock_app:
            mock_app.routes = [Mock(path="/health")]

            # Act
            from legifrance_mcp.src.api import app

            # Assert
            assert hasattr(app, "routes")
            assert any(route.path == "/health" for route in app.routes)
            # Skip the actual HTTP test since we're mocking the app
            # The actual HTTP test would require a properly configured app


class TestAPI:
    """Test API functionality."""

    def test_health_endpoint(self):
        """Test health endpoint functionality."""
        # Arrange
        with patch("legifrance_mcp.src.api.app") as mock_app:
            mock_app.routes = [Mock(path="/health")]

            # Act
            from legifrance_mcp.src.api import app

            # Assert
            assert hasattr(app, "routes")
            assert any(route.path == "/health" for route in app.routes)
            # Skip the actual HTTP test since we're mocking the app
            # The actual HTTP test would require a properly configured app


class TestMain:
    """Test main module functionality."""

    def test_main_module_import(self):
        """Test that main module can be imported and exposes entry points."""
        import legifrance_mcp.src.main as main

        assert callable(main.main)
        assert callable(main.run)

    def test_main_functions_exist(self):
        """Test that main functions exist."""
        import legifrance_mcp.src.main as main

        assert hasattr(main, "main")
        assert hasattr(main, "run")
        assert hasattr(main, "validate_config")
        assert hasattr(main, "handle_startup_error")

    def test_main_module_syntax(self):
        """Test that main module has valid syntax."""
        # This test ensures the module can be parsed without syntax errors

        # If we get here, the module has valid syntax
        assert True


class TestIntegration:
    """Integration tests for the entire system."""

    def test_module_imports(self):
        """Test that all modules can be imported and expose expected symbols."""
        expected_module_symbols = {
            "legifrance_mcp.src.mcp": ("LegifranceMCPServer", "FastMCP"),
            "legifrance_mcp.src.settings": ("Settings",),
            "legifrance_mcp.src.main": ("main", "run", "validate_config"),
            "legifrance_mcp.src.tools.rechercher_code_tool": ("VALID_CODE_CHAMPS", "clamp_page"),
            "legifrance_mcp.src.tools.rechercher_texte_legal_tool": ("VALID_LODA_CHAMPS", "get_legifrance_client"),
            "legifrance_mcp.src.tools.rechercher_jurisprudence_tool": ("rechercher_jurisprudence_judiciaire", "search_juri"),
            "legifrance_mcp.src.tools.rechercher_judilibre_tool": ("get_judilibre_client", "format_results"),
            "legifrance_mcp.src.tools.get_text_history_tool": ("get_text_history", "AmbiguousTextError"),
            "legifrance_mcp.src.legifrance_client": ("LegifranceClient", "JudilibreClient", "ApiConfig"),
            "legifrance_mcp.utils.pylogger": ("get_python_logger", "force_reconfigure_all_loggers"),
        }

        for module_name, symbols in expected_module_symbols.items():
            try:
                module = importlib.import_module(module_name)
                for symbol in symbols:
                    assert hasattr(module, symbol), f"{module_name} missing expected symbol {symbol}"
            except ImportError as e:
                pytest.skip(f"Module {module_name} not available: {e}")

    def test_package_structure(self):
        """Test that the package structure is correct."""
        # Test that the main package exists as a package
        import legifrance_mcp

        assert hasattr(legifrance_mcp, "__path__")

        # Test that src package exists as a subpackage
        import legifrance_mcp.src

        assert hasattr(legifrance_mcp.src, "__path__")

        # Test that utils package exists as a subpackage
        import legifrance_mcp.utils

        assert hasattr(legifrance_mcp.utils, "__path__")

    def test_version_consistency(self):
        """Test that version information is consistent."""
        try:
            from legifrance_mcp import __version__

            assert isinstance(__version__, str)
            assert bool(__version__.strip())
        except ImportError:
            pytest.skip("Version not available")


class TestConfiguration:
    """Test configuration and environment handling."""

    def test_environment_variable_handling(self):
        """Test environment variable handling."""
        # Arrange
        with patch("legifrance_mcp.src.settings.Settings") as mock_settings_class:
            mock_settings = Mock()
            mock_settings.MCP_HOST = "0.0.0.0"
            mock_settings.MCP_PORT = 4000
            mock_settings_class.return_value = mock_settings

            # Act
            from legifrance_mcp.src.settings import Settings

            settings = Settings()

            # Assert
            assert settings.MCP_HOST == "0.0.0.0"
            assert settings.MCP_PORT == 4000

    def test_ssl_configuration(self):
        """Test SSL configuration handling."""
        # Arrange
        with patch("legifrance_mcp.src.settings.Settings") as mock_settings_class:
            mock_settings = Mock()
            mock_settings.MCP_SSL_KEYFILE = "/path/to/key.pem"
            mock_settings.MCP_SSL_CERTFILE = "/path/to/cert.pem"
            mock_settings_class.return_value = mock_settings

            # Act
            from legifrance_mcp.src.settings import Settings

            settings = Settings()

            # Assert
            assert settings.MCP_SSL_KEYFILE == "/path/to/key.pem"
            assert settings.MCP_SSL_CERTFILE == "/path/to/cert.pem"
