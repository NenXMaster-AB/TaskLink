# desktop_agent/agent.py
import time
import sys
import os
from typing import Optional

import requests

try:
    import tomllib  # Python 3.11+
except ModuleNotFoundError:
    import tomli as tomllib  # type: ignore

from openai import OpenAI

CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config.toml")


def load_config():
    with open(CONFIG_PATH, "rb") as f:
        return tomllib.load(f)


def save_config(cfg):
    lines = []
    for key, value in cfg.items():
        if isinstance(value, str):
            lines.append(f'{key} = "{value}"')
        else:
            lines.append(f"{key} = {value}")
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def init_desktop(cfg):
    """
    Call backend /api/desktop/init to get device_id + pairing_code.
    You then go to mobile web UI and enter pairing_code.
    After pairing, /api/mobile/pair will give device_token.
    """
    backend_url = cfg["backend_url"]
    name = os.environ.get("TASKLINK_DEVICE_NAME", "My Desktop")

    resp = requests.post(
        f"{backend_url}/api/desktop/init",
        json={"name": name},
        timeout=10,
    )
    resp.raise_for_status()
    data = resp.json()
    device_id = data["device_id"]
    pairing_code = data["pairing_code"]

    print(f"Device initialized with id={device_id}")
    print("Pairing code (turn into QR if you want):")
    print(f"  {pairing_code}")
    print("On your iPhone/mobile, open the web UI and enter this code to pair.")

    cfg["device_id"] = device_id
    save_config(cfg)


def wait_for_device_token(cfg):
    """
    In this v0, you manually paste the device_token from mobile after pairing.
    You could automate with an endpoint that the agent polls.
    """
    if cfg.get("device_token"):
        return

    print("\nAfter pairing on mobile, paste the device token here.")
    token = input("Device token: ").strip()
    if not token:
        print("Empty token, abort.")
        sys.exit(1)

    cfg["device_token"] = token
    save_config(cfg)
    print("Device token saved.\n")


def run_task_with_llm(task_description: str) -> str:
    """
    Very minimal 'agent': ask OpenAI to produce instructions or
    a summary for what should be done on this desktop.

    Currently DOES NOT execute any commands, only returns text.
    You can later wire this into an execution sandbox.
    """
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        return (
            "No OPENAI_API_KEY set. Here is the original task description:\n\n"
            + task_description
        )

    client = OpenAI(api_key=api_key)
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a desktop automation planner. "
                    "Given a task description, you output a clear, concise "
                    "set of steps or commands that a user could run on their PC. "
                    "You DO NOT actually execute anything; just describe."
                ),
            },
            {
                "role": "user",
                "content": task_description,
            },
        ],
    )
    return resp.choices[0].message.content.strip()


def poll_and_process_tasks(cfg):
    backend_url = cfg["backend_url"]
    device_token = cfg["device_token"]
    poll_interval = cfg.get("poll_interval", 10)

    headers = {"X-Device-Token": device_token}

    print("Starting desktop agent loop...")
    while True:
        try:
            resp = requests.get(
                f"{backend_url}/api/desktop/tasks",
                headers=headers,
                params={"status": "pending"},
                timeout=15,
            )
            if resp.status_code == 401:
                print("Invalid device token. Exiting.")
                break
            resp.raise_for_status()
            data = resp.json()
            tasks = data.get("tasks", [])

            if tasks:
                print(f"Found {len(tasks)} pending task(s).")
            for task in tasks:
                task_id = task["id"]
                description = task["description"]

                print(f"\n--- Task {task_id} ---")
                print(description)
                print("---------------------")

                # Mark as running
                requests.patch(
                    f"{backend_url}/api/desktop/tasks/{task_id}",
                    headers=headers,
                    json={"status": "running", "result": None},
                    timeout=10,
                )

                try:
                    result_text = run_task_with_llm(description)
                    status = "completed"
                except Exception as e:
                    result_text = f"Error while processing task: {e}"
                    status = "failed"

                # Send result back
                requests.patch(
                    f"{backend_url}/api/desktop/tasks/{task_id}",
                    headers=headers,
                    json={"status": status, "result": result_text},
                    timeout=10,
                )

                print(f"Task {task_id} marked {status}.")
            time.sleep(poll_interval)
        except KeyboardInterrupt:
            print("Stopping agent.")
            break
        except Exception as e:
            print(f"Error in poll loop: {e}")
            time.sleep(poll_interval)


def main():
    cfg = load_config()

    if not cfg.get("device_id"):
        init_desktop(cfg)
        print("\nNow go pair this device from mobile using the pairing code above.\n")

    wait_for_device_token(cfg)
    poll_and_process_tasks(cfg)


if __name__ == "__main__":
    main()
