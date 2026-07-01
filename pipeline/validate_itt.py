import os
import re
import subprocess
import sys

ITT_PATTERN = re.compile(r"(?i)ITT:\[(\d+(?:,\s*\d+)*)\]")


def run_git(args):
    result = subprocess.run(
        ["git"] + args,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    )
    return result.stdout.strip()


def get_commit_shas():
    base_ref = os.getenv("GITHUB_BASE_REF")

    if base_ref:
        run_git(["fetch", "origin", base_ref])
        commit_range = f"origin/{base_ref}..HEAD"
        output = run_git(["log", "--format=%H", commit_range])
    else:
        output = run_git(["log", "--format=%H", "-n", "1"])

    return [line.strip() for line in output.splitlines() if line.strip()]


def get_commit_message(sha):
    return run_git(["log", "-1", "--format=%B", sha])


def extract_itt_tickets(message):
    matches = ITT_PATTERN.findall(message)
    tickets = []

    for match in matches:
        for raw_ticket in match.split(","):
            tickets.append(int(raw_ticket.strip()))

    return tickets


def main():
    commit_shas = get_commit_shas()
    invalid_commits = []
    all_tickets = set()

    for sha in commit_shas:
        message = get_commit_message(sha)
        tickets = extract_itt_tickets(message)

        if not tickets:
            invalid_commits.append(sha)
        else:
            all_tickets.update(tickets)

    if invalid_commits:
        print("ITT validation failed.")
        print("These commits do not contain a valid ITT:[...] reference:")
        for sha in invalid_commits:
            print(f"- {sha}")
        return 1

    print("ITT validation passed.")
    print("Extracted ITT tickets:", sorted(all_tickets))
    return 0


if __name__ == "__main__":
    sys.exit(main())
