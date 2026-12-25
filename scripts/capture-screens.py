"""Capture real Native VM windows for the website, over the app's test rig.

Runs the desktop app's own window, model and screens offscreen. The server is the panel
rig's fixed sample (kestrel-prod-01, in tests/panel_rig.py): nothing connects anywhere,
the credential store is an in-memory stand-in, and the data folder is a temporary directory.
The update check the app makes after signing in reads a file naming this build as the
latest release, as the app's own tests do, so it never asks GitHub and offers nothing.
Nothing is written into the app's repository.

The New app wizard is drawn on its Source step, never on its first one: that shows the
frameworks' own logos, and what their owners allow the app doesn't cover a website that
sells it (see "Where the code comes from" in the app's README).

Run it with the app's own virtualenv, from the app's repository:

    cd ../NativePanel
    PYTHONDONTWRITEBYTECODE=1 QT_QPA_PLATFORM=offscreen QT_SCALE_FACTOR=2 \
      .venv/bin/python <this site>/scripts/capture-screens.py <this site>/src/assets/screenshots

Names after the folder draw only those screens, which is quicker: `... screenshots cleanup`.
NATIVEVM_APP points at the app's repository when it is not the current directory.
SHOT_W and SHOT_H set the window size in points (default 1280x800, drawn at 2x).
"""

from __future__ import annotations

import math
import os
import sys
import tempfile
import tomllib
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path

sys.dont_write_bytecode = True
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

ROOT = Path(os.environ.get("NATIVEVM_APP", Path.cwd())).resolve()
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "src"))

import nativevm  # noqa: E402

# The version the app shows comes from its virtualenv, which may have been synced before
# the last bump: show the one it is being released as. Set before anything else reads it.
nativevm.__version__ = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["version"]

from PySide6 import QtWebEngineWidgets  # noqa: E402,F401  (before any QApplication)
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication, QWidget  # noqa: E402

app = QApplication(sys.argv[:1])

from account_rig import AccountServer  # noqa: E402
from conftest import InMemorySecrets, latest_release, pump_until  # noqa: E402
from panel_rig import (  # noqa: E402
    GB,
    HOST,
    sample_dns,
    sample_metrics,
    sample_snapshot,
)

from nativevm.app import build_services, build_windows  # noqa: E402
from nativevm.core.about import APP  # noqa: E402
from nativevm.core.apps import AppStatus  # noqa: E402
from nativevm.core.cleanup import Cleanup, CleanupItem, CleanupScan, Place  # noqa: E402
from nativevm.core.databases import (  # noqa: E402
    Backup,
    Database,
    DatabaseList,
    DatabaseState,
    Engine,
    EngineSupport,
    Purpose,
    Support,
    Tunnel,
)
from nativevm.core.metrics import (  # noqa: E402
    CpuSample,
    DiskUsage,
    InterfaceSample,
    MemorySample,
    MetricsSample,
    UnitUsage,
)
from nativevm.core.models import AuthMethod, ConnectionState, ServerStatus  # noqa: E402
from nativevm.core.plan import Plan  # noqa: E402
from nativevm.services.connections import ServerForm  # noqa: E402
from nativevm.services.overview import AppDetail  # noqa: E402
from nativevm.ui import theme  # noqa: E402
from nativevm.ui.screens import base  # noqa: E402

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
#: The only screens to draw, or none for all of them.
ONLY = frozenset(sys.argv[2:])
WIDTH, HEIGHT = int(os.environ.get("SHOT_W", "1280")), int(os.environ.get("SHOT_H", "800"))


def settle(seconds: float = 0.8) -> None:
    pump_until(app, lambda: False, seconds)


def grab(widget: QWidget, name: str) -> None:
    if ONLY and name not in ONLY:
        return
    settle()
    pixmap = widget.grab()
    path = OUT / f"{name}.png"
    pixmap.save(str(path), "PNG")
    print(f"saved {path} {pixmap.width()}x{pixmap.height()} dpr={pixmap.devicePixelRatio()}")


def history(server_id: str) -> list[MetricsSample]:
    """Forty minutes of believable samples, one a minute, so the sparklines have bars."""
    now = datetime.now(UTC)
    samples = []
    for minute in range(40, 0, -1):
        wave = math.sin(minute / 4.0) * 9 + math.sin(minute / 1.7) * 4
        cpu = max(4.0, 22.0 + wave)
        rx = max(0.4, 9.0 + math.cos(minute / 3.0) * 5 + math.sin(minute / 1.3) * 2) * 1024**2
        tx = rx / 3.4
        samples.append(
            MetricsSample(
                server_id,
                now - timedelta(minutes=minute),
                CpuSample(cpu, (cpu - 3, cpu + 2, cpu - 1, cpu + 2)),
                MemorySample(total=8 * GB, available=int((4.4 + math.sin(minute / 6) * 0.3) * GB)),
                interfaces=(InterfaceSample("eth0", 10**9, 10**8, rx, tx),),
                poll_ms=18,
                has_rates=True,
            )
        )
    return samples


MB = 1024**2
NOW = datetime.now(UTC)


def backup(ago: timedelta, size: int, version: str, suffix: str, memory: int = 0) -> Backup:
    taken = NOW - ago
    return Backup(f"{taken:%Y-%m-%dT%H-%M-%SZ}{suffix}", size, taken, version, memory)


#: The sample server's databases: one of each kind, two of them used by its apps.
DATABASES = DatabaseList(
    (
        Database(
            "kestrel_db",
            "18",
            "kestrel_db",
            DatabaseState.RUNNING,
            port=5433,
            release="18.6",
            unit="postgresql@18-kestrel_db.service",
            size=1348 * MB,
            connections=7,
            created_at=NOW - timedelta(days=62),
            apps=("kestrel-admin", "kestrel-api"),
            backups=(
                backup(timedelta(hours=4), 212 * MB, "18.6", ".dump"),
                backup(timedelta(days=7, hours=4), 205 * MB, "18.6", ".dump"),
            ),
        ),
        Database(
            "catalog_db",
            "8.0",
            "catalog_db",
            DatabaseState.RUNNING,
            port=27017,
            release="8.0.40",
            unit="nativevm-mongodb@catalog_db.service",
            size=486 * MB,
            connections=3,
            created_at=NOW - timedelta(days=20),
            backups=(backup(timedelta(days=1, hours=2), 61 * MB, "8.0.40", ".archive.gz"),),
            engine=Engine.MONGODB,
        ),
        Database(
            "kestrel_redis",
            "8.2",
            "kestrel_redis",
            DatabaseState.RUNNING,
            port=6379,
            release="8.2.13",
            unit="nativevm-redis@kestrel_redis.service",
            size=42 * MB,
            connections=5,
            created_at=NOW - timedelta(days=41),
            apps=("order-worker",),
            engine=Engine.REDIS,
            purpose=Purpose.STORE,
            memory_limit=256 * MB,
        ),
    )
)
#: What the databases' own services use, beside what the rig's sample says of the apps.
DATABASE_USAGE = (
    UnitUsage("postgresql@18-kestrel_db.service", 2.3, 184 * MB),
    UnitUsage("nativevm-mongodb@catalog_db.service", 1.1, 231 * MB),
    UnitUsage("nativevm-redis@kestrel_redis.service", 0.3, 49 * MB),
)


def cleanup_scan(server_id: str) -> CleanupScan:
    """What a busy server has lying around: some to clear, some to decide on, one in use."""
    old = [
        f"{NOW - timedelta(days=days):%Y%m%dT%H%M%SZ}-{sha}"
        for days, sha in ((26, "c41d0be"), (33, "5ea97f2"), (47, "08b3c6d"))
    ]
    return CleanupScan(
        server_id,
        DiskUsage("/", "/dev/sda1", total=160 * GB, free=99 * GB, available=91 * GB),
        (
            CleanupItem(
                Cleanup.APT, (Place("", "/var/cache/apt/archives", 412 * MB, 183),)
            ),
            CleanupItem(
                Cleanup.NPM,
                (
                    Place("deploy", "/home/deploy/.npm/_cacache", 640 * MB),
                    Place(
                        "root",
                        "/root/.npm/_cacache",
                        212 * MB,
                        skipped="In use by npm (PID 48377).",
                    ),
                ),
            ),
            CleanupItem(
                Cleanup.BUILDS,
                (Place("kestrel-api", "/srv/kestrel-api/shared/.cache/uv", 934 * MB),),
            ),
            CleanupItem(
                Cleanup.JOURNAL, (Place("", "/var/log/journal", 1740 * MB, 14),)
            ),
            CleanupItem(
                Cleanup.RELEASES,
                (
                    Place(
                        "kestrel-api",
                        "/srv/kestrel-api/releases",
                        1310 * MB,
                        names=tuple(old),
                    ),
                ),
            ),
        ),
    )


def main() -> None:
    theme.install(app)
    account = AccountServer()
    account.start()
    tmp = Path(tempfile.mkdtemp(prefix="nvm-shots-"))
    services = build_services(
        tmp / "data", secret_backend=InMemorySecrets(), ssh_config=tmp / "none"
    )
    services.account.grant(Plan.PRO)

    record = services.connections.save_server(
        ServerForm(
            "kestrel-prod-01", HOST, 22, "deploy", AuthMethod.PASSWORD, password="x",
            tags=("Kestrel",),
        )
    )
    for name, host, user, tag in (
        ("kestrel-staging", "203.0.113.41", "deploy", "Kestrel"),
        ("kestrel-worker-02", "203.0.113.57", "deploy", "Kestrel"),
        ("blog-vps", "198.51.100.12", "root", "Personal"),
    ):
        services.connections.save_server(
            ServerForm(name, host, 22, user, AuthMethod.PASSWORD, password="x", tags=(tag,))
        )

    real_status = services.connections.status

    def status(server_id: str) -> ServerStatus:
        if server_id == record.id:
            return ServerStatus(server_id, ConnectionState.CONNECTED)
        return real_status(server_id)

    async def snapshot(server_id: str):  # type: ignore[no-untyped-def]
        return replace(sample_snapshot(server_id), databases=DATABASES)

    async def poll(server_id: str, units: tuple[str, ...] = ()) -> MetricsSample:
        sample = sample_metrics(server_id)
        return replace(sample, units=(*sample.units, *DATABASE_USAGE))

    async def check_dns(server_id: str, names: tuple[str, ...]):  # type: ignore[no-untyped-def]
        return sample_dns()

    async def app_detail(server_id: str, name: str) -> AppDetail:
        return AppDetail(sample_snapshot(server_id).app(name) or AppStatus(name))

    services.connections.status = status  # type: ignore[method-assign]
    services.state.snapshot = snapshot  # type: ignore[method-assign]
    services.state.check_dns = check_dns  # type: ignore[method-assign]
    services.state.app_detail = app_detail  # type: ignore[method-assign]
    services.monitoring.poll = poll  # type: ignore[method-assign]

    # The databases: what the server can run, no updates waiting, a password kept for each
    # and a tunnel open to one, on the port it would have.
    async def database_updates(server_id: str, *, refresh: bool = False) -> tuple[()]:
        return ()

    async def database_support(server_id: str) -> Support:
        return Support(
            EngineSupport(("8.0",), installed="8.0"), EngineSupport(("8.2",), most_memory=4096)
        )

    services.databases.updates = database_updates  # type: ignore[method-assign]
    services.databases.support = database_support  # type: ignore[method-assign]
    for item in DATABASES.databases:
        services.credentials.store_database_password(record.id, item.name, "a sample password")
    tunnels = {"kestrel_db": Tunnel("kestrel_db", 24817, 5433)}
    services.tunnels.tunnel = lambda _id, name: tunnels.get(name)  # type: ignore[method-assign]
    services.tunnels.tunnels = lambda _id: tuple(tunnels.values())  # type: ignore[method-assign]

    async def scan(server_id: str) -> CleanupScan:
        return cleanup_scan(server_id)

    services.cleanup.scan = scan  # type: ignore[method-assign]

    for sample in history(record.id):
        services.metrics.append(sample)

    # The app page's live output: a believable gunicorn journal, then quiet.
    import asyncio  # noqa: PLC0415

    from nativevm.core.systemd import LogEntry, Priority  # noqa: PLC0415
    from nativevm.services.logs import LogBatch  # noqa: PLC0415

    warning = getattr(Priority, "WARNING", Priority.INFO)
    now = datetime.now(UTC)
    journal_lines = [
        ("[INFO] Starting gunicorn 23.0.0", Priority.INFO, 312),
        ("[INFO] Listening at: http://127.0.0.1:8001 (48211)", Priority.INFO, 311),
        ("[INFO] Using worker: uvicorn.workers.UvicornWorker", Priority.INFO, 311),
        ("[INFO] Booting worker with pid: 48214", Priority.INFO, 310),
        ("[INFO] Booting worker with pid: 48215", Priority.INFO, 310),
        ("[INFO] Application startup complete.", Priority.INFO, 309),
        ('127.0.0.1:51244 - "GET /health HTTP/1.1" 200', Priority.INFO, 240),
        ('127.0.0.1:51250 - "GET /v1/products?category=outdoor HTTP/1.1" 200', Priority.INFO, 182),
        ('127.0.0.1:51262 - "POST /v1/cart/items HTTP/1.1" 201', Priority.INFO, 121),
        ('127.0.0.1:51270 - "GET /v1/products/8812 HTTP/1.1" 200', Priority.INFO, 96),
        ("Slow query: product search took 812 ms", warning, 74),
        ('127.0.0.1:51288 - "GET /v1/orders/10442 HTTP/1.1" 200', Priority.INFO, 41),
        ('127.0.0.1:51301 - "POST /v1/checkout HTTP/1.1" 201', Priority.INFO, 12),
        ('127.0.0.1:51309 - "GET /health HTTP/1.1" 200', Priority.INFO, 3),
    ]
    entries = tuple(
        LogEntry(text, priority, now - timedelta(seconds=ago), unit="kestrel-api.service")
        for text, priority, ago in journal_lines
    )

    def journal(server_id: str, unit: str | None, *, on_batch, backlog=0, buffer=None):  # type: ignore[no-untyped-def]
        class Stream:
            running = True

            async def run(self) -> None:
                on_batch(LogBatch(entries))
                await asyncio.sleep(300)

            async def stop(self) -> None:
                return None

        stream = Stream()
        stream.unit = unit  # type: ignore[attr-defined]
        return stream

    services.monitoring.journal = journal  # type: ignore[method-assign]

    # A deploy that streams the agent's own progress lines, then keeps building. The
    # fetch names the branch tip's whole commit, and how it follows the running release.
    deploy_lines = [
        "Fetching https://github.com/kestrel/api.git (main)",
        "  at 4e81d07a3c9f52b6e0d14f8a7c2b95e3d6f01a48 Show delivery estimates",
        "  3 new commits since the running release (9f2c1ab).",
        f"Exporting 4e81d07 to releases/{now:%Y%m%dT%H%M%SZ}-4e81d07",
        "$ uv sync --frozen --python 3.12",
        "Using CPython 3.12.12",
        "Creating virtual environment at: .venv",
        "Resolved 38 packages in 4ms",
        "Prepared 6 packages in 1.21s",
        "Installed 38 packages in 96ms",
        " + fastapi==0.121.0",
        " + gunicorn==23.0.0",
        " + sqlalchemy==2.0.44",
        " + uvicorn==0.38.0",
    ]

    async def redeploy(server_id: str, name: str, *, on_line=None):  # type: ignore[no-untyped-def]
        for line in deploy_lines:
            if on_line is not None:
                on_line(line)
            await asyncio.sleep(0.05)
        await asyncio.sleep(300)

    services.deploy.redeploy = redeploy  # type: ignore[method-assign]

    # The release check finds this very build, so no update is offered over the launcher.
    release_api = latest_release(tmp / "latest-release.json", f"v{APP.version}")
    windows = build_windows(services, endpoints=account.endpoints, release_api=release_api)

    # The account window, as a new install opens on it.
    try:
        windows.start()
        settle(1.2)
        for top in QApplication.topLevelWidgets():
            if top.isVisible() and top.width() > 300:
                grab(top, "sign-in")
                top.hide()
                break
    except Exception as error:  # noqa: BLE001
        print("sign-in capture skipped:", error)

    window = windows.open_launcher()
    window.resize(WIDTH, HEIGHT)
    window.show()
    QTest.qWaitForWindowExposed(window)
    grab(window, "launcher")

    windows.mark_checked(record.id)
    window.enter_server(record)
    pump_until(app, lambda: window.model.snapshot is not None and window.model.sample is not None)
    window.activateWindow()

    window.view.set_advanced(True)
    window.go(base.OVERVIEW)
    grab(window, "overview")

    window.go(base.APPS)
    grab(window, "apps")

    window.open_app("kestrel-api", "deploys")
    grab(window, "app-deploys")

    window.open_app("kestrel-api", "overview")
    grab(window, "app-overview")

    window.go(base.DATABASES)
    grab(window, "databases")

    window.open_database("kestrel_db")
    grab(window, "database")

    window.go(base.CLEANUP)
    settle(1.0)
    grab(window, "cleanup")

    window.go(base.DOMAINS)
    grab(window, "domains")

    window.go(base.SSL)
    grab(window, "ssl")

    # Services: the rig's report, with Advanced mode's "All services".
    try:
        from test_screens import stub_services  # noqa: PLC0415

        class _Panel:  # the two attributes stub_services touches
            def __init__(self) -> None:
                self.services = services

                class _MP:
                    @staticmethod
                    def setattr(target: object, name: str, value: object) -> None:
                        setattr(target, name, value)

                self.monkeypatch = _MP()

            def record_calls(self, target: object, name: str, result: object = None) -> None:
                async def recorded(*args: object, **kwargs: object) -> object:
                    return result

                setattr(target, name, recorded)

        stub_services(_Panel())  # type: ignore[arg-type]
        window.go(base.SERVICES)
        settle(1.5)
        grab(window, "services")
    except Exception as error:  # noqa: BLE001
        print("services capture skipped:", error)

    # Cron jobs.
    try:
        from test_cron_ui import job  # noqa: PLC0415

        jobs = (
            job("nightly-backup", "0 2 * * *", "/usr/local/bin/backup --to s3://kestrel-backups"),
            job("clear-sessions", "@daily", "python manage.py clearsessions"),
            job("digest-email", "*/30 8-18 * * mon-fri", "npm run digest"),
            job("rotate-uploads", "15 4 * * sun", "find /srv/uploads -mtime +30 -delete",
                enabled=False),
        )

        async def listing(server_id: str):  # type: ignore[no-untyped-def]
            return jobs

        services.cron.jobs = listing  # type: ignore[method-assign]
        window.go(base.CRON)
        settle(1.5)
        grab(window, "cron")
    except Exception as error:  # noqa: BLE001
        print("cron capture skipped:", error)

    # A deploy in progress, on the app's Deploys tab.
    try:
        window.open_app("kestrel-api", "deploys")
        settle(0.5)
        window.app_page().deploy()
        settle(2.0)
        grab(window, "app-deploying")
    except Exception as error:  # noqa: BLE001
        print("deploy capture skipped:", error)

    # The new app wizard, on its Source step (see the note at the top).
    window.go(base.APPS)
    settle(0.4)
    window.new_app()
    wizard = window.modals.current
    wizard.frameworks.select("fastapi")
    wizard.next()
    wizard.source.repo.setText("https://github.com/kestrel/search.git")
    grab(window, "new-app")
    window.close()
    settle(0.3)
    services.shutdown()
    account.close()


if __name__ == "__main__":
    main()
