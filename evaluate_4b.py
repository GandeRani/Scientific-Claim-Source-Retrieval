import argparse
import ast
from pathlib import Path
import pandas as pd


def mrr_at_k(gold, pred, k):
    total = 0.0
    for post_id, correct_uid in gold.items():
        ranked = pred.get(post_id, [])[:k]
        total += 1.0 / (ranked.index(correct_uid) + 1) if correct_uid in ranked else 0.0
    return total / len(gold) if gold else 0.0


def main():
    parser = argparse.ArgumentParser(description="Evaluate scientific claim source retrieval predictions.")
    parser.add_argument("--gold", required=True, help="Gold TSV with post_id and cord_uid columns")
    parser.add_argument("--pred", required=True, help="Prediction TSV with post_id and preds columns")
    args = parser.parse_args()

    gold_df = pd.read_csv(args.gold, sep="\t", dtype=str)
    pred_df = pd.read_csv(args.pred, sep="\t", dtype=str)
    if not {"post_id", "cord_uid"}.issubset(gold_df.columns):
        raise ValueError("Gold file must contain post_id and cord_uid columns")
    if not {"post_id", "preds"}.issubset(pred_df.columns):
        raise ValueError("Prediction file must contain post_id and preds columns")
    if gold_df["post_id"].duplicated().any():
        raise ValueError("Duplicate post_id values found in gold file")
    if pred_df["post_id"].duplicated().any():
        raise ValueError("Duplicate post_id values found in prediction file")

    gold = dict(zip(gold_df.post_id, gold_df.cord_uid))
    pred = {post_id: ast.literal_eval(value) for post_id, value in zip(pred_df.post_id, pred_df.preds)}
    missing = set(gold) - set(pred)
    if missing:
        print(f"WARNING: {len(missing)} tweets have no prediction (scored 0)")
    for k in (1, 5, 10):
        print(f"MRR@{k}: {mrr_at_k(gold, pred, k):.4f}")


if __name__ == "__main__":
    main()
