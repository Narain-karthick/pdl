import requests
import datetime

# -------------------------------
# CONFIGURATION
# -------------------------------
ROLL_NUMBER = "111724201066"

# NextGen API endpoints
AUTH_URL = f"https://dbchangesstudent.edwisely.com/auth/v5/getUserDetails?roll_number=111724201066&password=rnrzAuR/GZqkFq7rLMIYxJri6h1R1Th305tWqNwFvh7qywxEonAnWT9WRiYOZHbJZHezjG4vthHvfqYFSBN6seUWG2ijOihc41BiIDjRl3h03u7QnSdWdy19a332FLe51Kxi31xwRqG0bbtAH3e84e8tFjxLS3Dn/XBevS2jI8S7xTyFFBN/HB2SE8TExwHQqz5zSDIQj2fJUORb8CHuw1jB9yb5k23jSwU3yoJg2ewGZ8yR+qp3k1OcGTMNsqPOm5aDRVUscl+uJo6SGma4LB/E3yQJ66dQYQOtxrPgTr21e1L6hB3WulvMnW9QxNuXI6ecOgDsbPW5pcdB1FlCqQ=="
DATA_URL = f"https://rma2yovfd6.execute-api.ap-south-1.amazonaws.com/prod/getActivityWallDataByType?retrieval_type=-1&view_count=1&activity_type_filter=&search_text="   # 👈 replace with correct one

# Supabase details
SUPABASE_URL = "https://nzwviqqzfgvpbfntitth.supabase.co/rest/v1/activity"
SUPABASE_API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im56d3ZpcXF6Zmd2cGJmbnRpdHRoIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTY2NjI5NDAsImV4cCI6MjA3MjIzODk0MH0.sk9o0co6g-wYpV98Mwz3e1WKyHwn-xRtCzkiMhtA2tk"
SUPABASE_TABLE = "activity_events"

# -------------------------------
# 1. Get Token from NextGen
# -------------------------------
def get_token():
    response = requests.get(AUTH_URL)
    data = response.json()
    
    if "data" in data and "refresh_token" in data["data"]:
        return data["data"]["refresh_token"]   # use refresh_token for stability
    else:
        raise Exception("❌ Could not fetch token. Response: " + str(data))

# -------------------------------
# 2. Fetch Data from NextGen
# -------------------------------
# -------------------------------
# 2. Fetch Data from NextGen
# -------------------------------
def fetch_nextgen_data(token):
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(DATA_URL, headers=headers)

    if response.status_code == 200:
        raw = response.json()
        data = raw.get("data", [])

        # ✅ Clean only the useful fields
        cleaned = []
        for item in data:
            cleaned.append({
                "activity_id": item.get("activity_id"),
                "activity_name": item.get("activity_name"),
                "activity_type": item.get("activity_type"),
                "subject_name": item.get("subject_name"),
                "start_time": item.get("start_time"),
                "end_time": item.get("end_time"),
                "status": item.get("activity_status"),
                "phase": item.get("activity_phase"),
            })

        print("📊 Cleaned Data:")
        for row in cleaned:
            print(row)

        return cleaned
    else:
        raise Exception(f"❌ Failed to fetch data: {response.text}")


# -------------------------------
# 3. Insert into Supabase
# -------------------------------
def insert_into_supabase(records):
    headers = {
        "apikey": SUPABASE_API_KEY,
        "Authorization": f"Bearer {SUPABASE_API_KEY}",
        "Content-Type": "application/json",
        "Prefer": "return=representation"
    }

    response = requests.post(SUPABASE_URL, headers=headers, json=records)
    if response.status_code not in [200, 201]:
        print("❌ Error inserting:", response.text)
    else:
        print("✅ Inserted into Supabase:", response.json())


# -------------------------------
# 4. Main Workflow
# -------------------------------
if __name__ == "__main__":
    print("🚀 Starting NextGen → Supabase sync...")

    # Step 1: Token
    token = get_token()
    print("🔑 Got Refresh Token")

    # Step 2: Fetch & clean
    records = fetch_nextgen_data(token)

    # Step 3: Insert
    if records:
        insert_into_supabase(records)
    else:
        print("⚠ No records to insert")
