# AcadInsight — Smart Student Performance Prediction & Academic Analytics System

Programming for AI | BS Artificial Intelligence, Semester 3 | Section AI/3-1 | Riphah International University

AcadInsight combines academic record management, GPA/CGPA and attendance calculations, machine learning predictions, exploratory data analysis, and a local web interface with 12 modules.

## Project structure

- [Code/Layer1](Code/Layer1) — HTML, CSS and JavaScript frontend.
- [Code/Layer2](Code/Layer2) — datasets, trained models, prediction records, charts, results and SQLite storage.
- [Code/Layer3](Code/Layer3) — Python application, preprocessing, training, prediction engine and Jupyter notebook.
- [Documentations](Documentations) — final presentation, report, proposal, technical notes and presentation assets. Historical material is separately labeled in Archive.

## Getting started

Run these commands from the repository root in your Python environment:

```bash
cd Code
python -m pip install -r requirements.txt
python Layer3/app.py
```

Open http://127.0.0.1:5000. The trained models are included; retraining is not required for normal use.

## Machine learning results

| Task | Selected model | Held-out test metric |
|---|---|---|
| Classification | Logistic Regression | Accuracy 86.07%; macro F1 85.89% |
| Regression | Linear Regression | MAE 0.8891; RMSE 2.1830; R² 0.6775 |
| Clustering | K-Means (k=2) | Silhouette 0.1201 |

Dataset: Student Performance Factors, 6,607 original rows; 6,606 after cleaning. Predictions are estimates; clustering separation is weak. GPA policy is illustrative.

## Documentation

- [Final presentation (12 slides)](Documentations/AcadInsight_Professional_Visual_Presentation.pptx)
- [Final report (4 pages)](Documentations/AcadInsight_Final_Report.pdf)
- [Original proposal](Documentations/AcadInsight_Project_Proposal.pdf)
- [Detailed project instructions](Code/README.md)
- [Previous test results](Code/TEST_RESULTS.md)

## Team

Muhammad Salman (72373), Shan (72387), Shaheryar Khan (72775). Instructor: Musharraf.

This is a classroom prototype. The previous build passed eight automated tests; this repository import does not independently repeat those tests. Dataset provenance and redistribution terms should be verified before reuse.
