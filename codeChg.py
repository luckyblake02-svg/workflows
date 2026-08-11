from flask import Flask, request
from datetime import datetime, timedelta
import requests

app = Flask(__name__)

@app.route("/webhook", methods=["POST"])
def receive():
        payload = request.get_json()
        #print(payload)
        owner = payload.get("pull_request", {}).get("head", {}).get("repo", {}).get("owner", {}).get("full_name", None)
        name = owner.replace(" ", ".")
        email = name + "@domain.com"
        repo = payload.get("pull_request", {}).get("base", {}).get("repo", {}).get("full_name", None)
        data = payload.get("pull_request", {}).get("url", None)
        action = payload.get("action", None)
        user = payload.get("pull_request", {}).get("user", {}).get("full_name", None)
        uname = user.replace(" ", ".")
        uemail = uname + "@domain.com"
        title = payload.get("pull_request", {}).get("title", None)

        if action in ("opened", "reopened"):
                user_id = req_id(email)
                agent_id = age_id(email)
                post = (email, repo, data, uemail, title, user_id, agent_id)
                create_cr(post)
                return "created", 200
        else:
                return "ignored", 200

def req_id(email):
        
        tempUrl = "https://domain.freshservice.com/api/v2/requesters?email="
        url = tempUrl + email + "&include_agents=true"
        auth = ("api", "X")
        
        agent = requests.get(url=url, auth=auth)
        print(agent.status_code, agent.text)

        user_id = agent("requester")("id")

        return user_id

def age_id(email):
        
        tempUrl = "https://domain.freshservice.com/api/v2/agents?email="
        url = tempUrl + email
        auth = ("api", "X")
        
        agent = requests.get(url=url, auth=auth)
        print(agent.status_code, agent.text)

        agent_id = agent("agent")("id")

        return agent_id

def create_cr(post):

        begin_day = datetime.now() + timedelta(hours=1)
        start_date = begin_day.strftime("%Y-%m-%dT%I:%M:%SZ")
        end_day = begin_day + timedelta(days=5)
        end_date = end_day.strftime("%Y-%m-%dT%I:%M:%SZ")
        email, repo, data, uemail, title, user_id, agent_id = post
        subject = title + " - " + repo + " from " + uemail

        url = "https://domain.freshservice.com/api/v2/tickets"
        auth = ("api", "X")
        body = {"description" : data,
                "subject" : subject,
                "category": "Other",
                "sub_category": "Code Repository",
                "priority": 1,
                "requester_id": user_id,
                "responder_id": agent_id,
                "group_id": id,
                "workspace_id": 2,
                "status": 2}

        response = requests.post(url=url, auth=auth, json=body)
        print(response.status_code, response.text)

if __name__ == "__main__":
        app.run(host="0.0.0.0", port=5000)
