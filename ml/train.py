"""Train the sequence model on every student's ordered activity and save it."""
import os
from collections import defaultdict

from database.models import Activity, Material
from ml.sequence_model import new_model


def sequences_from_db():
    seqs = defaultdict(list)
    for a in Activity.query.order_by(Activity.user_id, Activity.created_at, Activity.id):
        seqs[a.user_id].append(a.material_id)
    return dict(seqs)


def train_and_save(model_dir, seq_len):
    seqs = sequences_from_db()
    model = new_model([m.id for m in Material.query.order_by(Material.id)], seq_len)
    info = model.fit(list(seqs.values()))
    os.makedirs(model_dir, exist_ok=True)
    model.save(model_dir)
    return {"kind": model.kind, **info}
