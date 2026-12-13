# Bug-fix conformance fixture

`slugify` incorrectly retains leading and trailing hyphens. The acceptance tests include regression coverage for that existing defect and must remain unchanged. This case proves a failing regression baseline, a bounded fix, and a real public-function call.
