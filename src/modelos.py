"""Modelos candidatos. Todos predicen log(precio): así los efectos son porcentajes."""
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, RegressorMixin
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import ExtraTreesRegressor, HistGradientBoostingRegressor, VotingRegressor
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.model_selection import KFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, SplineTransformer, StandardScaler, TargetEncoder

from src.variables import CATEGORICAS, NUMERICAS

PALABRA = r"[a-z0-9.\-]+"  # palabras de la versión: "2.0", "touring", "at"...
ALTA_CARDINALIDAD = ["referencia", "marca"]
BAJA_CARDINALIDAD = [c for c in CATEGORICAS if c not in ALTA_CARDINALIDAD]


class MedianaPorReferencia(RegressorMixin, BaseEstimator):
    """Línea base: mediana de la referencia y la edad; si no hay, de la referencia; si no, global."""

    def fit(self, X, y):
        d = X.assign(y=np.asarray(y))
        self.fina_ = d.groupby(["referencia", "edad"])["y"].median()
        self.gruesa_ = d.groupby("referencia")["y"].median()
        self.edad_ = d.groupby("edad")["y"].median()
        self.global_ = d["y"].median()
        return self

    def predict(self, X):
        fina = self.fina_.reindex(pd.MultiIndex.from_frame(X[["referencia", "edad"]])).to_numpy()
        s = pd.Series(fina, index=X.index)
        s = s.fillna(X["referencia"].map(self.gruesa_)).fillna(X["edad"].map(self.edad_))
        return s.fillna(self.global_).to_numpy()


class DepreciacionPorGrupo(BaseEstimator):
    """One-hot(marca, referencia) x edad: cada marca y cada referencia se deprecia a su propio ritmo."""

    def fit(self, X, y=None):
        self.codificador_ = OneHotEncoder(handle_unknown="ignore").fit(X[["marca", "referencia"]])
        return self

    def transform(self, X):
        edad = X[["edad"]].to_numpy() / 10
        return self.codificador_.transform(X[["marca", "referencia"]]).multiply(edad).tocsr()

    def fit_transform(self, X, y=None):
        return self.fit(X, y).transform(X)


def ridge(alpha=0.2, peso_version=0.3):
    """Modelo elegido. Es aditivo en log(precio), así que cada ajuste se puede leer por separado."""
    numericas = make_pipeline(SimpleImputer(strategy="median", add_indicator=True), StandardScaler())
    return make_pipeline(
        ColumnTransformer([
            ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAS),
            ("num", numericas, NUMERICAS),
            ("edad_grupo", DepreciacionPorGrupo(), ["marca", "referencia", "edad"]),
            ("curvas", SplineTransformer(6, knots="quantile"), ["edad", "log_km"]),
            ("version", CountVectorizer(binary=True, min_df=3, token_pattern=PALABRA), "version"),
        ], transformer_weights={"version": peso_version}),
        Ridge(alpha=alpha))


def _codificar_para_arboles():
    return ColumnTransformer([
        ("alta", TargetEncoder(target_type="continuous", cv=KFold(5, shuffle=True, random_state=0)), ALTA_CARDINALIDAD),
        ("baja", OneHotEncoder(handle_unknown="ignore", sparse_output=False), BAJA_CARDINALIDAD),
        ("num", SimpleImputer(strategy="median", add_indicator=True), NUMERICAS),
    ])


def extra_trees(semilla=0):
    return make_pipeline(
        _codificar_para_arboles(),
        ExtraTreesRegressor(400, min_samples_leaf=2, max_features=0.5, n_jobs=-1, random_state=semilla))


def boosting(semilla=0):
    return make_pipeline(
        _codificar_para_arboles(),
        HistGradientBoostingRegressor(
            learning_rate=0.04, max_iter=400, max_leaf_nodes=12, min_samples_leaf=15,
            l2_regularization=5, random_state=semilla))


def combinado():
    return VotingRegressor([("ridge", ridge()), ("extra", extra_trees()), ("boost", boosting())])


def candidatos():
    return {
        "Mediana por referencia y año": MedianaPorReferencia(),
        "Ridge": ridge(),
        "Extra Trees": extra_trees(),
        "Gradient boosting": boosting(),
        "Combinado (Ridge + árboles)": combinado(),
    }
