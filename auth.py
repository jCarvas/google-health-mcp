"""Corre UMA vez no teu PC para obter o refresh token."""
from google_auth_oauthlib.flow import InstalledAppFlow

BASE = "https://www.googleapis.com/auth/googlehealth."
SCOPES = [BASE + s for s in (
    "sleep.readonly",
    "activity_and_fitness.readonly",
    "health_metrics_and_measurements.readonly",
)]

flow = InstalledAppFlow.from_client_secrets_file("client_secret.json", SCOPES)
creds = flow.run_local_server(host="127.0.0.1", port=8765,
                              access_type="offline", prompt="consent")
print("\nGOOGLE_CLIENT_ID=" + creds.client_id)
print("GOOGLE_CLIENT_SECRET=" + creds.client_secret)
print("GOOGLE_REFRESH_TOKEN=" + creds.refresh_token)
