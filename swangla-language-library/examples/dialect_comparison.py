"""Example: comparing general Manchati/Pattani vs Chamba-Lahuli without merging."""

from swangla import DialectComparator

cmp = DialectComparator().compare("general_manchati_pattani", "chamba_lahuli")
print("Shared glosses:", cmp["shared_gloss_count"])
print("Folded-identical:", cmp["identical_folded_count"])
print("Variants:", cmp["variant_count"])
print("Mean normalized similarity:", cmp["mean_normalized_similarity"])
for pair in cmp["variant_pairs"][:5]:
    print(" ", pair)
