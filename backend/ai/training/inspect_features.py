from features import token_features

tokens = ["please", "wash", "3", "shirts"]

for index, token in enumerate(tokens):
    features = token_features(tokens, index)

    print(f"\nTOKEN: {token}")

    for key, value in features.items():
        print(f"  {key:<20} = {value}")