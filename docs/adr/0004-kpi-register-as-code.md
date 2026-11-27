# ADR 0004: KPI register as code

**Status:** Accepted

## Context
Definitions lived in emails and slide notes. The same name ("jobs created", "turnover") meant different things in different reports, and nobody owned the definitions.

## Decision
- `semantic/metrics.yml` is the **single register**. It records each measure's definition, source, owner, refresh schedule, the dashboards that use it and known caveats. Owners marked "(confirm)" are pending sign-off.
- `docs/metric-dictionary.md` is **generated** from the YAML.
- Tests fail the build if any of these are true:
  - a DAX measure isn't registered, or a registered measure doesn't exist
  - home tables disagree
  - a `sql_reference` file is missing
  - the dictionary is out of date

## Consequences
- The documentation can't drift from the model.
- Reviewing a KPI change means reviewing a diff to one YAML entry and one DAX block.
