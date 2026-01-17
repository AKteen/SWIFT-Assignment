
import json
from datetime import datetime, timezone
import pytz
import pandas as pd


# PART 1: LOAD AND EXPLORE DATA

file_path = "../data/Swift_Assignment_4-Dataset.json"

with open(file_path, "r") as f:
    data = json.load(f)

print("Total records in file:", len(data))
print("Sample top-level keys:", data[0].keys())



# FLATTEN AND EXTRACT TRANSIT DATA


def convert_to_ist(ts):
    
    if not ts:
        return None
    try:
        seconds = int(ts) / 1000
        time_utc = datetime.fromtimestamp(seconds, timezone.utc)
        ist = pytz.timezone("Asia/Kolkata")
        return time_utc.astimezone(ist)
    except:
        return None


rows = []



# COMPUTE TRANSIT PERFORMANCE METRICS


for record in data:
    track_details_list = record.get("trackDetails", [])

    # Loop through all shipments in trackDetails
    for details in track_details_list:

        
        # Shipment Identifiers

        tracking_number = details.get("trackingNumber")
        carrier_code = details.get("carrierCode")
        service_type = details.get("service", {}).get("type", "")
        service_description = details.get("service", {}).get("description", "")

        
        # Weight & Packaging

        weight_value = details.get("packageWeight", {}).get("value")
        weight_units = details.get("packageWeight", {}).get("units")
        packaging_type = details.get("packagingType")


        if weight_value and weight_units == "LB":
            package_weight_kg = float(weight_value) * 0.453592
        elif weight_value:
            package_weight_kg = float(weight_value)
        else:
            package_weight_kg = None

        
        # Origin & Destination
        
        origin = details.get("shipperAddress", {})
        destination = details.get("destinationAddress", {})

        origin_city = origin.get("city")
        origin_state = origin.get("stateOrProvinceCode")
        origin_pincode = origin.get("postalCode")

        destination_city = destination.get("city")
        destination_state = destination.get("stateOrProvinceCode")
        destination_pincode = destination.get("postalCode")

        
        # Transit Events
        
        events = details.get("events", [])

        pickup_time = None
        delivery_time = None

        facility_events = []
        unique_facilities = set()
        out_for_delivery_count = 0

        all_event_types = set()

        for event in events:
            event_type = event.get("eventType")
            all_event_types.add(event_type)

            ts = event.get("timestamp", {}).get("$numberLong")
            arrival_location = event.get("arrivalLocation", "")
            time_ist = convert_to_ist(ts)

            # Pickup
            if event_type == "PU" and pickup_time is None:
                pickup_time = time_ist

            # Delivery
            if event_type == "DL":
                delivery_time = time_ist

            # Out-for-delivery attempts
            if event_type == "OD":
                out_for_delivery_count += 1

            # Facility touchpoints
            if "FACILITY" in arrival_location and time_ist:
                city = event.get("address", {}).get("city")
                state = event.get("address", {}).get("stateOrProvinceCode")
                facility_events.append((time_ist, city, state))
                unique_facilities.add((city, state))

        total_events_count = len(events)

        
        # Transit Time Analysis

        if pickup_time and delivery_time:
            total_transit_hours = (delivery_time - pickup_time).total_seconds() / 3600
        else:
            total_transit_hours = None


        # Facility Metrics

        num_facilities_visited = len(unique_facilities)

        facility_events.sort(key=lambda x: x[0])
        inter_facility_hours = 0

        for i in range(1, len(facility_events)):
            prev_time = facility_events[i-1][0]
            curr_time = facility_events[i][0]
            diff_hours = (curr_time - prev_time).total_seconds() / 3600
            inter_facility_hours += diff_hours

        if num_facilities_visited > 0 and total_transit_hours:
            avg_hours_per_facility = total_transit_hours / num_facilities_visited
        else:
            avg_hours_per_facility = None

        # -------------------------------
        # Delivery Characteristics
        # -------------------------------
        if out_for_delivery_count == 1:
            first_attempt_delivery = True
        elif out_for_delivery_count > 1:
            first_attempt_delivery = False
        else:
            first_attempt_delivery = None

        delivery_location_type = details.get("deliveryLocationType")

        # -------------------------------
        # Service Category Classification
        # -------------------------------
        if "EXPRESS" in service_type or "PRIORITY" in service_type or "OVERNIGHT" in service_type:
            is_express_service = True
        else:
            is_express_service = False

       
       
        
        row = {
            "tracking_number": tracking_number,
            "service_type": service_type,
            "carrier_code": carrier_code,
            "package_weight_kg": package_weight_kg,
            "packaging_type": packaging_type,

            "origin_city": origin_city,
            "origin_state": origin_state,
            "origin_pincode": origin_pincode,

            "destination_city": destination_city,
            "destination_state": destination_state,
            "destination_pincode": destination_pincode,

            "pickup_datetime_ist": pickup_time,
            "delivery_datetime_ist": delivery_time,

            "total_transit_hours": total_transit_hours,
            "num_facilities_visited": num_facilities_visited,
            "num_in_transit_events": total_events_count,
            "time_in_inter_facility_transit_hours": inter_facility_hours,
            "avg_hours_per_facility": avg_hours_per_facility,

            "is_express_service": is_express_service,
            "delivery_location_type": delivery_location_type,
            "num_out_for_delivery_attempts": out_for_delivery_count,
            "first_attempt_delivery": first_attempt_delivery,
            "total_events_count": total_events_count
        }

        rows.append(row)



# OUTPUT DETAILED TRANSIT CSV


df = pd.DataFrame(rows)
df.to_csv("transit_performance_detailed.csv", index=False)
print("Generated: transit_performance_detailed.csv")






# Overall Metrics
total_shipments = len(df)

avg_transit = df["total_transit_hours"].mean()
median_transit = df["total_transit_hours"].median()
std_transit = df["total_transit_hours"].std()
min_transit = df["total_transit_hours"].min()
max_transit = df["total_transit_hours"].max()

# Facility Metrics
avg_facilities = df["num_facilities_visited"].mean()
median_facilities = df["num_facilities_visited"].median()
mode_facilities = df["num_facilities_visited"].mode()[0] if not df["num_facilities_visited"].mode().empty else None

avg_hours_per_facility = df["avg_hours_per_facility"].mean()
median_hours_per_facility = df["avg_hours_per_facility"].median()

# Service Type Comparison
service_group = df.groupby("service_type").agg(
    avg_transit_hours_by_service_type=("total_transit_hours", "mean"),
    avg_facilities_by_service_type=("num_facilities_visited", "mean"),
    count_shipments_by_service_type=("tracking_number", "count")
).reset_index()

service_group.to_csv("service_type_comparison.csv", index=False)

# Delivery Performance
first_attempt_valid = df["first_attempt_delivery"].dropna()
if len(first_attempt_valid) > 0:
    pct_first_attempt = (first_attempt_valid == True).mean() * 100
else:
    pct_first_attempt = None

avg_delivery_attempts = df["num_out_for_delivery_attempts"].mean()

# Build Summary Table
summary_rows = [
    {"metric": "total_shipments_analyzed", "value": total_shipments},
    {"metric": "avg_transit_hours", "value": avg_transit},
    {"metric": "median_transit_hours", "value": median_transit},
    {"metric": "std_dev_transit_hours", "value": std_transit},
    {"metric": "min_transit_hours", "value": min_transit},
    {"metric": "max_transit_hours", "value": max_transit},

    {"metric": "avg_facilities_per_shipment", "value": avg_facilities},
    {"metric": "median_facilities_per_shipment", "value": median_facilities},
    {"metric": "mode_facilities_per_shipment", "value": mode_facilities},
    {"metric": "avg_hours_per_facility", "value": avg_hours_per_facility},
    {"metric": "median_hours_per_facility", "value": median_hours_per_facility},
    {"metric": "pct_first_attempt_delivery", "value": pct_first_attempt},
    {"metric": "avg_delivery_attempts", "value": avg_delivery_attempts}
]

summary_df = pd.DataFrame(summary_rows)
summary_df.to_csv("transit_performance_summary.csv", index=False)
print("Generated: transit_performance_summary.csv")
print("Generated: service_type_comparison.csv")
