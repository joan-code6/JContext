import argparse
from importlib.util import find_spec
import os
from pathlib import Path
import subprocess
import sys
from tempfile import mkdtemp


SCRIPTS = Path(__file__).resolve().parent
ROOT = SCRIPTS.parent


def prepare_version(args):
    import tomlkit
    from packaging.version import Version

    path = ROOT / "pyproject.toml"
    project_file = tomlkit.parse(path.read_bytes().decode("utf-8"))
    project = project_file["project"]
    current = Version(project["version"])
    first, second, patch = (current.release + (0, 0))[:3]
    epoch = f"{current.epoch}!" if current.epoch else ""

    match args:
        case []:
            version = f"{epoch}{first}.{second}.{patch + 1}"
        case ["major"]:
            version = f"{epoch}{first}.{second + 1}.0"
        case ["overwrite", value]:
            version = str(Version(value))
        case _:
            raise ValueError("Expected no arguments, major, or overwrite VERSION.")

    project["version"] = version
    return path, project_file.as_string().encode("utf-8"), f"{project['name']} {current} => {version}"


def main():
    parser = argparse.ArgumentParser(description="Bump the package version or publish it to PyPI.")
    parser.add_argument("command", choices=("bump", "publish"))
    parser.add_argument("arguments", nargs=argparse.REMAINDER,
                        metavar="[bump] [major | overwrite VERSION]")
    options = parser.parse_args()
    args = options.arguments
    publishing = options.command == "publish"

    if publishing and args and args[0] != "bump":
        parser.error("publish accepts only bump [major | overwrite VERSION].")

    change = None
    try:
        if not publishing or args:
            change = prepare_version(args[1:] if publishing else args)

        if publishing:
            from dotenv import dotenv_values

            token = dotenv_values(SCRIPTS / ".env", interpolate=False, encoding="utf-8-sig").get("PYPI_TOKEN")
            if not token or not token.strip():
                raise ValueError("Set PYPI_TOKEN in scripts/.env before publishing.")
            if any(find_spec(module) is None for module in ("build", "twine")):
                raise ModuleNotFoundError("Build or Twine is missing.")
    except ValueError as error:
        parser.error(str(error))
    except ModuleNotFoundError:
        parser.exit(1, "Install release tools with: python -m pip install build twine python-dotenv tomlkit packaging\n")

    if change:
        path, content, message = change
        path.write_bytes(content)
        print(message, flush=True)

    if publishing:
        dist = ROOT / "dist"
        dist.mkdir(exist_ok=True)
        release = Path(mkdtemp(prefix="release.", dir=dist))
        try:
            subprocess.run([sys.executable, "-m", "build", "--outdir", str(release)], cwd=ROOT, check=True)
            artifacts = [*release.glob("*.whl"), *release.glob("*.tar.gz")]
            subprocess.run(
                [sys.executable, "-m", "twine", "upload", "--non-interactive", "--username", "__token__",
                 "--repository-url", "https://upload.pypi.org/legacy/", *map(str, artifacts)],
                cwd=ROOT, env={**os.environ, "TWINE_PASSWORD": token}, check=True,
            )
        except subprocess.CalledProcessError as error:
            parser.exit(error.returncode)


if __name__ == "__main__":
    main()
