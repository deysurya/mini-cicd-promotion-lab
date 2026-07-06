import argparse
import json
import subprocess
import sys
from pathlib import Path


def run_git(args):
    result = subprocess.run(
        ["git"] + args,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    )
    return result.stdout.strip()


def read_override_modules():
    override_modules = []

    override_dir = Path("_recompiled")
    if not override_dir.exists():
        return override_modules

    for lst_file in override_dir.glob("*.lst"):
        for line in lst_file.read_text().splitlines():
            line = line.strip()

            if not line or line.startswith("#"):
                continue

            override_modules.append(line)

    return sorted(set(override_modules))


def get_changed_files(base_sha, head_sha):
    output = run_git(["diff", "--name-only", base_sha, head_sha])

    if not output:
        return []

    return sorted(line.strip() for line in output.splitlines() if line.strip())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-sha", required=True)
    parser.add_argument("--head-sha", required=True)
    parser.add_argument("--output", default="changed-files.json")
    args = parser.parse_args()

    changed_files = get_changed_files(args.base_sha, args.head_sha)
    override_modules = read_override_modules()

    result = {
        "base_sha": args.base_sha,
        "head_sha": args.head_sha,
        "changed_files": changed_files,
        "override_modules": override_modules,
    }

    Path(args.output).write_text(json.dumps(result, indent=2) + "\n")

    print(f"Wrote {args.output}")
    print(json.dumps(result, indent=2))

    return 0


if __name__ == "__main__":
    sys.exit(main())
