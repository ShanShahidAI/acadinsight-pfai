# AcadInsight — Build verification

## Actual ML results (seed 42)
Raw records: 6,607; cleaned: 6,606. Train/validation/test: 4,624 / 991 / 991. Ten input features; no target leakage. The three candidates per task were compared on validation; only winners evaluated on held-out test and serialized.

| Classification model | Validation accuracy | Validation F1-Macro |
|---|---:|---:|
| Logistic Regression (selected) | 84.16% | 84.03% |
| Decision Tree | 69.93% | 70.38% |
| Random Forest | 81.23% | 80.94% |

| Regression model | Validation RMSE | Validation MAE |
|---|---:|---:|
| Linear Regression (selected) | 2.5484 | 0.9726 |
| Decision Tree | 2.9409 | 1.6434 |
| Random Forest | 2.6675 | 1.2032 |

Final held-out results: Logistic Regression accuracy 86.07%, macro F1 85.89%, macro precision 84.49%, macro recall 87.89%. Linear Regression MAE 0.8891 points, RMSE 2.1830 points, R² 0.6775. K-Means k=2, test silhouette 0.1201 (weak separation). Default live prediction through HTTP: 66.77 / 100, Developing. Changing study hours from default 20 to 30 produced a 2.99 point model-estimated increase (not a causal claim).

## Checks executed
- 8/8 Python unittest tests passed: calculations, data quality, invalid input, page/static routes, live fitted prediction and history, exports, what-if, and student/marks/GPA/attendance workflow with isolated SQLite.
- Notebook executed successfully, 20 cells with real output, including charts.
- JavaScript syntax checked with Node.js for both scripts.
- Started actual local HTTP server by invoking `app.py` from a different working directory. Health check, all 12 page routes, 10 resource/API routes, live prediction and simulation responded successfully.
- Three saved ML pipelines load and predict in the build environment; scikit-learn 1.8.0.

## Verification limitations
Flask was not installed in the isolated build environment, and internet dependency installation was unavailable. The built-in HTTP server fallback was actually tested; the Flask adapter is included but not independently runtime-tested. The browser environment blocked navigation to localhost with ERR_BLOCKED_BY_ADMINISTRATOR, so rendered visual layout, responsive appearance and in-browser click-through were not verified. No Windows machine or actual VS Code session was available. User should perform browser and Windows acceptance testing. This is a local educational prototype, not production deployment.
