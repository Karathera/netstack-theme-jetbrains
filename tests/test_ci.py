from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def steps(wf):
    data = yaml.safe_load((ROOT / ".github/workflows" / wf).read_text())
    return [s.get("run", "") for job in data["jobs"].values() for s in job["steps"]], data


def test_build_workflow_tests_and_verifies():
    runs, data = steps("build.yml")
    text = "\n".join(runs)
    assert "pytest" in text and "buildPlugin" in text and "verifyPlugin" in text
    assert "push" in data[True] and "pull_request" in data[True]  # PyYAML reads `on:` as True


def test_release_publishes_only_on_tag_with_secret():
    runs, data = steps("release.yml")
    assert data[True]["push"]["tags"] == ["v*"]
    assert any("publishPlugin" in r for r in runs)
    assert "secrets.PUBLISH_TOKEN" in (ROOT / ".github/workflows/release.yml").read_text()


def test_gradle_runs_python_build_and_reads_token_from_env():
    kts = (ROOT / "build.gradle.kts").read_text()
    assert "tools/build.py" in kts
    assert 'environmentVariable("PUBLISH_TOKEN")' in kts
    assert 'sinceBuild = "233"' in kts


def test_gradle_python_interpreter_is_configurable():
    kts = (ROOT / "build.gradle.kts").read_text()
    assert 'gradleProperty("python")' in kts
    assert '"python3", "tools/build.py"' not in kts  # hard-coded python3 breaks Windows builds
