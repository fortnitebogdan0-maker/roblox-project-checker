# Roblox Project Checker

A small, dependency-free command-line checker for Roblox source folders. It checks project layout against rules you choose and exits with a non-zero status when a required path is missing.

## Requirements

Python 3.10 or newer. No third-party packages.

## Quick start

Create a `roblox-project-check.json` in your project root (see [`example-config.json`](example-config.json)), then run:

```powershell
py ../roblox-project-checker/check_project.py .
```

Or point at a config elsewhere:

```powershell
py ../roblox-project-checker/check_project.py . --config .\roblox-project-check.json
```

The checker reports missing required paths, present forbidden paths, and required file extensions. Paths in the config are relative to the project root. It does not upload or modify project files.

## Configuration

```json
{
  "required_paths": ["README.md", "src"],
  "forbidden_paths": [".env"],
  "required_extensions": [".lua"]
}
```

All fields are optional. `required_extensions` passes when at least one matching file exists anywhere below the root. Hidden folders and common generated folders such as `.git` and `node_modules` are skipped while scanning extensions.

## Exit codes

- `0`: all configured checks passed
- `1`: one or more checks failed
- `2`: invalid arguments or configuration

## Contributing

Issues and focused pull requests are welcome. Keep the tool dependency-free and document any new configuration keys. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

No license has been selected yet. Add one before inviting reuse or accepting contributions.
