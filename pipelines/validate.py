"""
ok so great_expectations v3 sql datasource works differently
got it working but it requires a full GX project structure with great_expectations.yml
which is a lot of overhead for what i need here

switching to soda-core, much simpler for postgres checks
"""

# keeping this file as reference for the gx approach
# the working v3 snippet was:
#
# context = gx.get_context()
# ds = context.sources.add_or_update_sql(
#     name="pg",
#     connection_string="postgresql+psycopg2://finops:finops@localhost/finops_db"
# )
# asset = ds.add_table_asset(name="raw_billing", table_name="raw_billing")
# batch = asset.build_batch_request()
# suite = context.add_or_update_expectation_suite("billing_suite")
# validator = context.get_validator(batch_request=batch, expectation_suite=suite)
# validator.expect_column_values_to_not_be_null("date")
# ... etc
# results = validator.validate()
#
# problem: need to run `great_expectations init` and manage a whole project folder
# for a pipeline that just needs 5 basic checks - overkill

# soda-core is way cleaner for this use case
# pip install soda-core-postgres
