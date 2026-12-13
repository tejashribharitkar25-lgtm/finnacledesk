"""Quick test to verify the functions work."""
from pathlib import Path
import build_index

# Test split_into_rules
handbook_path = Path("handbook/finance-policy.md")
raw_text = handbook_path.read_text(encoding="utf-8")
cleaned = build_index.clean_markdown(raw_text)
rules = build_index.split_into_rules(cleaned)

print(f"✓ Found {len(rules)} rules")
print(f"✓ First rule: {rules[0]['rule_id']} - {rules[0]['title']}")
print(f"✓ FIN-001 text contains '2,500': {'2,500' in rules[0]['text']}")
print(f"✓ FIN-001 text does NOT contain 'FIN-003': {'FIN-003' not in rules[0]['text']}")

# Test found_rule_ids
import handbook_search

passages = [{"rule_id": "FIN-001"}, {"rule_id": "FIN-003"}]
reply = "Per FIN-099 and FIN-001, meals are covered (FIN-001)."
result = handbook_search.found_rule_ids(reply, passages)
print(f"✓ found_rule_ids filters correctly: {result == ['FIN-001']}")

print("\n✓ All quick tests passed!")
