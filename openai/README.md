# OpenAI marketplace upload

This directory contains the OpenAI-specific files for the HoopWise 2.3.0 submission. For Claude Code and Codex installation, see the [shared installation guide](../README.md#install). Neither marketplace installs from this directory.

Run from the repository root with Python 3 and zlib. The builder writes a new ZIP in the current directory and refuses to overwrite an existing file.

```sh
python3 openai/build.py
shasum -a 256 hoopwise-openai-2.3.0.zip
```

The original 2.0.0 upload has SHA-256 `1eec1cd1e9f0709950b794e74747f08083c08a413b4e936839bba1a58856253f`. The builder preserves the upload's entry order, timestamps and permissions. Different compression libraries can produce different ZIP bytes. Use the commit introducing this directory for the original 2.0.0 sources.

## Maintaining the package

- Edit marketplace metadata, expected review cases and release notes in [plugin.json](hoopwise/.codex-plugin/plugin.json). The examples describe expected behavior.
- Keep the public OAuth client configuration in [.mcp.json](hoopwise/.mcp.json). Keep credentials, recordings and private reviewer instructions out of Git and the archive.
- The builder includes the three [Codex skills](../codex/hoopwise/skills) and [license](../codex/hoopwise/LICENSE) directly. Check those files when preparing a release. Add new package paths explicitly in [build.py](build.py).
- Keep the Claude Code distribution in [hoopwise](../hoopwise) and the Codex installation in [codex/hoopwise](../codex/hoopwise). Both have independent marketplace manifests.
