"""
وحدة اقتراح الردود (Reply Suggester) لاستخدامها جوه أي سيستم (زي داشبورد Streamlit).

بتحمّل الفهرس الجاهز من فولدر ticket_index/ (اللي اتعمل من النوت بوك)
وبترجّع أقرب ردود مشابهة لتذكرة، من غير ما تطبع حاجة.

المطلوب جنب الملف ده:
    ticket_index/tickets.parquet
    ticket_index/emb.npy
"""
import os
import difflib

import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer

INDEX_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ticket_index")
MODEL_NAME = "all-MiniLM-L6-v2"   # لازم نفس الموديل اللي اتبنى بيه الفهرس
MIN_SCORE = 0.5                   # أقل تشابه مقبول (ظبطيه من جدول التغطية والدقة)
ANSWER_SIM = 0.85                 # ردّين أشبه من كده = مكررين فنعرض واحد بس


class TicketSuggester:
    def __init__(self, index_dir=INDEX_DIR, model_name=MODEL_NAME):
        self.model = SentenceTransformer(model_name)
        self.df = pd.read_parquet(os.path.join(index_dir, "tickets.parquet"))
        self.emb = np.load(os.path.join(index_dir, "emb.npy")).astype(np.float32)
        self._action_masks = {}
        # بحث في الكل (من غير clusters): في التقييم طلع بنفس الدقة وبسرعة قريبة على الحجم ده

    def _action_mask(self, action):
        if action not in self._action_masks:
            self._action_masks[action] = (
                self.df["action"].astype(str).str.contains(action).to_numpy())
        return self._action_masks[action]

    def suggest(self, ticket_text, k=3, min_score=MIN_SCORE, action=None):
        """بترجّع قايمة (ممكن تبقى فاضية) من dicts: score, answer, similar_ticket, queue, priority, action, tags."""
        if not ticket_text or not str(ticket_text).strip():
            return []
        q = self.model.encode([str(ticket_text)], normalize_embeddings=True)[0]
        scores = self.emb @ q                                   # cosine similarity
        if action:
            scores = np.where(self._action_mask(action), scores, -1.0)

        results = []
        for i in np.argsort(-scores)[:100]:
            if scores[i] < min_score:
                break
            row = self.df.iloc[i]
            answer = row["answer"]
            if any(difflib.SequenceMatcher(None, answer, r["answer"]).ratio() > ANSWER_SIM
                   for r in results):
                continue
            results.append({
                "score": float(scores[i]),
                "answer": answer,
                "similar_ticket": row["text"],
                "queue": str(row["queue"]),
                "priority": str(row["priority"]),
                "action": str(row["action"]),
                "tags": row["tags"],
            })
            if len(results) == k:
                break
        return results
