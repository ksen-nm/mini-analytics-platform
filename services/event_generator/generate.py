import json
import time
import uuid
from datetime import datetime, timezone
from random import choice, randint, random

from faker import Faker
from kafka import KafkaProducer

fake = Faker()

BROKER = "localhost:9092"
TOPIC = "game_events"

EVENT_TYPES = ["session_start", "level_complete", "purchase", "session_end"]
COUNTRIES = ["US", "IN", "FI", "DE", "BR", "CA", "GB"]
DEVICES = ["ios", "android"]

def iso_now():
    return datetime.now(timezone.utc).isoformat()

def make_event(player_id: str, session_id: str):
    event_type = choice(EVENT_TYPES)
    event = {
        "event_id": str(uuid.uuid4()),
        "event_time": iso_now(),
        "player_id": player_id,
        "session_id": session_id,
        "event_type": event_type,
        "country": choice(COUNTRIES),
        "device": choice(DEVICES),
        "properties": {}
    }

    # A/B assignment (simple)
    if random() < 0.2:
        event["experiment_id"] = "new_shop_ui"
        event["variant"] = choice(["control", "treatment"])
    else:
        event["experiment_id"] = "default_shop_ui"

    # Purchases
    if event_type == "purchase":
        event["amount"] = round(randint(1, 50) + random(), 2)
        event["properties"]["currency"] = "USD"

    # Level completion stats
    if event_type == "level_complete":
        event["properties"]["level"] = randint(1, 50)
        event["properties"]["duration_sec"] = randint(10, 600)
        event["properties"]["coins_earned"] = randint(5, 2000)

    return event

def main():
    producer = KafkaProducer(
        bootstrap_servers=BROKER,
        value_serializer=lambda v: json.dumps(v).encode("utf-8"),
    )

    players = [str(uuid.uuid4()) for _ in range(200)]
    sessions = {p: str(uuid.uuid4()) for p in players}

    print(f"Sending events to {TOPIC} on {BROKER} ... Ctrl+C to stop")
    while True:
        for _ in range(50):  # 50 events/second
            p = choice(players)
            if random() < 0.05:
                sessions[p] = str(uuid.uuid4())  # new session sometimes
            evt = make_event(p, sessions[p])
            producer.send(TOPIC, evt)
        producer.flush()
        time.sleep(1)

if __name__ == "__main__":
    main()