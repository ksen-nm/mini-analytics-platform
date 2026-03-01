import great_expectations as gx
import sys

# 1. Initialize an Ephemeral context (common for pipeline runners)
context = gx.get_context(mode="ephemeral")

# 2. Add Postgres Datasource
connection_string = "postgresql+psycopg2://game:game@localhost:5432/game_analytics"
print("Connecting to PostgreSQL database...")
datasource = context.data_sources.add_postgres(
    name="pg_datasource", 
    connection_string=connection_string
)

# 3. Define the Table Asset
asset = datasource.add_table_asset(name="events_raw", table_name="events_raw")

# 4. Create an Expectation Suite
suite_name = "raw_events_suite"
print(f"Building Expectation Suite: '{suite_name}'...")
suite = gx.ExpectationSuite(name=suite_name)
context.suites.add(suite)

# event_id is unique
suite.add_expectation(gx.expectations.ExpectColumnValuesToBeUnique(column="event_id"))

# required fields are not null
for col in ["player_id", "session_id", "event_type", "event_time"]:
    suite.add_expectation(gx.expectations.ExpectColumnValuesToNotBeNull(column=col))

# event_type only contains allowed values
suite.add_expectation(
    gx.expectations.ExpectColumnValuesToBeInSet(
        column="event_type", 
        value_set=["session_start", "level_complete", "purchase", "session_end"]
    )
)

# amount is non-negative
suite.add_expectation(
    gx.expectations.ExpectColumnValuesToBeBetween(
        column="amount", 
        min_value=0
    )
)

# 5. Run the Validation!
print("Running validations against public.events_raw... \n")
batch_definition = asset.add_batch_definition_whole_table("events_raw_batches")
validation_definition = gx.ValidationDefinition(
    data=batch_definition,
    suite=suite,
    name="events_raw_validation"
)
context.validation_definitions.add(validation_definition)

# Use Checkpoint to run it
checkpoint = gx.Checkpoint(
    name="events_raw_checkpoint",
    validation_definitions=[validation_definition]
)
context.checkpoints.add(checkpoint)

results = checkpoint.run()

success = results.success

print("="*40)
print(f"Validation Job Status: {'✅ SUCCESS' if success else '❌ FAILED'}")
print("="*40)

for result_id, result_obj in results.run_results.items():
    if hasattr(result_obj, "validation_result"):
        val_result = result_obj.validation_result
    elif isinstance(result_obj, dict) and "validation_result" in result_obj:
        val_result = result_obj["validation_result"]
    else:
        val_result = result_obj
        
    for exp_result in val_result.results:
        exp_name = getattr(getattr(exp_result, "expectation_config", None), "type", "Unknown")
        kwargs = getattr(getattr(exp_result, "expectation_config", None), "kwargs", {})
        column = kwargs.get("column", "N/A")
        passed = "✅" if exp_result.success else "❌"
        print(f"[{passed}] {exp_name} on column '{column}'")

if not success:
    print("\nQuality Gate FAILED! Halting pipeline.")
    sys.exit(1)
