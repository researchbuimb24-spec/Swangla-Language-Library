"""Example: querying the Swangla/Pattani historical dictionary."""

from swangla import Dictionary

d = Dictionary()
print(f"Total historical entries: {len(d)}")
for entry in d.search("water"):
    print(f"  [{entry.variety_scope}] {entry.id}: {entry.headword} = {entry.english}")
print("Progress:", d.progress_report()["percent_of_target"], "% of 400,000 target")
