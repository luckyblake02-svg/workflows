import json
import os
import requests
from delinea.secrets.server import SecretServer, PasswordGrantAuthorizer
from datetime import datetime, timedelta
import hmac
import hashlib
""" -----> Have not finished yet <-----
from flask import Flask
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

WEBHOOK_SECRET= "webook_secret"

def sig_verify(request):
    keep_sig = request.headers.get("X-KeepAware-Signature")
    if not keep_sig:
        return False

    body = request.get_data()
    trust_sig = hmac.new(
        WEBHOOK_SECRET.encode(),
        body,
        hashlib.sha256
    ).hexdigest()

    return hmac.compare_digest(keep_sig, trust_sig)

@app.route('/keepaware', methods=['POST'])
@Limiter.limit("100 per minute")
def rec_webhook():
    if not sig_verify(request=request):
        return '', 403

    data = request.json()
"""
def ssToken():
    site = 'https://secretserver.domain.com/SecretServer' #Secret server site

    username = 'username' #username of api account
    password = 'password' #environment variable that store api account password

    auth = PasswordGrantAuthorizer(site, username, password) #get secret server access token

    ss_client = SecretServer(base_url=site, authorizer=auth) #instantiate secret server instance

    try:
        secret = ss_client.get_secret(id) #get secret
        return secret
    except Exception as e:
        exit()

def apiToken():
    secret = ssToken()
    url = "https://cloud.awarefilter.com/v1/oauth/token"

    payload = json.dumps({
    "client_id": secret['items'][3]['itemValue'],
    "client_secret": secret['items'][4]['itemValue']
    })
    headers = {
    'Content-Type': 'application/json',
    'Accept': 'application/json'
    }

    response = requests.request("POST", url, headers=headers, data=payload)
    data = response.json()
    token = data['access_token']
    return token

def eventPoll():
    url = "https://cloud.awarefilter.com/v1/api/events"
    token = apiToken()

    headers = {
        'Accept': 'application/json',
        'Authorization': 'Bearer ' + token
    }

    response = requests.request("GET", url, headers=headers)
    data = response.json()

    print(f"Total events returned: {len(data['results'])}")  # helpful for debugging

    save = None  # default before the loop
    for block in data['results']:
        print(f"Event type: {block['type']}")  # see what types ARE coming back
        if block['type'] == "request":
            save = block
            break  # stop at the first match

    if save is None:
        print("No 'request' type events found. Nothing to process.")
        return

    email = save['user']['label']
    blocked_url = save['url']
    user = email.split("@")[0].replace(".", " ").title()

    freshReq(email, blocked_url, user)

def freshReq(email, block_url, user):
    begin_day = datetime.now() + timedelta(hours=1)
    start_date = begin_day.strftime("%Y-%m-%dT%I:%M:%SZ")
    end_day = begin_day + timedelta(days=5)
    end_date = end_day.strftime("%Y-%m-%dT%I:%M:%SZ")

    subject = user + " Requested access to " + block_url
    auth = ("api", "X")
    url = "https://domain.freshservice.com/api/v2/service_catalog/items/148/place_request"
    body = {"quantity": 1,
            "email": email,
            "subject": subject,
            "custom_fields": {
                "url": block_url,
                "action": "Unblock"}}

    response = requests.post(url=url, auth=auth, json=body)
    data = response.json()

    ticket_id = data['service_request']['id']

    upd_url = "https://domain.freshservice.com/api/v2/tickets/" + str(ticket_id)

    upd_body = {"group_id": id,
                "category": "Other",
                "description": subject}

    response = requests.put(url=upd_url, auth=auth, json=upd_body)

if __name__ == "__main__":
    eventPoll()
