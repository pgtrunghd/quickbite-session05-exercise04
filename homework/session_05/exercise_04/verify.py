#!/usr/bin/env python3
"""Verify Hibernate-generated tables and persistence across a restart."""
import json
from pathlib import Path
import subprocess
import time
from urllib.request import urlopen
import uuid

root = Path(__file__).resolve().parents[3]
out = Path(__file__).resolve().parent

def run(*args):
    return subprocess.check_output(args, cwd=root, text=True)

def sql(database, statement):
    return run("docker", "exec", "quickbite-db", "psql", "-U", "postgres", "-d", database, "-v", "ON_ERROR_STOP=1", "-Atc", statement).strip()

def wait_user():
    for attempt in range(90):
        try:
            with urlopen("http://127.0.0.1:18081/health/database", timeout=2) as response:
                if json.load(response)["database"] == "quickbite_user_db":
                    return
        except Exception:
            time.sleep(1)
    raise RuntimeError("User service did not become ready")

cfg = json.loads(run("docker", "compose", "config", "--format", "json"))
rows = [json.loads(line) for line in run("docker", "compose", "ps", "--format", "json").splitlines() if line]
assert len(rows) == 4 and all(row["State"] == "running" and row["Health"] == "healthy" for row in rows)
report = ["PASS: all four backend containers are running and healthy."]
for name, tables in {"user": {"users", "user_addresses", "user_wallets"}, "restaurant": {"restaurants"}, "order": {"orders"}, "notification": {"notifications"}}.items():
    database = f"quickbite_{name}_db"
    actual = set(sql(database, "SELECT tablename FROM pg_tables WHERE schemaname = 'public'").splitlines())
    assert tables <= actual, (database, actual)
    port = cfg["services"]["quickbite-" + name]["environment"]["SERVER_PORT"]
    with urlopen(f"http://127.0.0.1:{port}/health/database", timeout=10) as response:
        assert json.load(response) == {"service": name + "-service", "database": database, "result": 1}
    assert "spring.jpa.hibernate.ddl-auto=update" in (root / f"{name}-service/src/main/resources/application.properties").read_text()
    report.append(f"PASS: {database} contains {', '.join(sorted(tables))}; HTTP endpoint confirms database connection.")
foreign_keys = sql("quickbite_user_db", "SELECT count(*) FROM information_schema.table_constraints WHERE constraint_type = 'FOREIGN KEY' AND table_name IN ('user_addresses', 'user_wallets')")
assert foreign_keys == "2", foreign_keys
report.append("PASS: user_addresses and user_wallets have foreign keys to users.")
email = "ddl-verification-" + uuid.uuid4().hex + "@example.invalid"
try:
    sql("quickbite_user_db", f"INSERT INTO users(email) VALUES ('{email}')")
    run("docker", "compose", "restart", "quickbite-user")
    wait_user()
    assert sql("quickbite_user_db", f"SELECT count(*) FROM users WHERE email = '{email}'") == "1"
    report.append("PASS: test row remains after user-service restart with ddl-auto=update.")
finally:
    sql("quickbite_user_db", f"DELETE FROM users WHERE email = '{email}'")
(out / "tables-after.txt").write_text(run("docker", "exec", "quickbite-db", "psql", "-U", "postgres", "-d", "quickbite_user_db", "-c", "\\dt"))
logs = run("docker", "compose", "logs", "--no-color", "quickbite-user")
# Store only schema generation lines; exclude datasource settings and credentials.
ddl = [line for line in logs.splitlines() if "Hibernate:" in line and ("create table" in line or "alter table" in line)]
assert any("create table users" in line for line in ddl), "No Hibernate table-generation evidence"
(out / "hibernate-ddl.log").write_text("\n".join(ddl) + "\n")
(out / "compose-ps.txt").write_text(run("docker", "compose", "ps"))
(out / "verification.txt").write_text("\n".join(report) + "\n")
print("\n".join(report))
