# Settings and Configuration

This folder contains configuration files and settings for the MCP Agent Server.

## Files Overview

### `api_keys.json`
- **Purpose**: Store API keys securely
- **Security**: Never commit this file to public repositories!
- **Usage**: Contains API keys for external services like Groq, OpenAI, etc.
- **Format**: JSON structure with service names as keys

### `config.yaml`
- **Purpose**: Application and agent configuration
- **Usage**: Server settings, agent parameters, endpoints, etc.
- **Format**: YAML configuration file

## Security Notes

⚠️ **IMPORTANT**: 
- Add `settings/api_keys.json` to your `.gitignore` file
- Never share API keys in public repositories
- Use environment variables for production deployments
- Regularly rotate your API keys

## Configuration Examples

See the individual files for configuration examples and documentation.

## Environment Variables

For production, consider using environment variables instead of files:
- `GROQ_API_KEY`
- `OPENAI_API_KEY`
- `SERVER_HOST`
- `SERVER_PORT`