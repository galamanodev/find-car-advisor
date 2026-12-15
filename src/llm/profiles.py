"""מודלי שפה: בניית הפרופילים. בשלד הדק אין מודל, והתגיות וההערות קבועות."""

from src.entities import (
    BuyerRequest,
    BuyerToListingProfile,
    BuyerToModelProfile,
    CarModel,
    Listing,
    ListingProfile,
    ModelProfile,
)


def build_buyer_to_model_profile(request: BuyerRequest) -> BuyerToModelProfile:
    return BuyerToModelProfile(tags=["reliable"])


def build_buyer_to_listing_profile(request: BuyerRequest) -> BuyerToListingProfile:
    return BuyerToListingProfile(notes="הערה קבועה לדוגמה")


def build_model_profile(model: CarModel) -> ModelProfile:
    return ModelProfile(
        model_id=model.id,
        model_name=f"{model.manufacturer} {model.name}",
        tags=["reliable"],
    )


def build_listing_profile(listing: Listing) -> ListingProfile:
    return ListingProfile(
        listing_id=listing.id,
        model_id=listing.model_id,
        price=listing.price,
        year=listing.year,
        mileage_km=listing.mileage_km,
        hand=listing.hand,
        area=listing.area,
        notes="הערה קבועה לדוגמה",
    )
