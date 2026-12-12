from matching import matches

assert matches(
    "Cordless Drill",
    "DeWalt 20V Cordless Drill Driver Kit",
)
assert not matches("Cordless Drill", "Cordless Phone")
assert matches("Hammer", "Claw Hammer")
assert not matches("!!!", "Claw Hammer 16 oz")

print("all tests passed")
