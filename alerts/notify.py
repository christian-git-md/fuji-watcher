import requests


def send_ntfy(topic, title, message, priority="max", tags="rotating_light"):
    response = requests.post(
        f"https://ntfy.sh/{topic}",
        data=message.encode(),
        headers={"Title": title, "Priority": priority, "Tags": tags},
        timeout=10,
    )
    response.raise_for_status()
