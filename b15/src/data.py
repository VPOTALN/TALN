"""Chargement ESCI et séparation train / validation / test (par requête)."""
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

def load_esci(data_dir, locale="us", n_train=3000, n_test=800, seed=42):
    ex = pd.read_parquet(f"{data_dir}/shopping_queries_dataset_examples.parquet")
    ex = ex[(ex.product_locale == locale) & (ex.small_version == 1)]
    rng = np.random.default_rng(seed)
    keep = []
    for split, n in (("train", n_train), ("test", n_test)):
        ids = np.sort(ex[ex.split == split].query_id.unique())
        keep += list(rng.choice(ids, min(n, len(ids)), replace=False))
    ex = ex[ex.query_id.isin(keep)]
    # Stream only consumed columns and retain only sampled product IDs. The
    # source product Parquet is >1 GB; loading it whole can exhaust student RAM.
    wanted = set(ex.product_id)
    product_path = f"{data_dir}/shopping_queries_dataset_products.parquet"
    parts = []
    parquet = pq.ParquetFile(product_path)
    columns = ["product_id", "product_title", "product_description", "product_locale"]
    for batch in parquet.iter_batches(batch_size=65536, columns=columns):
        part = batch.to_pandas()
        part = part[(part.product_locale == locale) & part.product_id.isin(wanted)]
        if not part.empty:
            parts.append(part)
    pr = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=columns)
    return ex.merge(pr, on=["product_id", "product_locale"], how="left")

def load_demo(path="demo_data.csv"):
    return pd.read_csv(path)

def split_data(df, val_ratio=0.2, seed=42):
    """Le test officiel reste intact ; la validation est tirée du train, par query_id."""
    train, test = df[df.split == "train"], df[df.split == "test"]
    ids = np.sort(train.query_id.unique())
    np.random.default_rng(seed).shuffle(ids)
    val_ids = set(ids[:max(1, int(len(ids) * val_ratio))])
    is_val = train.query_id.isin(val_ids)
    return train[~is_val].copy(), train[is_val].copy(), test.copy()
