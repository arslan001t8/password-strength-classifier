# Password Classification Using Machine Learning

Classifies a password as **Weak / Medium / Strong** with a Decision Tree (99.32 % test accuracy) and serves it to an HTML front-end through FastAPI.

## Files
- `Password_Classification.ipynb` – Colab notebook: cleaning, training, testing, saving the model
- `strength_model.pkl` – trained model
- `server.py` – FastAPI server (loads the .pkl, extracts features, predicts)
- `index.html` – front-end
- `password-data.csv` – Kaggle dataset

## Run
```
python -m venv venv
venv\Scripts\activate        # Windows  (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
uvicorn server:app --reload  # http://localhost:8000
```
Then open `index.html` in a browser and type a password.

## Note
The Kaggle file has no strength column, so labels come from a documented password-policy score (see the notebook). Accuracy shows how well the tree learns that rule.
