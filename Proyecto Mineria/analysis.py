import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.cluster import KMeans
import matplotlib.pyplot as plt

def run_linear_regression(df: pd.DataFrame):
    # Usa las primeras dos columnas numéricas si existen
    num_cols = df.select_dtypes(include="number").columns
    if len(num_cols) < 2:
        return {"success": False, "message": "No hay suficientes columnas numéricas para regresión lineal."}
    
    X = df[[num_cols[0]]].values.reshape(-1, 1)
    y = df[num_cols[1]].values
    
    model = LinearRegression()
    model.fit(X, y)
    
    # Crear gráfica
    plt.figure(figsize=(10, 6))
    plt.scatter(X, y, color='blue', alpha=0.5, label='Datos')
    plt.plot(X, model.predict(X), color='red', label='Regresión')
    plt.xlabel(num_cols[0])
    plt.ylabel(num_cols[1])
    plt.title('Regresión Lineal')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    return {
        "success": True,
        "model_info": {
            "coeficiente": float(model.coef_[0]),
            "intercepto": float(model.intercept_),
            "r2_score": model.score(X, y)
        },
        "plot": plt.gcf(),
        "variables": {
            "x": num_cols[0],
            "y": num_cols[1]
        }
    }

def run_logistic_regression(df: pd.DataFrame):
    num_cols = df.select_dtypes(include="number").columns
    if len(num_cols) < 2:
        return {"success": False, "message": "No hay suficientes columnas numéricas para regresión logística."}
    
    X = df[[num_cols[0]]].values.reshape(-1, 1)
    y = (df[num_cols[1]] > df[num_cols[1]].median()).astype(int).values
    
    model = LogisticRegression(max_iter=200)
    model.fit(X, y)
    
    # Crear gráfica
    plt.figure(figsize=(10, 6))
    X_test = np.linspace(X.min(), X.max(), 300).reshape(-1, 1)
    y_pred_proba = model.predict_proba(X_test)[:, 1]
    
    plt.scatter(X[y==0], y[y==0], color='blue', label='Clase 0', alpha=0.5)
    plt.scatter(X[y==1], y[y==1], color='red', label='Clase 1', alpha=0.5)
    plt.plot(X_test, y_pred_proba, color='green', label='Probabilidad predicha')
    plt.xlabel(num_cols[0])
    plt.ylabel(f'P(Clase 1) [{num_cols[1]} > {df[num_cols[1]].median():.2f}]')
    plt.title('Regresión Logística')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    return {
        "success": True,
        "model_info": {
            "accuracy": model.score(X, y),
            "coeficiente": float(model.coef_[0][0]),
            "intercepto": float(model.intercept_[0])
        },
        "plot": plt.gcf(),
        "variables": {
            "x": num_cols[0],
            "y": num_cols[1]
        }
    }

def run_kmeans(df: pd.DataFrame, n_clusters: int = 3):
    num_df = df.select_dtypes(include="number")
    if num_df.shape[1] < 2:
        return {"success": False, "message": "No hay suficientes columnas numéricas para K-Means."}
    
    # Usar las dos primeras columnas numéricas para visualización
    X = num_df.iloc[:, :2].values
    km = KMeans(n_clusters=min(n_clusters, len(num_df)))
    km.fit(X)
    
    # Crear gráfica
    plt.figure(figsize=(10, 6))
    scatter = plt.scatter(X[:, 0], X[:, 1], c=km.labels_, cmap='viridis', alpha=0.6)
    plt.scatter(km.cluster_centers_[:, 0], km.cluster_centers_[:, 1], 
               c='red', marker='x', s=200, linewidths=3, label='Centroides')
    plt.xlabel(num_df.columns[0])
    plt.ylabel(num_df.columns[1])
    plt.title('Agrupamiento K-Means')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.colorbar(scatter, label='Cluster')
    
    return {
        "success": True,
        "model_info": {
            "n_clusters": n_clusters,
            "inertia": float(km.inertia_),
            "centroides": km.cluster_centers_.tolist()
        },
        "plot": plt.gcf(),
        "variables": {
            "x": num_df.columns[0],
            "y": num_df.columns[1]
        }
    }
