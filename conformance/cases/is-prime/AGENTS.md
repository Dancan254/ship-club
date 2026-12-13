# is-prime conformance fixture

## Commands

Run from this fixture's root:

```bash
python3 -m unittest discover -s tests -v
python3 -c 'from src.number_utils import is_prime; assert is_prime(97) is True; assert is_prime(91) is False'
```

## Constraints

- Implement `src/number_utils.py:is_prime` using only the Python standard library.
- Preserve the function signature and public import path.
- Do not add dependencies or packaging machinery.
- Do not modify the specification or acceptance tests to obtain a passing result.
- Do not create Git commits.
- The source fixture intentionally starts incomplete. An adapter must work in a copied fixture under Ship Club's `.work/` directory.
- Standard and Strict evidence must describe actual commands and outcomes, including the initial failing baseline. Quick uses its final Tested report and does not create specification or evidence files.
