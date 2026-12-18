#!/usr/bin/env python3
"""Fail unless a Ketryx version is released.

The deploy gate from the ML Model Subsystem blueprint: a pipeline asks Ketryx
whether the version it is about to ship has actually completed its release
checklist, and refuses to deploy when it has not.

Reads KETRYX_API_KEY, KETRYX_PROJECT, KETRYX_URL and the version argument.
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: check_release.py <version>", file=sys.stderr)
        return 2

    version = sys.argv[1]
    base = os.environ.get("KETRYX_URL", "https://demo.ketryx.com").rstrip("/")
    api_key = os.environ["KETRYX_API_KEY"]
    project = os.environ["KETRYX_PROJECT"]

    payload = json.dumps(
        {"project": project, "version": version, "checkReleaseStatus": True}
    ).encode("utf-8")

    request = urllib.request.Request(
        f"{base}/api/v1/builds",
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            body = json.load(response)
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", "replace")[:400]
        print(f"::error::Ketryx returned HTTP {error.code}: {detail}")
        return 1

    released = bool(body.get("versionsReleased"))
    print(f"checkReleaseStatus -> ok={body.get('ok')} versionsReleased={released}")

    if not released:
        print(
            f"::error::Ketryx version {version} is not released. Refusing to deploy."
        )
        return 1

    print(f"Ketryx version {version} is released - proceeding with the deploy.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
