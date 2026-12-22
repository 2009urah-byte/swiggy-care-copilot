
import unittest
import numpy as np
import pandas as pd
from fastapi.testclient import TestClient

from app import app
from src.predict import predict_one, predict_batch


class TestSwiggyCareCopilot(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)

    def test_health_endpoint(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "healthy")

    def test_predict_risk_rejects_invalid_payload(self):
        response = self.client.post(
            "/predict-risk",
            json={"order_id": "INVALID_ORDER"}
        )
        self.assertEqual(response.status_code, 422)

    def test_triage_rejects_empty_ticket(self):
        response = self.client.post(
            "/triage",
            json={"ticket_text": ""}
        )
        self.assertEqual(response.status_code, 422)

    def test_ask_rejects_missing_session_id(self):
        response = self.client.post(
            "/ask",
            json={"message": "I need help with my order"}
        )
        self.assertEqual(response.status_code, 422)

    def test_single_and_batch_prediction_agreement(self):
        orders = pd.read_csv("data/processed/orders_clean.csv").head(20)

        batch_results = predict_batch(orders)

        single_probabilities = []

        for _, order in orders.iterrows():
            result = predict_one(order.to_dict())
            single_probabilities.append(
                float(result["refund_risk_probability"])
            )

        batch_probabilities = batch_results[
            "refund_risk_probability"
        ].to_numpy(dtype=float)

        np.testing.assert_allclose(
            single_probabilities,
            batch_probabilities,
            rtol=0,
            atol=1e-9
        )


if __name__ == "__main__":
    unittest.main()
