import requests
import streamlit as st
import pandas as pd

# ====== API CREDENTIALS ======
CLIENT_ID = "083711cb-d4be-499c-b4b4-fb57a61ce1a5"
CLIENT_SECRET = "54Tx_DhldkUECE3O9CpGvHCojaGywVqTElJW"

TOKEN_URL = "https://identity.nexar.com/connect/token"
GRAPHQL_URL = "https://api.nexar.com/graphql"

# ====== API FUNCTIONS ======
def get_token():
    resp = requests.post(TOKEN_URL, data={
        "grant_type": "client_credentials",
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET
    })
    resp.raise_for_status()
    return resp.json()["access_token"]

def search_alternatives(part_number, limit=5, country="US"):
    token = get_token()
    headers = {"Authorization": f"Bearer {token}"}

    query = """
    query SearchParts($q: String!, $limit: Int!) {
      supSearch(q: $q, limit: $limit) {
        results {
          part {
            mpn
            manufacturer {
              name
            }
          }
        }
      }
    }
    """

    resp = requests.post(
        GRAPHQL_URL,
        json={"query": query, "variables": {"q": part_number, "limit": limit}},
        headers=headers
    )
    resp.raise_for_status()

    data = resp.json()
    results = data.get("data", {}).get("supSearch", {}).get("results", [])

    return [
        {
            "Part Number": r["part"]["mpn"],
            "Manufacturer": r["part"]["manufacturer"]["name"] if r["part"]["manufacturer"] else "N/A"
        }
        for r in results if r.get("part")
    ]

# ====== STREAMLIT UI ======
st.set_page_config(page_title="AI Alternative Founder", page_icon="🤖", layout="centered")

# Custom CSS for styling
st.markdown("""
    <style>
        .main {
            background-color: #f0f4f8;
            padding: 40px;
            border-radius: 20px;
        }
        h1 {
            text-align: center;
            color: #2c3e50;
            font-family: 'Segoe UI', sans-serif;
            font-size: 3rem !important;
        }
        .stButton>button {
            background-color: #2980b9;
            color: white;
            border-radius: 10px;
            padding: 12px 25px;
            font-size: 1.1rem;
            font-weight: bold;
        }
        .stButton>button:hover {
            background-color: #1c5980;
            cursor: pointer;
        }
        .stSlider>div>div>div>div {
            background-color: #3498db;
        }
    </style>
""", unsafe_allow_html=True)

st.title("AI Alternative Founder")
st.write("Enter a part number to find alternatives available in the US.")

# Input fields
pn = st.text_input("Part Number:")
limit = st.slider("Number of results", min_value=1, max_value=20, value=5)

# Search button
if st.button("🔍 Search"):
    if pn.strip():
        with st.spinner("Searching..."):
            try:
                alts = search_alternatives(pn.strip(), limit=limit)
                if not alts:
                    st.warning("No US-based alternatives found.")
                else:
                    st.success(f"Found {len(alts)} results")
                    # Convert results to DataFrame for table display
                    df = pd.DataFrame(alts)
                    st.table(df)
            except Exception as e:
                st.error(f"Error: {e}")
    else:
        st.warning("Please enter a part number.")
