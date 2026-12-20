import unittest
from web import app


class TestFlaskIntegration(unittest.TestCase):

    def setUp(self):
        self.client = app.test_client()

    def test_home_page(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Arumugam Calculator", response.data)





    def test_addition(self):
        response = self.client.post(
            "/",
            data={
                "a": "10",
                "b": "5",
                "operation": "add"
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Result: 15.0", response.data)




    def test_subtraction(self):
        response = self.client.post(
            "/",
            data={
                "a": "10",
                "b": "5",
                "operation": "subtract"
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Result: 5.0", response.data)




    def test_multiplication(self):
        response = self.client.post(
            "/",
            data={
                "a": "10",
                "b": "5",
                "operation": "multiply"
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Result: 50.0", response.data)


    def test_division(self):
        response = self.client.post(
            "/",
            data={
                "a": "10",
                "b": "5",
                "operation": "divide"
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Result: 2.0", response.data)



    def test_division_by_zero(self):
        response = self.client.post(
            "/",
            data={
                "a": "10",
                "b": "0",
                "operation": "divide"
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Cannot divide by zero", response.data)




if __name__ == "__main__":
    unittest.main()
