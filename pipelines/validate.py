"""
trying to set up great expectations for data quality checks
docs are kind of confusing, v3 api is different from all the tutorials
"""
import great_expectations as gx

# TODO: figure out the v3 context API
# context = gx.DataContext()  # this was v2

# v3 apparently needs this?
context = gx.get_context()

# ok so now i need a datasource... 
# spent 30min reading docs
# the pandas datasource setup changed completely

datasource = context.sources.add_pandas("billing_source")

# i think this is right?
# asset = datasource.add_csv_asset("billing_csv", filepath_or_buffer="...")

# honestly not sure this is the right approach for postgres data
# might need the sql datasource instead
# leaving this for tomorrow

print("gx version:", gx.__version__)
print("context type:", type(context))
