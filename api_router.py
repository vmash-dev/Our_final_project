from fastapi import APIRouter, Query, status
from schems import (
    MapMarkerSchema,
    TourCreateSchema,
    TourPriceImageSchema,
    TourSavedSchema,
)
from storage import storage

api_router = APIRouter(prefix="/api/tours")


@api_router.post("", status_code=status.HTTP_201_CREATED)
def create_tour(tour: TourCreateSchema) -> TourSavedSchema:
    return storage.create_tour(tour)


@api_router.get("/recommended")
def get_recommended_tours(page: int = Query(default=1, ge=1)) -> list[TourSavedSchema]:
    return storage.get_tours(page=page, recommended_only=True)


@api_router.get("")
def get_tours(
        page: int = Query(default=1, ge=1),
        q: str = Query(default=""),
        recommended: bool = Query(default=False),
) -> list[TourSavedSchema]:
    return storage.get_tours(q=q, page=page, recommended_only=recommended)


@api_router.get("/{tour_id}")
def get_tour(tour_id: str) -> TourSavedSchema:
    return storage.get_tour(tour_id)


@api_router.post("/{tour_id}/markers", status_code=status.HTTP_201_CREATED)
def add_tour_marker(tour_id: str, marker: MapMarkerSchema) -> TourSavedSchema:
    return storage.add_marker(tour_id, marker)


@api_router.patch("/{tour_id}")
def patch_tour(tour_id: str, new_tour_data: TourPriceImageSchema) -> TourSavedSchema:
    return storage.update_tour(tour_id, new_tour_data)


@api_router.put("/{tour_id}")
def put_tour(tour_id: str, tour: TourCreateSchema) -> TourSavedSchema:
    return storage.update_tour(tour_id, tour)


@api_router.delete("/{tour_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_tour(tour_id: str) -> None:
    storage.delete_tour(tour_id)


@api_router.delete("/{tour_id}/markers/{marker_index}")
def delete_tour_marker(tour_id: str, marker_index: int) -> TourSavedSchema:
    return storage.delete_marker(tour_id, marker_index)
