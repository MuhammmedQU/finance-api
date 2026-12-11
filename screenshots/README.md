# Screenshots

Genuine Swagger UI (http://127.0.0.1:8000/docs) screenshots of the running API,
captured by driving a headless Edge browser against a temporary database:

| # | File | Request | Result |
|---|------|---------|--------|
| 1 | `01_post_201.png` | POST /records, valid body | 201 |
| 2 | `02_get_all_200.png` | GET /records | 200 |
| 3 | `03_get_one_200.png` | GET /records/1 | 200 |
| 4 | `04_delete_200.png` | DELETE /records/1 | 200 |
| 5 | `05_unauthorized_401.png` | GET /records with a wrong X-Token | 401 |
| 6 | `06_not_found_404.png` | GET /records/999 | 404 |
| 7 | `07_validation_422.png` | POST /records with `amount: -5` | 422 |

If your instructor wants screenshots you took yourself, repeat the requests in Swagger UI
(type `secret-token-123` into the `x-token` field, click Try it out, then Execute).