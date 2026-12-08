# AcadInsight
**Smart Student Performance Prediction & Academic Analytics System**  
Riphah International University | BS AI, Semester 3 | AI/3-1 | Programming for AI (PFAI) | Instructor: Musharraf  
Muhammad Salman (72373), Shan (72387), Shaheryar Khan (72775)

## Run in VS Code (Windows)
1. Extract the ZIP. Open the `AcadInsight` folder in VS Code (File > Open Folder).
2. Install Python 3.11–3.13 (3.13 was used for training), and the Microsoft Python extension. Choose your interpreter in VS Code.
3. Open the integrated terminal at the project root. Run `python -m pip install -r requirements.txt` (if Windows uses the `py` launcher, use `py -m pip ...`). Optional: create and select a virtual environment first.
4. Open `Layer3/app.py`, click **Run Python File**, or run `python Layer3/app.py`.
5. Ctrl+click the URL printed in the terminal: **http://127.0.0.1:5000**. Keep terminal open. Stop with Ctrl+C.

The included fitted models are loaded once at startup. No retraining is needed for normal use. If a library version mismatch occurs, install the pinned versions above or retrain with the versions you use. If Flask is unavailable but core numerical packages are installed, the same app runs using the built-in local HTTP server. Port 5000 must be free. Only local loopback access is enabled. No online deployment, authentication or real university integration is included.

## Three layers
- **Layer1**: shared HTML shell, CSS, JavaScript navigation and twelve frontend views (rendered in `main.js`). Browser sends JSON requests and renders responses. No CDN or internet needed after setup.
- **Layer2**: original dataset, cleaned dataset (missing predictors intentionally retained for pipeline imputation), three winning fitted pipelines, actual prediction exports, nine plots, validation/test results, SQLite database.
- **Layer3**: `app.py` (API + server), `config.py` (paths and feature list), `preprocessing.py` (cleaning + sklearn transformers), `train.py` (ML experiments), `prediction.py` (inference), `analytics.py` (GPA/attendance/IF–THEN advice), `database.py` (SQLite), `AcadInsight.ipynb` (research walk-through with saved outputs), `tests/test_project.py`.

## Demo sequence
1. Open Overview, Dataset Explorer and Model Lab; show the actual data, confusion matrix and model comparisons.
2. Open AI Predictor and submit default or changed learning inputs. It saves an actual predicted exam score, classification, probability estimates and behavior cluster. Compare two scenarios in What-if Analysis.
3. Add a fictional student in Students. Set prior GPA and total prior graded credits, if any. In Academics add a subject and its assessment components (quiz, assignment, midterm, final etc.). Weights must add to 100% for a completed grade; for example 10+10+30+50. GPA and CGPA use credit weighting and a clearly marked demo grading table. Pending subjects are excluded.
4. In Attendance, record held and attended classes by date and adjust the warning threshold. Reports & History exports prediction CSVs; Model Lab exports model results and held-out predictions. Study Guidance reads saved predictions and applies simple rules.
5. Student Clusters displays behavior profile averages and silhouette analysis. Low silhouette means exploratory overlapping groups, not performance labels.

## Training and notebook
`python Layer3/train.py` recreates all ML files, figures and metrics. Open `Layer3/AcadInsight.ipynb` in VS Code with Jupyter extension and the same interpreter. Its default cells inspect the included actual results; set `RETRAIN = True` in the training cell to rerun the same pipeline. Restart the server after retraining.

- Source: user-uploaded `StudentPerformanceFactors.csv` (Kaggle Student Performance Factors, https://www.kaggle.com/datasets/lainguyn123/student-performance-factors). 6,607 rows, 20 columns, 235 missing cells and no exact duplicates. One target score 101 excluded, leaving 6,606. No missing target. Data provenance and real-world applicability not independently verified.
- Ten predictors selected in advance: Hours_Studied, Attendance, Previous_Scores, Sleep_Hours, Tutoring_Sessions, Physical_Activity, Motivation_Level, Access_to_Resources, Parental_Involvement and Teacher_Quality. The remaining fields are not used by the models. `Exam_Score` is never a predictor. Category target is derived from score: <65 Needs support, 65–69 Developing, >=70 Strong. These are project-specific bands, not university grades. No prediction for an official grade/GPA. Inputs restricted to observed training ranges, so attendance below 60 is outside the ML form but can be recorded manually.
- Stratified 70/15/15 split (seed 42); fit median/mode imputation, standard scaling and one-hot encoding on training rows only. Train/validation/test counts: 4624/991/991. Each supervised model uses the same split. Select based on validation F1-Macro (higher) or RMSE (lower); report test results of only the winners. Baselines are simple dummy estimators, not additional candidate models. No cross-validation or extensive tuning performed.
- Classification: Logistic Regression, Decision Tree, Random Forest. Regression: Linear Regression, Decision Tree, Random Forest. K-Means: k=2–5, select highest validation silhouette; numeric features only. Only winners are serialized. Clustering profiles summarize the full clean dataset for descriptive purposes.
- Models are independent, so predicted category can differ from the band of the predicted numerical score. Probability is not calibrated certainty; what-if output is association, not causation. Regression predictions clipped only at inference to 0–100 (test metrics use raw outputs). Recommendations are simple rules, not an AI diagnosis.
- GPA, CGPA and attendance use actual local entries, not the Kaggle dataset. Prior GPA represents cumulative GPA over all prior graded credits. The grading table is illustrative, not Riphah's official policy. This prototype does not implement multi-semester archiving, login, encryption, OpenCV, or online hosting.

## Testing
From project root: `python -m unittest discover -s Layer3/tests -v`. Tests use a temporary database. See `TEST_RESULTS.md` for build verification. Local-only educational use; use fictional records. Do not load untrusted `.joblib` files.
