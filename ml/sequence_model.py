"""Next-material prediction from a student's activity sequence.

LSTMModel  : Embedding -> LSTM -> Softmax (TensorFlow/Keras). Primary model.
MarkovModel: pure-NumPy transition model, used automatically if TensorFlow is missing.
Both expose fit(sequences) / predict_scores(history) -> {material_id: probability}.
"""
import json
import os
from datetime import datetime

import numpy as np


class _Base:
    kind = ""

    def __init__(self, material_ids, seq_len=6):
        self.ids = list(material_ids)
        self.index = {m: i + 1 for i, m in enumerate(self.ids)}  # 0 = padding
        self.seq_len = seq_len
        self.prior = None
        self.info = {}

    def _enc(self, seq):
        return [self.index[m] for m in seq if m in self.index]

    def encode(self, history):
        idx = self._enc(history)[-self.seq_len:]
        return [0] * (self.seq_len - len(idx)) + idx

    def windows(self, sequences):
        X, y = [], []
        for s in sequences:
            enc = self._enc(s)
            for t in range(1, len(enc)):
                h = enc[max(0, t - self.seq_len):t]
                X.append([0] * (self.seq_len - len(h)) + h)
                y.append(enc[t])
        return np.array(X, dtype="int32"), np.array(y, dtype="int32")

    def _fit_prior(self, sequences):
        c = np.ones(len(self.ids) + 1)
        c[0] = 0
        for s in sequences:
            enc = self._enc(s)
            if enc:
                c[enc[0]] += 1
        self.prior = (c / c.sum()).tolist()

    def _to_dict(self, probs):
        return {m: float(probs[i + 1]) for i, m in enumerate(self.ids)}

    def _meta(self):
        return {"kind": self.kind, "ids": self.ids, "seq_len": self.seq_len, "prior": self.prior,
                "info": self.info}


class MarkovModel(_Base):
    kind = "markov"

    def fit(self, sequences, **_):
        V = len(self.ids) + 1
        self.T1 = np.full((V, V), 0.05)
        self.T2 = np.zeros((V, V))
        for s in sequences:
            enc = self._enc(s)
            for a, b in zip(enc, enc[1:]):
                self.T1[a, b] += 1
        self.T1[:, 0] = 0
        self._fit_prior(sequences)
        self.info = {"trained_at": datetime.utcnow().isoformat(timespec="seconds"),
                     "n_sequences": len(sequences), "n_windows": int(self.windows(sequences)[0].shape[0])}
        return self.info

    def predict_scores(self, history):
        enc = self._enc(history)
        if not enc:
            return self._to_dict(np.array(self.prior))
        p = self.T1[enc[-1]].copy()
        return self._to_dict(p / p.sum())

    def save(self, d):
        np.save(os.path.join(d, "markov.npy"), self.T1)
        json.dump(self._meta(), open(os.path.join(d, "meta.json"), "w"))

    @classmethod
    def _load(cls, d, meta):
        m = cls(meta["ids"], meta["seq_len"])
        m.T1, m.prior, m.info = np.load(os.path.join(d, "markov.npy")), meta["prior"], meta.get("info", {})
        return m


class LSTMModel(_Base):
    kind = "lstm"

    def __init__(self, material_ids, seq_len=6, emb=32, units=64):
        super().__init__(material_ids, seq_len)
        self.emb, self.units, self.net = emb, units, None

    def _build(self):
        from tensorflow import keras
        from tensorflow.keras import layers
        V = len(self.ids) + 1
        inp = keras.Input(shape=(self.seq_len,), dtype="int32")
        x = layers.Embedding(V, self.emb, mask_zero=True)(inp)
        x = layers.LSTM(self.units)(x)
        x = layers.Dropout(0.2)(x)
        out = layers.Dense(V, activation="softmax")(x)
        net = keras.Model(inp, out)
        net.compile(optimizer=keras.optimizers.Adam(5e-3), loss="sparse_categorical_crossentropy",
                    metrics=["sparse_categorical_accuracy",
                             keras.metrics.SparseTopKCategoricalAccuracy(k=5, name="top5")])
        return net

    def fit(self, sequences, epochs=40, batch_size=64, seed=42):
        import tensorflow as tf
        from tensorflow import keras
        tf.keras.utils.set_random_seed(seed)
        X, y = self.windows(sequences)
        if len(X) < 10:
            raise ValueError("Not enough activity to train the LSTM (need at least 10 transitions).")
        self.net = self._build()
        h = self.net.fit(X, y, epochs=epochs, batch_size=batch_size, validation_split=0.1, verbose=0,
                         callbacks=[keras.callbacks.EarlyStopping(monitor="val_loss", patience=6,
                                                                  restore_best_weights=True)])
        self._fit_prior(sequences)
        last = {k: round(float(v[-1]), 4) for k, v in h.history.items()}
        self.info = {"trained_at": datetime.utcnow().isoformat(timespec="seconds"),
                     "n_sequences": len(sequences), "n_windows": int(len(X)),
                     "epochs": len(h.history["loss"]), "final": last}
        return self.info

    def predict_scores(self, history):
        if not self._enc(history):
            return self._to_dict(np.array(self.prior))
        x = np.array([self.encode(history)], dtype="int32")
        return self._to_dict(self.net.predict(x, verbose=0)[0])

    def save(self, d):
        self.net.save(os.path.join(d, "lstm.keras"))
        json.dump(self._meta(), open(os.path.join(d, "meta.json"), "w"))

    @classmethod
    def _load(cls, d, meta):
        from tensorflow import keras
        m = cls(meta["ids"], meta["seq_len"])
        m.net = keras.models.load_model(os.path.join(d, "lstm.keras"))
        m.prior, m.info = meta["prior"], meta.get("info", {})
        return m


def tensorflow_available():
    try:
        import tensorflow  # noqa: F401
        return True
    except Exception:
        return False


def new_model(material_ids, seq_len):
    cls = LSTMModel if tensorflow_available() else MarkovModel
    return cls(material_ids, seq_len)


_cache = {"key": None, "model": None}


def load_model(model_dir):
    """Load the saved model (cached until the file changes). Returns None if untrained."""
    meta_path = os.path.join(model_dir, "meta.json")
    if not os.path.exists(meta_path):
        return None
    key = (meta_path, os.path.getmtime(meta_path))
    if _cache["key"] == key:
        return _cache["model"]
    meta = json.load(open(meta_path))
    try:
        cls = LSTMModel if meta["kind"] == "lstm" else MarkovModel
        model = cls._load(model_dir, meta)
    except Exception:  # e.g. artifact saved with TF but TF now missing
        return None
    _cache.update(key=key, model=model)
    return model
