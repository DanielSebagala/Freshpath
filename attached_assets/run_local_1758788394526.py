from app.utils.context import build_context
from app.utils.scoring import score_user

if __name__ == "__main__":
    ctx = build_context()  # loads Iron+Zinc, idf, LR maps
    # Example user
    user = {
        "biological_sex": "female",
        "diet_type": ["vegetarian_diet"],
        "physical_discomforts": ["fatigue","cold_hands_and_feet"]
    }
    results = score_user(user, ctx, top_k=2)
    for r in results:
        print(f"{r['name']}: score={r['score']:.2f}, prob={r['probability']:.2%}, matches={r['matched_keys']}")
