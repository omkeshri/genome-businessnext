from fastapi import APIRouter

from schemas import CustomerSummary

from .service import CustomerService

router = APIRouter(prefix="/api", tags=["customers"])
customer_service = CustomerService()


@router.get("/customers", response_model=list[CustomerSummary])
def get_customers():
    return customer_service.get_all()
