import os
import json
import warnings
from typing import List, Dict, Tuple, Optional, Literal

warnings.filterwarnings("ignore", category=UserWarning, module="chromadb")

from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_core.documents import Document
from langchain_chroma import Chroma
from langchain_text_splitters import CharacterTextSplitter
from utils import load_poi_data, retrieve_nearby_poi, filter_by_tags, haversine
from tqdm import tqdm

ASTANA_BOUNDS = {
    "min_lat": 51.0, "max_lat": 51.3,
    "min_lon": 71.2, "max_lon": 71.6
}

RAG_PROMPT_TEMPLATE = """Ты — AstanaWalk AI, профессиональный гид по Астане. Генерируй рекомендации ТОЛЬКО на основе предоставленных данных POI.
КОНТЕКСТ:
- Пользователь: {location}
- Запрос: "{query}"
- Доступное время: {time_budget}
- Контекст пользователя: {user_context}
- Релевантные POI (название | расстояние км | время пешком | адрес | часы | категория):
{context}
ЗАДАЧА:
Верни JSON массив с 1-3 рекомендациями. Каждая рекомендация:
{{
  "poi_name": "точное название из контекста",
  "distance_km": число из контекста,
  "walk_time_min": число из контекста,
  "motivation": "краткая причина выбора (макс 2 предложения)",
  "plan_of_action": "конкретное действие (например, 'поднимитесь на 7-й этаж', 'закажите латте у окна')",
  "estimated_visit_min": число минут для визита,
  "sources": ["Source: POI Data Астаны"] для названий/координат, ["Source: Сгенерированная Идея"] для советов/мотивации
}}
ПРАВИЛА:
1. Используй ТОЛЬКО данные из контекста
2. Если данных недостаточно — укажи uncertainty в sources
3. Будь конкретен в plan_of_action
4. Верни валидный JSON, никакого текста кроме JSON
"""

class EnhancedRAGPipeline:
    def __init__(self, csv_path: str = "data/gis.csv"):
        self.df = load_poi_data(csv_path)

        self.embeddings = OllamaEmbeddings(model="mxbai-embed-large")
        self.llm = ChatOllama(
            model="gemma2:2b",
            temperature=0.7,
            num_predict=500,
            top_p=0.9,
            repeat_penalty=1.1,
        )

        self.text_splitter = CharacterTextSplitter(chunk_size=300, chunk_overlap=30)

        persist_dir = "chroma_db"

        if os.path.isdir(persist_dir) and os.listdir(persist_dir):
            print(f"Loading existing Chroma DB from '{persist_dir}'")
            self.vectorstore = Chroma(
                persist_directory=persist_dir,
                embedding_function=self.embeddings,
            )
        else:
            print("Building new Chroma DB from POI CSV...")
            docs = []
            print("Embedding POIs with mxbai-embed-large...")
            for _, row in tqdm(self.df.iterrows(),
                               total=len(self.df),
                               desc="Embedding",
                               unit="poi"):
                city = row.get('city') or row.get('region') or "Астана"
                text = f"{row['name']} в {city} — {row.get('category', '')} {row.get('description', '')[:150]}"
                docs.append(Document(page_content=text, metadata=row.to_dict()))

            splits = self.text_splitter.split_documents(docs)

            self.vectorstore = Chroma.from_documents(
                splits,
                self.embeddings,
                persist_directory=persist_dir,
            )
            print(f"Chroma DB saved to '{persist_dir}'")

    def _filter_astana_only(self, poi_list: List[Dict]) -> List[Dict]:
        filtered = []
        for poi in poi_list:
            lat, lon = poi.get('lat', 0), poi.get('lon', 0)
            if (ASTANA_BOUNDS["min_lat"] <= lat <= ASTANA_BOUNDS["max_lat"] and
                ASTANA_BOUNDS["min_lon"] <= lon <= ASTANA_BOUNDS["max_lon"]):
                filtered.append(poi)
        return filtered

    def _semantic_search(self, query: str, k: int = 10) -> List[Dict]:
        try:
            docs = self.vectorstore.similarity_search_with_score(query, k=k)
            results = []
            for doc, score in docs:
                meta = doc.metadata
                if meta.get('lat') and meta.get('lon'):
                    results.append({
                        'name': meta.get('name', ''),
                        'lat': float(meta.get('lat', 0)),
                        'lon': float(meta.get('lon', 0)),
                        'category': meta.get('category', ''),
                        'description': meta.get('description', ''),
                        'hours': meta.get('hours', ''),
                        'address': meta.get('address', ''),
                        'relevance_score': float(score)
                    })
            return results
        except Exception:
            return []

    def retrieve_and_generate(
        self,
        user_location: Tuple[float, float],
        query: str,
        max_distance_km: float = 3.0,
        time_budget_min: Optional[int] = None,
        user_context: Optional[str] = None,
        categories: List[str] = None
    ) -> Dict:
        lat, lon = user_location
        geo_filtered = retrieve_nearby_poi(self.df, user_location, max_distance_km)
        geo_filtered = self._filter_astana_only(geo_filtered)
        semantic_results = self._semantic_search(query, k=15)

        combined = {}
        for poi in geo_filtered:
            key = (poi['lat'], poi['lon'])
            combined[key] = {**poi, 'geo_match': True}

        for poi in semantic_results:
            key = (poi['lat'], poi['lon'])
            dist = haversine(lat, lon, poi['lat'], poi['lon'])
            if dist <= max_distance_km:
                if key not in combined:
                    combined[key] = {**poi, 'geo_match': False, 'distance_km': dist}
                else:
                    combined[key]['relevance_score'] = poi.get('relevance_score', 0)

        candidate_list = list(combined.values())
        if categories:
            candidate_list = filter_by_tags(candidate_list, categories)

        candidate_list = sorted(
            candidate_list,
            key=lambda x: (x.get('relevance_score', 0) * 0.5 +
                           (1 / (x.get('distance_km', 1) + 0.1)) * 0.5),
            reverse=True
        )[:7]

        context_lines = []
        for p in candidate_list:
            dist = p.get('distance_km', 0)
            walk = round(dist * 15)
            context_lines.append(
                f"- {p.get('name', '')} | {dist:.2f} км | {walk} мин пешком | "
                f"{p.get('address', '—')} | {p.get('hours', '—')} | {p.get('category', '')}"
            )
        context = "\n".join(context_lines) if context_lines else "Ничего не найдено."

        prompt = RAG_PROMPT_TEMPLATE.format(
            location=f"{lat:.6f}, {lon:.6f}",
            query=query,
            time_budget=f"{time_budget_min} минут" if time_budget_min else "до 1 часа",
            user_context=user_context or "не указан",
            context=context
        )

        raw_response = self.llm.invoke(prompt)
        response_text = raw_response.content.strip()

        try:
            if response_text.startswith("```json"):
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif response_text.startswith("```"):
                response_text = response_text.split("```")[1].split("```")[0].strip()
            recommendations = json.loads(response_text)
            if not isinstance(recommendations, list):
                recommendations = [recommendations]
        except Exception:
            recommendations = []

        poi_responses = []
        for p in candidate_list[:5]:
            poi_responses.append({
                "name": p.get('name', ''),
                "lat": float(p.get('lat', 0)),
                "lon": float(p.get('lon', 0)),
                "distance_km": round(p.get('distance_km', 0), 2),
                "walk_time_min": round(p.get('distance_km', 0) * 15),
                "description": p.get('description', ''),
                "category": p.get('category'),
                "hours": p.get('hours'),
                "address": p.get('address'),
                "phone": p.get('phone'),
                "rating": p.get('rating')
            })

        confidence = ("high" if len(candidate_list) >= 3 else
                      "medium" if len(candidate_list) >= 1 else "low")

        return {
            "recommendations": recommendations[:3],
            "nearby_poi": poi_responses,
            "user_location": user_location,
            "query_confidence": confidence
        }