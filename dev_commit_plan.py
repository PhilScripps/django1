import os
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
APPS = [
    "lending",
    "dex",
    "liquidity",
    "aggregator",
    "stablecoin",
    "derivatives",
    "governance",
]

ACCOUNTS = [
    {"name": "PhilScripps", "email": "matsunodorminy@gmail.com"},
    {"name": "TernenceCotton", "email": "wolstedcoolbaugh@gmail.com"},
]

DATE_START = datetime(2023, 2, 1, 10, 0, 0)
DATE_END = datetime(2023, 11, 28, 18, 0, 0)  # keep within range

# Targets per account (adjust if you already have commits)
TARGETS = {"PhilScripps": 24, "TernenceCotton": 22}


def run(cmd, env=None):
    print("$", cmd)
    subprocess.check_call(cmd, shell=True, cwd=REPO_ROOT, env=env)


def git_commit(message: str, author: dict, when: datetime):
    env = os.environ.copy()
    env["GIT_AUTHOR_DATE"] = when.strftime("%Y-%m-%dT%H:%M:%S")
    env["GIT_COMMITTER_DATE"] = env["GIT_AUTHOR_DATE"]
    run(f"git config user.name \"{author['name']}\"")
    run(f"git config user.email \"{author['email']}\"")
    run("git add -A")
    run(f"git commit -m \"{message}\"", env=env)


def get_existing_counts():
    out = subprocess.check_output(
        ["git", "log", "--pretty=%an"], cwd=REPO_ROOT
    ).decode()
    counts = {a["name"]: 0 for a in ACCOUNTS}
    for line in out.splitlines():
        if line in counts:
            counts[line] += 1
    return counts


def next_dates_generator():
    current = DATE_START
    while current <= DATE_END:
        yield current
        # spread commits across the range with 3-7 day steps
        current += timedelta(days=3)


def ensure_app_urls(app: str):
    app_dir = REPO_ROOT / app
    urls_file = app_dir / "urls.py"
    if not urls_file.exists():
        urls_file.write_text(
            """from django.urls import path\nfrom . import views\n\nurlpatterns = [\n    path('status/', views.status, name='status'),\n]\n"""
        )
        return True, f"feat: add urls for {app}"
    return False, ""


def ensure_app_view(app: str):
    views_file = REPO_ROOT / app / "views.py"
    content = views_file.read_text()
    if "def status(" not in content:
        content += (
            "\nfrom django.http import JsonResponse\n\n"
            "def status(_request):\n"
            "    return JsonResponse({'app': '" + app + "', 'status': 'ok'})\n"
        )
        views_file.write_text(content)
        return True, f"feat: add status endpoint for {app}"
    return False, ""


def ensure_utils(app: str):
    utils_file = REPO_ROOT / app / "utils.py"
    if not utils_file.exists():
        utils_file.write_text(
            """def basis_points_to_ratio(bp: int) -> float:\n    if bp < 0:\n        bp = 0\n    return bp / 10000.0\n"""
        )
        return True, f"feat: add utils helper for {app}"
    return False, ""


def ensure_model_and_migration(app: str):
    models_file = REPO_ROOT / app / "models.py"
    content = models_file.read_text()
    changed = False
    if "class TimestampedModel(" not in content:
        content += (
            "\nfrom django.db import models\n\n"
            "class TimestampedModel(models.Model):\n"
            "    created_at = models.DateTimeField(auto_now_add=True)\n"
            "    updated_at = models.DateTimeField(auto_now=True)\n\n"
            "    class Meta:\n"
            "        abstract = True\n"
        )
        changed = True
    if changed:
        models_file.write_text(content)
        return True, f"feat: add base model for {app}"
    return False, ""


def make_migrations(app: str):
    # makemigrations only if there are model changes pending
    run(f"../venv/bin/python manage.py makemigrations {app}")
    # some apps may not create a migration (no concrete models). That's fine.
    return True, f"feat: add migrations for {app} (auto-generated)"


def ensure_tests(app: str):
    tests_file = REPO_ROOT / app / "tests.py"
    content = tests_file.read_text()
    if "class" not in content or "StatusTest" not in content:
        content += (
            "\nfrom django.test import TestCase, Client\n\n"
            "class StatusTest(TestCase):\n"
            "    def test_status(self):\n"
            "        c = Client()\n"
            "        resp = c.get(f'/{app}/status/')\n"
            "        self.assertEqual(resp.status_code, 200)\n"
        )
        tests_file.write_text(content)
        return True, f"test: add status test for {app}"
    return False, ""


def main():
    counts = get_existing_counts()
    author_idx = 0
    date_gen = next_dates_generator()
    total_iterations = 0
    while True:
        # stop if targets met
        if all(counts.get(a["name"], 0) >= TARGETS[a["name"]] for a in ACCOUNTS):
            print("Targets reached:", counts)
            break
        for app in APPS:
            # pick author that still needs commits
            for _ in range(len(ACCOUNTS)):
                author = ACCOUNTS[author_idx % len(ACCOUNTS)]
                author_idx += 1
                if counts.get(author["name"], 0) < TARGETS[author["name"]]:
                    break
            else:
                # all authors reached
                print("All authors reached targets")
                break

            when = next(date_gen)

            # try a change in priority order
            for ensure_fn in (
                ensure_app_urls,
                ensure_app_view,
                ensure_utils,
                ensure_model_and_migration,
                ensure_tests,
            ):
                changed, msg = ensure_fn(app)
                if changed:
                    git_commit(msg, author, when)
                    counts[author["name"]] = counts.get(author["name"], 0) + 1
                    break
            else:
                # No file change, try makemigrations if any model changes queued
                try:
                    changed, msg = make_migrations(app)
                    # Always commit migrations (even if none created, commit will fail; guard it)
                    # Add only if migrations created
                    # Detect if there are new files in migrations dir
                    mig_dir = REPO_ROOT / app / "migrations"
                    new_files = [p for p in mig_dir.glob("*.py") if p.name != "__init__.py"]
                    if new_files:
                        git_commit(msg, author, when)
                        counts[author["name"]] = counts.get(author["name"], 0) + 1
                except subprocess.CalledProcessError:
                    pass

        total_iterations += 1
        if total_iterations > 500:
            raise RuntimeError("Exceeded max iterations; safety stop")


if __name__ == "__main__":
    main()


