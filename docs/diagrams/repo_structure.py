"""Generates docs/images/repo-structure.svg (the README's repository structure picture).

A file tree drawn as SVG, with the official service icons next to the tool files
(drawing helpers in svgkit.py).

    pip install diagrams pillow
    python docs/diagrams/repo_structure.py
"""
from html import escape

from svgkit import BLUE, GREEN, GREY, LINE, LOGOS, MATERIAL, MONO, ORANGE, SANS, icon_data, write

PY = "programming/language/python.png"

# (depth, name, comment, icon, colour); icon: a diagrams resource path, a Path, or "folder"
TREE = [
    (0, "multi-cloud-mcp-server/", "", "onprem/vcs/github.png", GREY),
    (1, "server.py", "entry point, run by the MCP client", LOGOS / "fastmcp.png", GREEN),
    (1, "config.py", "loads and validates the named environments in .env", PY, GREEN),
    (1, "setup_wizard.py", "interactive setup of environments", PY, GREEN),
    (1, "live_check.py", "smoke test against your real accounts", PY, GREEN),
    (1, "benchmark.py", "latency of each tool against your real accounts", PY, GREEN),
    (1, "providers/", "", "folder", GREEN),
    (2, "tools.py", "cloud_tool: the decorator every tool uses", PY, GREEN),
    (2, "errors.py", "threading and error reporting behind cloud_tool", PY, GREEN),
    (2, "clientcache.py", "reuses clients and credentials between calls", PY, GREEN),
    (2, "sql_guard.py", "read-only SQL check", PY, GREEN),
    (2, "output.py", "output limits and truncation notes", PY, GREEN),
    (2, "timewindow.py", "since_minutes / until_minutes validation", PY, GREEN),
    (2, "gcp/", "", LOGOS / "google-cloud-icon.png", BLUE),
    (3, "auth.py", "GCP credentials", "gcp/security/iam.png", BLUE),
    (3, "filters.py", "safe quoting for Cloud Logging and Cloud Build filters", PY, BLUE),
    (3, "bigquery_tools.py", "Google BigQuery", "gcp/analytics/bigquery.png", BLUE),
    (3, "cloudbuild_tools.py", "Google Cloud Build", "gcp/devtools/build.png", BLUE),
    (3, "cloudrun_tools.py", "Google Cloud Run and Google Cloud Logging", "gcp/compute/run.png", BLUE),
    (2, "aws/", "", LOGOS / "aws.png", ORANGE),
    (3, "auth.py", "AWS credentials", "aws/security/identity-and-access-management-iam.png", ORANGE),
    (3, "paging.py", "boto3 pagination", PY, ORANGE),
    (3, "logs_helpers.py", "CloudWatch Logs search shared by ECS, Lambda and CodeBuild", "aws/management/cloudwatch.png", ORANGE),
    (3, "athena_tools.py", "Amazon Athena", "aws/analytics/athena.png", ORANGE),
    (3, "codebuild_tools.py", "AWS CodeBuild", "aws/devtools/codebuild.png", ORANGE),
    (3, "ecs_tools.py", "Amazon ECS", "aws/compute/elastic-container-service.png", ORANGE),
    (3, "lambda_tools.py", "AWS Lambda", "aws/compute/lambda.png", ORANGE),
    (3, "s3_tools.py", "Amazon S3", "aws/storage/simple-storage-service-s3.png", ORANGE),
    (3, "identity_tools.py", "AWS STS", "aws/security/identity-and-access-management-iam-aws-sts.png", ORANGE),
    (1, "tests/", "pytest suite, mirroring providers/", MATERIAL / "folder-test.svg", GREY),
    (1, "docs/", "", MATERIAL / "folder-docs.svg", GREY),
    (2, "diagrams/", "scripts and logos that draw the pictures", MATERIAL / "folder-scripts.svg", GREY),
    (2, "images/", "pictures and badges", MATERIAL / "folder-images.svg", GREY),
    (1, ".github/workflows/", "CI (tests.yml)", MATERIAL / "folder-gh-workflows.svg", GREY),
    (1, "requirements.txt", "runtime dependencies", MATERIAL / "python-misc.svg", GREY),
    (1, "requirements-dev.txt", "test dependencies", MATERIAL / "python-misc.svg", GREY),
    (1, "pyproject.toml", "pytest settings", MATERIAL / "toml.svg", GREY),
    (1, ".env.example", "shape of the .env the wizard writes", MATERIAL / "tune.svg", GREY),
    (1, "SECURITY.md", "", MATERIAL / "lock.svg", GREY),
    (1, "LICENSE", "", MATERIAL / "certificate.svg", GREY),
]

ROW, INDENT, ICON, PAD = 30, 26, 20, 24
TOP = 22
COMMENT_X = 360
WIDTH = 900


def folder(x, y, colour):
    return (f'<path d="M{x} {y + 4} a2 2 0 0 1 2-2 h5 l2 2.5 h9 a2 2 0 0 1 2 2 v10 a2 2 0 0 1-2 2 h-16 '
            f'a2 2 0 0 1-2-2 z" fill="{colour}" fill-opacity="0.9"/>')


def last_child_flags():
    """For each row, whether it is the last child of its parent (for drawing elbows and lines)."""
    flags = []
    for i, (d, *_rest) in enumerate(TREE):
        last = True
        for d2, *_ in TREE[i + 1:]:
            if d2 < d:
                break
            if d2 == d:
                last = False
                break
        flags.append(last)
    return flags


def build():
    last = last_child_flags()
    height = TOP + len(TREE) * ROW + PAD
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" '
           f'viewBox="0 0 {WIDTH} {height}" role="img" aria-label="Repository structure">',
           f'<rect x="0.75" y="0.75" width="{WIDTH - 1.5}" height="{height - 1.5}" rx="12" fill="#ffffff" stroke="#D0D7DE" stroke-width="1.5"/>']

    # tinted bands behind the GCP and AWS folders
    for folder_name, colour in (("gcp/", "#E8F0FE"), ("aws/", "#FFF4E8")):
        start = next(i for i, r in enumerate(TREE) if r[1] == folder_name)
        end = start
        while end + 1 < len(TREE) and TREE[end + 1][0] > TREE[start][0]:
            end += 1
        x = PAD + TREE[start][0] * INDENT - 8
        out.append(f'<rect x="{x}" y="{TOP + start * ROW + 1}" width="{WIDTH - x - 14}" '
                   f'height="{(end - start + 1) * ROW - 2}" rx="8" fill="{colour}"/>')

    open_levels = []  # depths whose vertical line continues below the current row
    for i, (d, name, comment, icon, colour) in enumerate(TREE):
        y = TOP + i * ROW
        mid = y + ROW / 2
        if d > 0:
            for lvl in open_levels:
                if lvl < d:
                    x = PAD + (lvl - 1) * INDENT + 10
                    out.append(f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y + ROW}" stroke="{LINE}" stroke-width="1.5"/>')
            x = PAD + (d - 1) * INDENT + 10
            out.append(f'<path d="M{x} {y} V{mid if last[i] else y + ROW} M{x} {mid} H{x + 12}" '
                       f'fill="none" stroke="{LINE}" stroke-width="1.5"/>')
        open_levels = [lvl for lvl in open_levels if lvl < d] + ([d] if not last[i] and d > 0 else [])

        ix = PAD + d * INDENT
        iy = mid - ICON / 2
        if icon == "folder":
            out.append(folder(ix, iy, colour))
        else:
            out.append(f'<image x="{ix}" y="{iy}" width="{ICON}" height="{ICON}" '
                       f'preserveAspectRatio="xMidYMid meet" href="{icon_data(icon)}"/>')

        is_dir = name.endswith("/")
        weight = "700" if is_dir or d == 0 else "500"
        fill = colour if is_dir and d > 0 else "#1F2328"
        size = 15 if d == 0 else 13.5
        out.append(f'<text x="{ix + ICON + 8}" y="{mid + 4.5}" font-family="{MONO}" font-size="{size}" '
                   f'font-weight="{weight}" fill="{fill}">{escape(name)}</text>')
        if comment:
            out.append(f'<text x="{COMMENT_X}" y="{mid + 4.5}" font-family="{SANS}" font-size="13" '
                       f'fill="#57606A">{escape(comment)}</text>')
    out.append("</svg>")
    return "\n".join(out)


if __name__ == "__main__":
    write("repo-structure.svg", build())
