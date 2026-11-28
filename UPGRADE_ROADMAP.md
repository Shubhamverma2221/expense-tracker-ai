# Possible improvements

These are ideas for future work, not implemented features or claims of experience.

1. **Import reliability:** Define a duplicate policy and stable source identifiers; add import history and structured error reports. Test repeat imports and concurrent requests.
2. **More sources:** Add JSON ingestion with an explicit schema and tests for missing, malformed and unexpected fields. Keep input limits and document all-or-nothing behavior.
3. **Reporting and modeling:** Explore a normalized category table and indexed reporting queries. Compare query plans and timings using representative data before making performance claims.
4. **Production operations:** Choose and configure a production database, secrets, backups, HTTPS, monitoring and a deployment process. Verify recovery and user isolation.
5. **Larger workloads:** If volume justifies it, prototype an isolated batch pipeline using a distributed framework such as PySpark and evaluate its operational cost. The current application does not use PySpark.
6. **Optional intelligence:** Only call a feature AI after implementing and evaluating an actual model or service, with clear privacy and reliability considerations.
