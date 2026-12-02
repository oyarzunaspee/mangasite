from fastapi import APIRouter, status
from fastapi_problem.error import ServerProblem
import httpx
from dotenv import load_dotenv
import os
from decimal import Decimal
from datetime import datetime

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
            final_total = Decimal("0.00")
            billing_start = None
            billing_end = None


            for billing_item in data["result"]:
                print(billing_item["BilledCost"])
                already_appended = any(item["service_name"] == billing_item["ServiceName"] for item in final_data)
                if already_appended:
                    current_data = next(item for item in final_data if item["service_name"] == billing_item["ServiceName"])

                    total_sum = [Decimal(billing_item["BilledCost"]), Decimal(current_data["total"])]
                    current_data["total"] = sum(total_sum, start=Decimal("0.00"))

                    consumed_sum = [Decimal(str(billing_item["ConsumedQuantity"])), Decimal(str(current_data["consumed"]))]
                    current_data["consumed"] = sum(consumed_sum, start=Decimal("0.00"))


                else:
                    billing_data = {}
                    billing_data["service_name"] = billing_item["ServiceName"]
                    billing_data["description"] = billing_item["ChargeDescription"]
                    billing_data["price_unit"] = billing_item["PricingUnit"]
                    billing_data["total"] = Decimal(str(billing_item["BilledCost"]))
                    billing_data["consumed"] = Decimal(str(billing_item["ConsumedQuantity"]))
                    final_data.append(billing_data)


                final_total_sum = [Decimal(billing_item["BilledCost"]), Decimal(final_total)]
                final_total = sum(final_total_sum, start=Decimal("0.00"))
                date_format = "%Y-%m-%dT%H:%M:%S.%fZ"
                current_billing_start = datetime.strptime(billing_item["ChargePeriodStart"], date_format)
                if billing_start is None:
                    billing_start = current_billing_start
                else:
                    billing_start = current_billing_start if current_billing_start < billing_start else billing_start
                current_billing_end = datetime.strptime(billing_item["ChargePeriodEnd"], date_format)
                if billing_end is None:
                    billing_end = current_billing_end
                else:
                    billing_end = current_billing_end if current_billing_end > billing_end else billing_end

            if billing_start and billing_end:
                billing_start = billing_start.strftime("%Y-%m-%d")
                billing_end = billing_end.strftime("%Y-%m-%d")

            period = dict(
                start = billing_start,
                end = billing_end
            )
                
        
            return {"status": status.HTTP_200_OK, "data": final_data, "total": final_total, "period": period}
    except Exception as e:
        raise ServerProblem(detail=e)