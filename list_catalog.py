from engine.catalog import CATALOG

for i, name in enumerate(sorted(CATALOG.keys()), 1):
    print(f"{i:>2}. {name}")

