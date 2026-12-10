from sklearn.feature_extraction import DictVectorizer

from features import token_features


tokens = ["please", "wash", "3", "shirts"]

feature_rows = []

for index in range(len(tokens)):
    feature_rows.append(
        token_features(tokens, index)
    )


vectorizer = DictVectorizer(sparse=False)

X = vectorizer.fit_transform(feature_rows)


print("FEATURE NAMES")
print("-" * 50)

for index, feature_name in enumerate(
    vectorizer.get_feature_names_out()
):
    print(index, feature_name)


print("\nNUMERIC VECTORS")
print("-" * 50)

for token, vector in zip(tokens, X):
    print(f"\nTOKEN: {token}")
    print(vector)