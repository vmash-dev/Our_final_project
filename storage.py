from abc import ABC, abstractmethod
from datetime import datetime
from bson import ObjectId
from bson.errors import InvalidId
from fastapi import HTTPException, status
from pymongo import MongoClient
from pymongo.server_api import ServerApi

from schems import (
    MapMarkerSchema,
    TourCreateSchema,
    TourPriceImageSchema,
    TourSavedSchema,
)
from settings import settings


class BaseStorage(ABC):
    @abstractmethod
    def create_tour(self, tour: TourCreateSchema) -> TourSavedSchema:
        pass

    @abstractmethod
    def update_tour(
            self, tour_id: str, new_tour_data: TourPriceImageSchema | TourCreateSchema
    ) -> TourSavedSchema:
        pass

    @abstractmethod
    def get_tour(self, tour_id: str) -> TourSavedSchema:
        pass

    @abstractmethod
    def delete_tour(self, tour_id: str) -> None:
        pass

    @abstractmethod
    def count_tours(
            self,
            q: str = "",
            recommended_only: bool = False,
    ) -> int:
        pass

    @abstractmethod
    def get_tours(
            self,
            q: str = "",
            page: int = 1,
            recommended_only: bool = False,
            page_size: int | None = None,
    ) -> list[TourSavedSchema]:
        pass

    @abstractmethod
    def add_marker(self, tour_id: str, marker: MapMarkerSchema) -> TourSavedSchema:
        pass

    @abstractmethod
    def delete_marker(self, tour_id: str, marker_index: int) -> TourSavedSchema:
        pass


class MongoDBStorage(BaseStorage):
    def __init__(self):
        client = MongoClient(settings.MONGO_URI, server_api=ServerApi("1"))
        db = client[settings.MONGO_DB]
        self.collection = db[settings.MONGO_COLLECTION]

    def _get_object_id_query(self, tour_id: str) -> dict[str, ObjectId]:
        try:
            return {"_id": ObjectId(tour_id)}
        except InvalidId:
            raise HTTPException(
                detail=f"Invalid tour id {tour_id}",
                status_code=status.HTTP_400_BAD_REQUEST,
            )

    def _build_query(
            self,
            q: str = "",
            recommended_only: bool = False,
    ) -> dict:
        filters: list[dict] = []

        if recommended_only:
            filters.append({"is_recommended": True})

        if q:
            words = [w.lower() for w in q.split() if len(w) > 1]
            for word in words:
                filters.append({
                    "$or": [
                        {"tour_name": {"$regex": word, "$options": "i"}},
                        {"tour_description": {"$regex": word, "$options": "i"}},
                    ]
                })

        return {"$and": filters} if filters else {}

    def transform_tour(self, tour: dict) -> TourSavedSchema:
        raw_markers = tour.get("map_markers") or []
        markers = [MapMarkerSchema(**m) for m in raw_markers]

        return TourSavedSchema(
            id=str(tour["_id"]),
            tour_name=tour["tour_name"],
            hotel_view=tour["hotel_view"],
            price=tour["price"],
            tour_description=tour["tour_description"],
            is_recommended=bool(tour.get("is_recommended", False)),
            map_markers=markers,
            created_at=tour.get("created_at", datetime.now()),
        )

    def create_tour(self, tour: TourCreateSchema) -> TourSavedSchema:
        tour_dict = tour.model_dump()
        tour_dict["created_at"] = datetime.now()
        inserted = self.collection.insert_one(tour_dict)
        return self.get_tour(str(inserted.inserted_id))

    def update_tour(
            self, tour_id: str, new_tour_data: TourPriceImageSchema | TourCreateSchema
    ) -> TourSavedSchema:
        data = new_tour_data.model_dump(exclude_unset=True)
        if not data:
            return self.get_tour(tour_id)

        result = self.collection.update_one(
            self._get_object_id_query(tour_id),
            {"$set": data},
        )
        if result.matched_count == 0:
            raise HTTPException(
                detail=f"Tour with id={tour_id} not found",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        return self.get_tour(tour_id)

    def add_marker(self, tour_id: str, marker: MapMarkerSchema) -> TourSavedSchema:
        result = self.collection.update_one(
            self._get_object_id_query(tour_id),
            {"$push": {"map_markers": marker.model_dump()}},
        )
        if result.matched_count == 0:
            raise HTTPException(
                detail=f"Tour with id={tour_id} not found",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        return self.get_tour(tour_id)

    def delete_marker(self, tour_id: str, marker_index: int) -> TourSavedSchema:
        query = self._get_object_id_query(tour_id)
        tour = self.collection.find_one(query)
        if not tour:
            raise HTTPException(
                detail=f"Tour with id={tour_id} not found",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        markers = tour.get("map_markers") or []
        if marker_index < 0 or marker_index >= len(markers):
            raise HTTPException(
                detail=f"Marker with index={marker_index} not found",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        unset_key = f"map_markers.{marker_index}"
        self.collection.update_one(query, {"$unset": {unset_key: 1}})
        self.collection.update_one(query, {"$pull": {"map_markers": None}})
        return self.get_tour(tour_id)

    def get_tour(self, tour_id: str) -> TourSavedSchema:
        tour = self.collection.find_one(self._get_object_id_query(tour_id))
        if not tour:
            raise HTTPException(
                detail=f"Tour with id={tour_id} not found",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        return self.transform_tour(tour)

    def delete_tour(self, tour_id: str) -> None:
        result = self.collection.delete_one(self._get_object_id_query(tour_id))
        if result.deleted_count == 0:
            raise HTTPException(
                detail=f"Tour with id={tour_id} not found",
                status_code=status.HTTP_404_NOT_FOUND,
            )

    def count_tours(
            self,
            q: str = "",
            recommended_only: bool = False,
    ) -> int:
        query = self._build_query(q=q, recommended_only=recommended_only)
        return self.collection.count_documents(query)

    def get_tours(
            self,
            q: str = "",
            page: int = 1,
            recommended_only: bool = False,
            page_size: int | None = None,
    ) -> list[TourSavedSchema]:
        query = self._build_query(q=q, recommended_only=recommended_only)
        cursor = self.collection.find(query).sort("_id", -1)

        if page_size is not None:
            safe_page = max(1, page)
            skip = (safe_page - 1) * page_size
            cursor = cursor.skip(skip).limit(page_size)

        return [self.transform_tour(doc) for doc in cursor]


storage: BaseStorage = MongoDBStorage()
