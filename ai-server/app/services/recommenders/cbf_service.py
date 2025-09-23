from sqlalchemy import text
from sqlalchemy.orm import Session


class CBFService:
    def __init__(self, session: Session):
        self.session = session

    def similar(self, wine_id: int, k: int = 5):
        sql = text("""
        SELECT
          wn.neighbor_wine_id,
          wn.final_score,
          wn.text_sim,
          wn.taste_sim,
          w.name,
          w.type,
          w.price,
          w.expert_rating,     -- <<< CHANGED (기존 rating 대신 expert_rating)
          w.vintage,           -- <<< CHANGED (추가)
          w.img_url
        FROM wine_neighbors wn
        JOIN wines w ON w.id = wn.neighbor_wine_id
        WHERE wn.wine_id = :wid
        ORDER BY wn.final_score DESC, wn.text_sim DESC, wn.taste_sim DESC, wn.neighbor_wine_id ASC
        LIMIT :k
        """)
        rows = self.session.execute(sql, {"wid": wine_id, "k": k}).mappings().all()

        out = []
        for r in rows:
            out.append({
                "neighbor_wine_id": r["neighbor_wine_id"],
                "final_score": float(r["final_score"]) if r["final_score"] is not None else None,
                "text_sim": float(r["text_sim"]) if r["text_sim"] is not None else None,
                "taste_sim": float(r["taste_sim"]) if r["taste_sim"] is not None else None,
                "summary": {
                    "wine_id": r["neighbor_wine_id"],
                    "name": r["name"],
                    "type": r["type"],
                    "price": r["price"],
                    "expert_rating": float(r["expert_rating"]) if r["expert_rating"] is not None else None,  # <<< CHANGED
                    "vintage": r["vintage"],  # <<< CHANGED
                    "img_url": r["img_url"],
                }
            })
        return out
