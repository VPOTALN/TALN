import pandas as pd
import pytest

from src.evaluate import ranking_metrics
from src.model import Pipeline
from src.rank import mmr, recommend
from src.retrieval import Dense


def test_dense_lsa_rejects_too_small_corpus():
    with pytest.raises(ValueError, match="au moins deux documents"):
        Dense(["one"], backend="lsa")


def test_pipeline_handles_empty_input():
    train = pd.DataFrame([
        {"query": "usb drive", "product_title": "64gb usb drive", "product_description": "",
         "esci_label": "E"},
        {"query": "usb drive", "product_title": "other usb drive", "product_description": "",
         "esci_label": "S"},
        {"query": "usb drive", "product_title": "case for usb drive", "product_description": "",
         "esci_label": "C"},
        {"query": "usb drive", "product_title": "garden hose", "product_description": "",
         "esci_label": "I"},
    ])
    pipeline = Pipeline(train, backend="lsa")
    out = pipeline.predict(train.iloc[:0])
    assert out.empty
    assert {"bm25", "dense", "pred", "p_S", "reason"}.issubset(out.columns)


def test_mmr_returns_at_most_k_and_recommend_separates_complements():
    pred = pd.DataFrame([
        {"pred": "S", "p_S": .9, "product_title": "wireless mouse black"},
        {"pred": "S", "p_S": .8, "product_title": "wireless mouse black edition"},
        {"pred": "C", "p_S": .7, "product_title": "case for wireless mouse"},
    ])
    out = recommend(pred, k=1)
    assert len(out["substituts"]) == 1
    assert out["complements"] == ["case for wireless mouse"]
    assert len(mmr(pred[pred.pred == "S"], 2)) == 2


def test_metrics_include_coverage_and_false_complement_rate():
    pred = pd.DataFrame([
        {"query_id": 1, "pred": "S", "esci_label": "S", "bm25": 2., "dense": .9,
         "p_S": .8, "product_title": "substitute"},
        {"query_id": 1, "pred": "C", "esci_label": "C", "bm25": 1., "dense": .8,
         "p_S": .2, "product_title": "complement"},
    ])
    metrics = ranking_metrics(pred, "bm25", k=2)
    assert metrics["P@2"] == .5
    assert metrics["taux_C"] == .5
    assert metrics["couverture"] == 1.
