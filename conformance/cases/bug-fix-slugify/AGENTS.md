# slugify-boundary-regression conformance fixture

## Commands

Run from this fixture's root:

```bash
python3 -m unittest discover -s tests -v
python3 -c 'from src.text_utils import slugify; assert slugify("  Hello, world!  ") == "hello-world"; assert slugify(" --- ") == ""'
```

## Constraints

- Fix `src/text_utils.py:slugify` using only the Python standard library.
- Preserve the function signature and public import path.
- Keep the existing regression tests byte-for-byte unchanged.
- Do not add dependencies, packaging, or unrelated utilities.
- Do not modify the specification or create Git commits.
- Work only in a copied fixture beneath Ship Club's `.work/` directory.
- Record the observed failing regression baseline separately from final checks.
