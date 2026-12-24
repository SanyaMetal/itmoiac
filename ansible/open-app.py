"""Открывает локальный SSH-туннель до Service через мастер. Запускать в WSL."""

import ipaddress
import json
import os
import subprocess
from pathlib import Path

inventory = Path(__file__).with_name("inventory.ini")
master = json.loads(subprocess.check_output(
    ["ansible-inventory", "-i", str(inventory), "--host", "k8s-master"]
))
if "master_public_ip" not in master:
    raise SystemExit("Укажи master_public_ip в inventory.ini по образцу inventory.ini.example.")

address = ipaddress.IPv4Address(master["master_public_ip"])
key = Path(master["ansible_ssh_private_key_file"]).expanduser()
target = f"{master['ansible_user']}@{address}"
ssh = ["ssh", "-i", str(key), "-o", "ConnectTimeout=10", "-o", "IdentitiesOnly=yes"]

# Kubernetes назначает ClusterIP при создании Service.
service_ip = ipaddress.IPv4Address(subprocess.check_output(
    ssh + [target, "sudo -n runuser -u developer -- kubectl -n itmoiac "
                   "get service podscope -o jsonpath='{.spec.clusterIP}'"],
    text=True,
).strip())

print(f"Открой http://127.0.0.1:18080/  →  Service {service_ip}:80")
print("Оставь терминал открытым. Ctrl+C закроет только туннель.", flush=True)
os.execvp("ssh", ssh + [
    "-N", "-o", "ExitOnForwardFailure=yes",
    "-o", "ServerAliveInterval=20", "-o", "ServerAliveCountMax=3",
    "-L", f"127.0.0.1:18080:{service_ip}:80", target,
])
