# Vigilo: Placement Readiness Platform
Classifies students as ready, at-risk or unprepared, shows skill gaps and suggests next actions.

## Run
    cd backend && pip install -r requirements.txt && python model.py && uvicorn app:app --reload
    cd frontend && npm install && npm run dev      # second terminal
Tests: `cd backend && pytest`. Deploy: any host that builds the Dockerfile.

## Limits
Data is synthetic (generated from weighted scores plus noise), so accuracy only shows the pipeline works.

## Interview questions to prepare
- Why two models? One is linear and easy to explain, one captures interactions; pick by cross-validated macro-F1.
- Why macro-F1? Tiers are imbalanced and accuracy can hide a weak class.
- How is leakage avoided? Scaling is inside the pipeline; the test set is not used to choose.
- How are recommendations made? Rules on the largest gaps to the median ready student, not ML.
