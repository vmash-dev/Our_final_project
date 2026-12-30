from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class MapMarkerSchema(BaseModel):
    title: str = Field(min_length=1, examples=["Савицкий парк"])
    address: str = Field(default="", examples=["Мельницкая улица, 32-В, Одеса"])
    lat: float = Field(ge=-90, le=90, examples=[46.4805])
    lng: float = Field(ge=-180, le=180, examples=[30.7082])


class TourBaseSchema(BaseModel):
    price: float = Field(ge=1)
    hotel_view: str = Field(examples=["hotel_view"])
    is_recommended: bool = Field(default=False)
    map_markers: list[MapMarkerSchema] = Field(default_factory=list)


class TourPriceImageSchema(BaseModel):
    price: Optional[float] = Field(default=None, ge=1)
    hotel_view: Optional[str] = Field(default=None)
    is_recommended: Optional[bool] = Field(default=None)


class TourCreateSchema(TourBaseSchema):
    tour_name: str = Field(examples=["tour_name"])
    tour_description: str = Field(examples=["tour_description"])


class TourSavedSchema(TourCreateSchema):
    id: str
    created_at: datetime = Field(default_factory=datetime.now)
