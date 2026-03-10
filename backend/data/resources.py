resources = [
    # Linear Regression
    {"id": 1, "title": "Linear Regression from Scratch", "type": "blog", "topic": "linear regression", "tags": ["regression", "math", "beginner"], "difficulty": "beginner", "url": "https://towardsdatascience.com/linear-regression", "duration_min": 15},
    {"id": 2, "title": "StatQuest: Linear Regression", "type": "youtube", "topic": "linear regression", "tags": ["regression", "visual", "beginner"], "difficulty": "beginner", "url": "https://youtube.com/watch?v=nk2CQITm_eo", "duration_min": 27},
    {"id": 3, "title": "Scikit-learn Linear Models Docs", "type": "docs", "topic": "linear regression", "tags": ["sklearn", "api", "regression"], "difficulty": "intermediate", "url": "https://scikit-learn.org/stable/modules/linear_model.html", "duration_min": 20},

    # Logistic Regression
    {"id": 4, "title": "Logistic Regression Explained", "type": "blog", "topic": "logistic regression", "tags": ["classification", "sigmoid", "beginner"], "difficulty": "beginner", "url": "https://towardsdatascience.com/logistic-regression", "duration_min": 12},
    {"id": 5, "title": "StatQuest: Logistic Regression", "type": "youtube", "topic": "logistic regression", "tags": ["classification", "visual", "beginner"], "difficulty": "beginner", "url": "https://youtube.com/watch?v=yIYKR4sgzI8", "duration_min": 32},
    {"id": 6, "title": "Sklearn Logistic Regression Docs", "type": "docs", "topic": "logistic regression", "tags": ["sklearn", "classification", "api"], "difficulty": "intermediate", "url": "https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html", "duration_min": 10},

    # Gradient Descent
    {"id": 7, "title": "Gradient Descent, Step by Step", "type": "blog", "topic": "gradient descent", "tags": ["optimization", "math", "beginner"], "difficulty": "beginner", "url": "https://towardsdatascience.com/gradient-descent", "duration_min": 18},
    {"id": 8, "title": "3Blue1Brown: Gradient Descent", "type": "youtube", "topic": "gradient descent", "tags": ["optimization", "visual", "math"], "difficulty": "beginner", "url": "https://youtube.com/watch?v=IHZwWFHWa-w", "duration_min": 21},
    {"id": 9, "title": "Andrew Ng: Gradient Descent Notes", "type": "docs", "topic": "gradient descent", "tags": ["optimization", "coursera", "math"], "difficulty": "intermediate", "url": "https://cs229.stanford.edu/notes2022fall/main_notes.pdf", "duration_min": 30},

    # Overfitting / Regularization
    {"id": 10, "title": "Overfitting vs Underfitting", "type": "blog", "topic": "overfitting regularization", "tags": ["regularization", "l1", "l2", "beginner"], "difficulty": "beginner", "url": "https://towardsdatascience.com/overfitting", "duration_min": 10},
    {"id": 11, "title": "Regularization in ML - StatQuest", "type": "youtube", "topic": "overfitting regularization", "tags": ["l1", "l2", "ridge", "lasso"], "difficulty": "intermediate", "url": "https://youtube.com/watch?v=Q81RR3yKn30", "duration_min": 16},
    {"id": 12, "title": "Sklearn Regularization Guide", "type": "docs", "topic": "overfitting regularization", "tags": ["sklearn", "ridge", "lasso", "api"], "difficulty": "intermediate", "url": "https://scikit-learn.org/stable/modules/regularization.html", "duration_min": 15},

    # Feature Engineering
    {"id": 13, "title": "Feature Engineering for ML", "type": "blog", "topic": "feature engineering", "tags": ["features", "preprocessing", "intermediate"], "difficulty": "intermediate", "url": "https://towardsdatascience.com/feature-engineering", "duration_min": 20},
    {"id": 14, "title": "Kaggle Feature Engineering Course", "type": "docs", "topic": "feature engineering", "tags": ["kaggle", "features", "hands-on"], "difficulty": "intermediate", "url": "https://kaggle.com/learn/feature-engineering", "duration_min": 120},
    {"id": 15, "title": "Feature Engineering Techniques", "type": "youtube", "topic": "feature engineering", "tags": ["features", "encoding", "scaling"], "difficulty": "intermediate", "url": "https://youtube.com/watch?v=6WDFfaYtN6s", "duration_min": 25},

    # Model Evaluation
    {"id": 16, "title": "F1, Precision, Recall Explained", "type": "blog", "topic": "model evaluation", "tags": ["f1", "precision", "recall", "metrics"], "difficulty": "beginner", "url": "https://towardsdatascience.com/f1-score", "duration_min": 12},
    {"id": 17, "title": "ROC Curves - StatQuest", "type": "youtube", "topic": "model evaluation", "tags": ["roc", "auc", "metrics", "visual"], "difficulty": "intermediate", "url": "https://youtube.com/watch?v=4jRBRDbJemM", "duration_min": 14},
    {"id": 18, "title": "Sklearn Metrics Docs", "type": "docs", "topic": "model evaluation", "tags": ["sklearn", "metrics", "api"], "difficulty": "intermediate", "url": "https://scikit-learn.org/stable/modules/model_evaluation.html", "duration_min": 20},

    # NumPy
    {"id": 19, "title": "NumPy Quickstart Tutorial", "type": "docs", "topic": "numpy", "tags": ["numpy", "arrays", "beginner"], "difficulty": "beginner", "url": "https://numpy.org/doc/stable/user/quickstart.html", "duration_min": 30},
    {"id": 20, "title": "NumPy in 1 Hour", "type": "youtube", "topic": "numpy", "tags": ["numpy", "arrays", "hands-on"], "difficulty": "beginner", "url": "https://youtube.com/watch?v=QUT1VHiLmmI", "duration_min": 60},

    # Pandas
    {"id": 21, "title": "Pandas Getting Started", "type": "docs", "topic": "pandas", "tags": ["pandas", "dataframes", "beginner"], "difficulty": "beginner", "url": "https://pandas.pydata.org/getting_started.html", "duration_min": 25},
    {"id": 22, "title": "Pandas Full Tutorial", "type": "youtube", "topic": "pandas", "tags": ["pandas", "dataframes", "hands-on"], "difficulty": "beginner", "url": "https://youtube.com/watch?v=vmEHCJofslg", "duration_min": 65},

    # Scikit-learn
    {"id": 23, "title": "Sklearn User Guide", "type": "docs", "topic": "scikit-learn", "tags": ["sklearn", "api", "intermediate"], "difficulty": "intermediate", "url": "https://scikit-learn.org/stable/user_guide.html", "duration_min": 40},
    {"id": 24, "title": "Scikit-learn Crash Course", "type": "youtube", "topic": "scikit-learn", "tags": ["sklearn", "hands-on", "beginner"], "difficulty": "beginner", "url": "https://youtube.com/watch?v=0B5eIE_1vpU", "duration_min": 45},

    # Cross Validation
    {"id": 25, "title": "Cross Validation Explained", "type": "blog", "topic": "cross validation", "tags": ["cv", "validation", "overfitting"], "difficulty": "intermediate", "url": "https://towardsdatascience.com/cross-validation", "duration_min": 10},
    {"id": 26, "title": "Cross Validation - StatQuest", "type": "youtube", "topic": "cross validation", "tags": ["cv", "kfold", "visual"], "difficulty": "beginner", "url": "https://youtube.com/watch?v=fSytzGwwBVw", "duration_min": 6},

    # FastAPI
    {"id": 27, "title": "FastAPI Official Tutorial", "type": "docs", "topic": "fastapi", "tags": ["fastapi", "api", "python", "deployment"], "difficulty": "intermediate", "url": "https://fastapi.tiangolo.com/tutorial/", "duration_min": 60},
    {"id": 28, "title": "Build ML API with FastAPI", "type": "blog", "topic": "fastapi", "tags": ["fastapi", "ml", "deployment", "api"], "difficulty": "intermediate", "url": "https://towardsdatascience.com/fastapi-ml", "duration_min": 20},
    {"id": 29, "title": "FastAPI in 1 Hour", "type": "youtube", "topic": "fastapi", "tags": ["fastapi", "api", "hands-on"], "difficulty": "intermediate", "url": "https://youtube.com/watch?v=0RS9W8MtZe4", "duration_min": 55},

    # Recommendation Systems
    {"id": 30, "title": "Building a Recommendation Engine", "type": "blog", "topic": "recommendation system", "tags": ["collaborative", "content-based", "intermediate"], "difficulty": "intermediate", "url": "https://towardsdatascience.com/recommendation-systems", "duration_min": 25},
    {"id": 31, "title": "Collaborative Filtering Explained", "type": "youtube", "topic": "recommendation system", "tags": ["collaborative", "matrix", "filtering"], "difficulty": "intermediate", "url": "https://youtube.com/watch?v=Fmtorg_dmM0", "duration_min": 18},
]
