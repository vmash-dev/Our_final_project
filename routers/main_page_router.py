import math
from fastapi import APIRouter, Form, Request, status
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from schems import MapMarkerSchema, TourCreateSchema
from storage import storage

router = APIRouter()
templates = Jinja2Templates(directory="templates")

TOURS_PER_PAGE = 5


@router.get("/")
async def index(
        request: Request,
        q: str = "",
        recommended: bool = False,
        page: int = 1,
):
    safe_page = max(1, page)
    total_tours = storage.count_tours(q=q, recommended_only=recommended)
    total_pages = max(1, math.ceil(total_tours / TOURS_PER_PAGE))
    if safe_page > total_pages:
        safe_page = total_pages

    tours = storage.get_tours(
        q=q,
        page=safe_page,
        recommended_only=recommended,
        page_size=TOURS_PER_PAGE,
    )
    recommended_tours = storage.get_tours(recommended_only=True)

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "page_title": 'Турагентство "Кредитный рай"',
            "q": q,
            "recommended_filter": recommended,
            "tours": tours,
            "recommended_tours": recommended_tours,
            "page": safe_page,
            "total_pages": total_pages,
            "total_tours": total_tours,
            "has_prev": safe_page > 1,
            "has_next": safe_page < total_pages,
        },
    )


@router.post("/tours/create")
async def create_tour_form(
        tour_name: str = Form(...),
        tour_description: str = Form(...),
        price: float = Form(...),
        hotel_view: str = Form(...),
        is_recommended: bool = Form(False),
        marker_title: str = Form(""),
        marker_address: str = Form(""),
        marker_lat: str = Form(""),
        marker_lng: str = Form(""),
):
    markers: list[MapMarkerSchema] = []
    if marker_title.strip() and marker_lat.strip() and marker_lng.strip():
        markers.append(
            MapMarkerSchema(
                title=marker_title.strip(),
                address=marker_address.strip(),
                lat=float(marker_lat),
                lng=float(marker_lng),
            )
        )

    tour = storage.create_tour(
        TourCreateSchema(
            tour_name=tour_name.strip(),
            tour_description=tour_description.strip(),
            price=price,
            hotel_view=hotel_view.strip(),
            is_recommended=is_recommended,
            map_markers=markers,
        )
    )
    return RedirectResponse(
        url=f"/tours/{tour.id}",
        status_code=status.HTTP_303_SEE_OTHER,
    )


@router.get("/tours/{tour_id}")
async def tour_detail(request: Request, tour_id: str):
    tour = storage.get_tour(tour_id)
    active_marker = tour.map_markers[-1] if tour.map_markers else None

    return templates.TemplateResponse(
        request=request,
        name="product_details.html",
        context={
            "page_title": tour.tour_name,
            "tour": tour,
            "active_marker": active_marker,
        },
    )


@router.post("/tours/{tour_id}/edit")
async def edit_tour_form(
        tour_id: str,
        tour_name: str = Form(...),
        tour_description: str = Form(...),
        price: float = Form(...),
        hotel_view: str = Form(...),
        is_recommended: bool = Form(False),
):
    current = storage.get_tour(tour_id)
    storage.update_tour(
        tour_id,
        TourCreateSchema(
            tour_name=tour_name.strip(),
            tour_description=tour_description.strip(),
            price=price,
            hotel_view=hotel_view.strip(),
            is_recommended=is_recommended,
            map_markers=current.map_markers,
        ),
    )
    return RedirectResponse(
        url=f"/tours/{tour_id}",
        status_code=status.HTTP_303_SEE_OTHER,
    )


@router.post("/tours/{tour_id}/markers")
async def add_marker_form(
        tour_id: str,
        title: str = Form(...),
        address: str = Form(""),
        lat: float = Form(...),
        lng: float = Form(...),
):
    storage.add_marker(
        tour_id,
        MapMarkerSchema(
            title=title.strip(),
            address=address.strip(),
            lat=lat,
            lng=lng,
        ),
    )
    return RedirectResponse(
        url=f"/tours/{tour_id}",
        status_code=status.HTTP_303_SEE_OTHER,
    )


@router.post("/tours/{tour_id}/markers/{marker_index}/delete")
async def delete_marker_form(tour_id: str, marker_index: int):
    storage.delete_marker(tour_id, marker_index)
    return RedirectResponse(
        url=f"/tours/{tour_id}",
        status_code=status.HTTP_303_SEE_OTHER,
    )


@router.post("/tours/{tour_id}/delete")
async def delete_tour_form(tour_id: str):
    storage.delete_tour(tour_id)
    return RedirectResponse(
        url="/",
        status_code=status.HTTP_303_SEE_OTHER,
    )
