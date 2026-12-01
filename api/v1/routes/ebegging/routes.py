from fastapi import APIRouter, status
from fastapi_problem.error import ServerProblem
import httpx
from dotenv import load_dotenv
import os
from decimal import Decimal

load_dotenv()

BASE_URL = os.getenv("CLOUDFLARE_URL")
TOKEN_ID = os.getenv("CLOUDFLARE_TOKEN_ID")
TOKEN = os.getenv("CLOUDFLARE_TOKEN_KEY")

URL = f"{BASE_URL}/{TOKEN_ID}/billable-usage"

router = APIRouter(prefix="/ebegging", tags=["ebeg"])

@router.get("/summary")
async def get_summary():
    try:
        async with httpx.AsyncClient(
            timeout=httpx.Timeout(10.0, connect=3.0),
            follow_redirects=False,
            verify=True
        ) as client:
            response = await client.get(
                URL,
                headers={
                    "Authorization": f"Bearer {TOKEN}"
                }
            )

            response.raise_for_status()
            data = response.json()
            final_data = []
            final_total = 0


            for billing_item in data["result"]:
                already_appended = any(item["service_name"] == billing_item["ServiceName"] for item in final_data)
                if already_appended:

                    total_sum = [Decimal(billing_item["BilledCost"]), Decimal(final_data["total"])]
                    final_data["total"] = sum(total_sum, start=Decimal("0.00"))
                    if billing_item["ConsumedQuantity"].isdecimal():
                        consumed_sum = [Decimal(billing_item["ConsumedQuantity"]), Decimal(final_data["consumed"])]
                        final_data["consumed"] = sum(consumed_sum, start=Decimal("0.00"))
                    else:
                        final_data["consumed"] += billing_item["ConsumedQuantity"]

                else:
                    billing_data = {}
                    billing_data["service_name"] = billing_item["ServiceName"]
                    billing_data["description"] = billing_item["ChargeDescription"]
                    billing_data["price_unit"] = billing_item["PricingUnit"]
                    billing_data["total"] = billing_item["BilledCost"]
                    billing_data["consumed"] = billing_item["ConsumedQuantity"]
                    final_data.append(billing_data)

                final_total_sum = [Decimal(billing_item["BilledCost"]), Decimal(final_total)]
                final_total = sum(final_total_sum, start=Decimal("0.00"))
                
        
            return {"status": status.HTTP_200_OK, "data": final_data, "total": final_total}
    except Exception as e:
        raise ServerProblem(detail=e)