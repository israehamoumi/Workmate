import os
import requests
import json
import sseclient
from dotenv import load_dotenv


load_dotenv()

CHAT_API_ID = os.getenv('CHAT_API_ID')

BASE_URI = f"https://chat.botpress.cloud/{CHAT_API_ID}/"
CONVERSATION_ID= "conv_01KD92A0HGWXFQEF9ZSJ3JWXKN"


class BotpressClient:
    def __init__(self):
        self.headers = {
            "accept": "application/json",
            "Content-Type": "application/json",
            "x-user-key": os.getenv("USER_KEY")
        }
        self.baseUrl = BASE_URI

    def _request(self, method, path, json=None):
        url = f"{BASE_URI}{path}"
        try:
            response = requests.request(method, url, headers=self.headers, json=json)
            response.raise_for_status()
            return response.json()
        except requests.HTTPError:
            return response.status_code, response.text

    def create_user(self, name, id):
        user_data = {"name": name, "id": id}
        return self._request("POST", "/users", json=user_data)

    def create_conversation(self, user_id):
        return self._request(
        "POST",
        "conversations",
        json={
            "userId": user_id
        }
    )
        
    def get_user(self):
        return self._request("GET", "users/me")

    def create_message(self, conversation_id, message):
        body = {
            "payload":{
                "type": "text",
                "text": message
            },
            "conversationId": conversation_id
        }

        return self._request(
            "POST",
            "messages",
            json = body
    )
        
    def list_messages(self, conversation_id):
        return self._request(
            "GET",
            f"conversations/{conversation_id}/messages"
        )
    
    def listen_conversation(self, conversation_id):
        url = f"{self.baseUrl}/conversations/{conversation_id}/listen"
        
        response = requests.get(url, headers=self.headers, stream=True)
        client = sseclient.SSEClient(response)
        
        for event in client.events():
            print(event.data)
            if event.data == "ping":
                continue
            
            data = json.loads(event.data)["data"]
            yield {
                "id": data["id"],
                "text": data["payload"]["text"]
                }

if __name__ == "__main__":
    
    client = BotpressClient()
    client.listen_conversation(CONVERSATION_ID)