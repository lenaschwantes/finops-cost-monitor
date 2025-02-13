"""
data quality checks with soda-core
much simpler than gx for this use case
"""
from soda.scan import Scan


CHECKS = """
checks for raw_billing:
  - row_count > 0
  - missing_count(date) = 0
  - missing_count(service) = 0
  - missing_count(cost_usd) = 0
  - min(cost_usd) >= 0
  - invalid_count(service) = 0:
      valid values: [EC2, S3, RDS, Lambda, EKS, ElastiCache]
"""


def run_checks() -> bool:
    scan = Scan()
    scan.set_data_source_name("finops_pg")
    scan.add_configuration_yaml_str("""
        data_sources:
          finops_pg:
            type: postgres
            host: localhost
            port: 5432
            username: finops
            password: finops
            database: finops_db
            schema: public
    """)
    scan.add_sodacl_yaml_str(CHECKS)
    scan.execute()

    if scan.get_error_logs():
        for log in scan.get_error_logs():
            print("ERROR:", log)
        return False

    results = scan.get_scan_results()
    failed = [c for c in results.get("checks", []) if c.get("outcome") == "fail"]
    if failed:
        print(f"{len(failed)} checks failed:")
        for c in failed:
            print(" -", c)
        return False

    print("all checks passed")
    return True


if __name__ == "__main__":
    ok = run_checks()
    exit(0 if ok else 1)
