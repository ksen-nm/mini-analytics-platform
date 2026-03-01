CREATE TABLE IF NOT EXISTS events_raw (
  event_id TEXT PRIMARY KEY,
  event_time TIMESTAMP NOT NULL,
  player_id TEXT NOT NULL,
  session_id TEXT,
  event_type TEXT NOT NULL,
  country TEXT,
  device TEXT,
  experiment_id TEXT,
  variant TEXT,
  amount NUMERIC,
  properties JSONB
);

CREATE TABLE IF NOT EXISTS fraud_alerts (
  alert_id SERIAL PRIMARY KEY,
  event_time TIMESTAMP NOT NULL,
  player_id TEXT NOT NULL,
  reason TEXT NOT NULL,
  severity TEXT NOT NULL,
  raw_event JSONB NOT NULL
);